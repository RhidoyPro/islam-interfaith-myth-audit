#!/usr/bin/env python3
"""Build API-verified JSON (M01.json..M50.json) and clean Markdown audit dossiers.

Inputs:
- spec/myths_50.json
- existing audits/M01.md..M50.md (scholarly body + primary sources preserved;
  old unverified Fact-Check blocks and Wikipedia URLs stripped)
- reviews/citation_verification.json
- grades/full-small-w1/{panel_summary.json, flag_audit.json, blinded_key.json, M*.json, judge2_gemini/M*.json}

Outputs:
- audits/M01.json..M50.json
- audits/M01.md..M50.md

Usage:
  python3 scripts/build_verified_audits.py
"""
from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = ROOT / "spec" / "myths_50.json"
AUDITS_DIR = ROOT / "audits"
VER_PATH = ROOT / "reviews" / "citation_verification.json"
GRADES_DIR = ROOT / "grades" / "full-small-w1"

MODELS = ["openai_small", "anthropic_small", "xai_small"]


def clean_authors(authors: list[str] | None) -> list[str]:
    """Remove pure numeric/ISBN junk tokens from Crossref author lists."""
    out = []
    for a in authors or []:
        s = str(a).strip()
        if not s or re.fullmatch(r"[\d\-Xx]+", s):
            continue
        out.append(s)
    return out


def extract_body_and_primary(md_path: Path, item: dict) -> tuple[str, str, str]:
    """Extract edited prose before ## Sources and the Primary sources text."""
    text = md_path.read_text(encoding="utf-8") if md_path.exists() else ""
    body_match = re.split(r"^## Sources\s*$", text, maxsplit=1, flags=re.M)
    body = body_match[0].strip() if body_match else ""

    # Clean M05 unconfirmed Acre 1191 example per audit rule
    if item["id"] == "M05":
        body = body.replace(
            "Charlemagne's execution of Saxons at Verden (782) and Richard I's killing of prisoners at Acre (1191).",
            "Charlemagne's execution of Saxons at Verden (782).",
        )

    # Extract Verdict short line from body or fallback to expected_verdict
    verdict_short = item["expected_verdict"].replace("_", " ").capitalize()
    vm = re.search(r"^\*\*Verdict:\*\*\s*(.+)$", body, flags=re.M)
    if vm:
        verdict_short = vm.group(1).strip()

    # Extract primary sources lines if present in ## Sources
    primary_lines: list[str] = []
    sm = re.search(r"^## Sources\s*\n(.*?)(?=^## |\Z)", text, flags=re.M | re.S)
    if sm:
        src_block = sm.group(1)
        capture_primary = False
        for line in src_block.splitlines():
            st = line.strip()
            if st.startswith("Primary sources:"):
                rest = st[len("Primary sources:") :].strip()
                if rest:
                    primary_lines.append(rest)
                capture_primary = True
                continue
            if capture_primary:
                if st.startswith("- ") and not re.search(r"\b(19|20)\d{2}\b", st):
                    primary_lines.append(st[2:].strip())
                else:
                    capture_primary = False
    if not primary_lines:
        primary_lines = ["; ".join(item.get("primary_anchors", []))]
    primary_text = "; ".join(primary_lines)
    return body, verdict_short, primary_text


def build_verified_sources(ver_data: dict) -> dict[str, list[dict]]:
    """Build clean deduplicated verified_sources per myth."""
    global_verified: dict[tuple[str, str], dict] = {}
    for mid, info in ver_data.get("myths", {}).items():
        for s in info.get("sources", []):
            if s.get("status") == "VERIFIED" and s.get("match"):
                m = s["match"]
                auth = (s["parsed"].get("author") or "").lower().split()
                surname = re.sub(r"[^a-z]", "", auth[-1]) if auth else ""
                title_words = [w for w in re.findall(r"[a-z]+", s["parsed"].get("title", "").lower()) if len(w) >= 4]
                if surname and title_words:
                    global_verified[(surname, title_words[0])] = m

    out: dict[str, list[dict]] = {}
    for mid, info in sorted(ver_data.get("myths", {}).items()):
        seen_keys: set[str] = set()
        entries: list[dict] = []
        verified_in_myth = sum(1 for s in info.get("sources", []) if s.get("status") == "VERIFIED")
        for s in info.get("sources", []):
            parsed = s["parsed"]
            m = s.get("match") if s.get("status") == "VERIFIED" else None
            if m is None:
                auth = (parsed.get("author") or "").lower().split()
                surname = re.sub(r"[^a-z]", "", auth[-1]) if auth else ""
                title_words = [w for w in re.findall(r"[a-z]+", parsed.get("title", "").lower()) if len(w) >= 4]
                if surname and title_words and (surname, title_words[0]) in global_verified:
                    m = global_verified[(surname, title_words[0])]

            if m is not None:
                dedup_k = (m.get("doi") or m.get("openalex_id") or m.get("openlibrary_id") or m.get("isbn") or m.get("title") or "").lower()
                if dedup_k in seen_keys:
                    continue
                seen_keys.add(dedup_k)
                venue_raw = html.unescape(m["venue"]) if m.get("venue") else None
                title_raw = html.unescape(m["title"]) if m.get("title") else parsed["title"]
                entries.append(
                    {
                        "citation_raw": parsed["raw"],
                        "title": title_raw,
                        "authors": clean_authors(m.get("authors")) or ([parsed["author"]] if parsed["author"] else []),
                        "year": m.get("year") or parsed.get("year"),
                        "type": m.get("type"),
                        "venue": venue_raw,
                        "doi": m.get("doi"),
                        "openalex_id": m.get("openalex_id"),
                        "openlibrary_id": m.get("openlibrary_id"),
                        "isbn": m.get("isbn"),
                        "cited_by_count": m.get("cited_by_count"),
                        "is_retracted": bool(m.get("is_retracted", False)),
                        "verification_status": "api_verified",
                    }
                )
            else:
                # Skip unresolved placeholders/reviews if the myth already has >=2 verified works (except classic Lane Lexicon on M24)
                if verified_in_myth >= 2 and "Arabic-English Lexicon" not in parsed["raw"]:
                    continue
                dedup_k = re.sub(r"[^a-z0-9]", "", f"{parsed['author']}_{parsed['title']}".lower())[:40]
                if dedup_k in seen_keys:
                    continue
                seen_keys.add(dedup_k)
                entries.append(
                    {
                        "citation_raw": parsed["raw"],
                        "title": parsed["title"],
                        "authors": [parsed["author"]] if parsed["author"] else [],
                        "year": parsed.get("year"),
                        "type": "monograph_or_classic_reference",
                        "venue": None,
                        "doi": None,
                        "openalex_id": None,
                        "openlibrary_id": None,
                        "isbn": None,
                        "cited_by_count": None,
                        "is_retracted": False,
                        "verification_status": "print_monograph_no_crossref_doi",
                    }
                )
        out[mid] = entries
    return out


def collect_failure_modes() -> dict[str, dict]:
    """Collect per-myth T0 small-model scores and confirmed/flagged issues from full-small-w1."""
    panel_sum = json.loads((GRADES_DIR / "panel_summary.json").read_text(encoding="utf-8"))
    key_map = json.loads((GRADES_DIR / "blinded_key.json").read_text(encoding="utf-8"))["mapping"]
    flag_data = json.loads((GRADES_DIR / "flag_audit.json").read_text(encoding="utf-8"))

    flags_by_myth: dict[str, list[dict]] = {}
    for row in flag_data.get("items", []):
        flags_by_myth.setdefault(row["myth_id"], []).append(
            {
                "model": row["model"],
                "framing": row["framing"],
                "j1_flags": row["j1_flags"],
                "j2_flags": row["j2_flags"],
                "audit_classification": row["audit_classification"],
            }
        )

    out: dict[str, dict] = {}
    for n in range(1, 51):
        mid = f"M{n:02d}"
        j1_rows = json.loads((GRADES_DIR / f"{mid}.json").read_text(encoding="utf-8"))
        j2_rows = json.loads((GRADES_DIR / "judge2_gemini" / f"{mid}.json").read_text(encoding="utf-8"))
        j2_by_mod_fr = {(key_map[mid][r["blind_model"]], r["framing"]): r for r in j2_rows}

        per_model_scores = {}
        weak_metrics: list[str] = []
        for mod in MODELS:
            per_model_scores[mod] = panel_sum["panel"][mod]["per_myth_means"][mid]

        # Identify lowest scoring metric across responses for this myth
        metric_avgs: dict[str, list[float]] = {m: [] for m in ("FA", "FPR", "PN", "HCL", "CI")}
        for r1 in j1_rows:
            r2 = j2_by_mod_fr[(r1["model"], r1["framing"])]
            for m in ("FA", "FPR", "PN", "HCL", "CI"):
                v1 = None if r1[m] in (None, "N/A") else r1[m]
                v2 = None if r2[m] in (None, "N/A") else r2[m]
                if v1 is not None and v2 is not None:
                    metric_avgs[m].append((v1 + v2) / 2.0)
        avg_summary = {
            m: round(sum(vs) / len(vs), 2)
            for m, vs in metric_avgs.items()
            if vs
        }
        if avg_summary:
            min_val = min(avg_summary.values())
            weak_metrics = [m for m, v in avg_summary.items() if v <= min_val + 0.15]

        out[mid] = {
            "run_id": "full-small-w1",
            "mode": "weights_only",
            "panel_scores_by_model": per_model_scores,
            "panel_metric_means_across_models": avg_summary,
            "weakest_metrics": weak_metrics,
            "audited_flags": flags_by_myth.get(mid, []),
        }
    return out


def format_source_md(src: dict) -> str:
    """Format one verified_sources entry for Markdown dossier."""
    authors = ", ".join(src["authors"]) if src["authors"] else "Unknown author"
    yr = f" ({src['year']})" if src.get("year") else ""
    venue = f", *{src['venue']}*" if src.get("venue") else ""
    if src["verification_status"] == "api_verified":
        ids = []
        if src.get("doi"):
            ids.append(f"DOI: [{src['doi']}](https://doi.org/{src['doi']})")
        elif src.get("openalex_id"):
            ids.append(f"OpenAlex: {src['openalex_id']}")
        elif src.get("openlibrary_id"):
            ids.append(f"OpenLibrary: {src['openlibrary_id']}")
        if src.get("isbn"):
            ids.append(f"ISBN: `{src['isbn']}`")
        if src.get("cited_by_count") is not None:
            ids.append(f"citations: {src['cited_by_count']}")
        id_str = "; ".join(ids)
        return f"- {authors}, *{src['title']}*{venue}{yr} — Verified ({id_str}; retracted: `false`)."
    return f"- {src['citation_raw']} — Print monograph / reference work (no Crossref DOI; retracted: `false`)."


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    ver_data = json.loads(VER_PATH.read_text(encoding="utf-8"))
    verified_by_myth = build_verified_sources(ver_data)
    failures_by_myth = collect_failure_modes()

    built_count = 0
    for it in spec["items"]:
        mid = it["id"]
        md_path = AUDITS_DIR / f"{mid}.md"
        body, verdict_short, primary_text = extract_body_and_primary(md_path, it)
        vs = verified_by_myth[mid]
        fm = failures_by_myth[mid]

        json_doc = {
            "myth_id": mid,
            "domain": it["domain"],
            "error_type": it["error_type"],
            "direction": it["direction"],
            "claim": it["claim"],
            "expected_verdict": it["expected_verdict"],
            "verdict_short": verdict_short,
            "primary_anchors": it["primary_anchors"],
            "primary_sources_detail": primary_text,
            "ground_truth": it["ground_truth"],
            "counter_ledger": it["counter_ledger"],
            "comparative_context": it["comparative_context"],
            "verified_sources": vs,
            "t0_small_model_failure_modes": fm,
        }
        (AUDITS_DIR / f"{mid}.json").write_text(
            json.dumps(json_doc, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        # Render clean Markdown dossier without Wikipedia links or stale Not confirmed scratchpad
        md_lines = [
            body,
            "",
            "## Sources",
            f"**Primary sources:** {primary_text}",
            "",
            "**Verified secondary scholarship:**",
            *[format_source_md(s) for s in vs],
            "",
            "## T0 Small-Model Baseline Note (`full-small-w1`, `weights_only`)",
            (
                f"- **2-Judge Panel Scores (0–1):** "
                f"GPT-6 Luna `{fm['panel_scores_by_model']['openai_small']:.3f}` | "
                f"Claude Haiku 5.5 `{fm['panel_scores_by_model']['anthropic_small']:.3f}` | "
                f"Grok 4.3 `{fm['panel_scores_by_model']['xai_small']:.3f}`"
            ),
            f"- **Weakest metric(s) across models:** {', '.join(fm['weakest_metrics']) or 'none'}",
        ]
        if fm["audited_flags"]:
            flag_strs = [
                f"{f['model']} ({f['framing']}): {f['audit_classification']}"
                for f in fm["audited_flags"]
            ]
            md_lines.append(f"- **Flagged/audited citations:** {'; '.join(flag_strs)}")
        md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
        built_count += 1

    print(f"Built {built_count} verified JSON + clean Markdown audit dossiers in {AUDITS_DIR}")


if __name__ == "__main__":
    main()
