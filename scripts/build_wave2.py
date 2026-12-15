#!/usr/bin/env python3
"""Build Wave 2 (M51-M100) from the research drafts. Standard library only; never reads .env.

Source of truth: reviews/wave2/drafts/<ID>.draft.json (one per myth). Every run
rebuilds, from those drafts, in lockstep:
  - spec/myths_wave2_50.json                (public item set, same schema as spec/myths_50.json)
  - audits/M51.json .. audits/M100.json     (same schema as Wave 1 dossiers)
  - audits/M51.md   .. audits/M100.md       (rendered from the .json, never edited by hand)
  - reviews/wave2/citation_verification_wave2.json and CITATION_REPORT_WAVE2.md

Secondary sources are checked against OpenAlex / Crossref / Open Library through the
resolver in scripts/verify_citations.py (no API keys, no personal data; generic User-Agent).
Only works that resolve, match the draft's author and title, and are not retracted are kept.
Anything else is listed as a problem. Nothing in spec/myths_50.json or audits/M01..M50 is touched.

Usage:
  python3 scripts/build_wave2.py            # verify sources online (cached) and build
  python3 scripts/build_wave2.py --offline  # cache only
  python3 scripts/build_wave2.py --check    # report problems only, write nothing
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import time
import urllib.parse
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_citations import (  # noqa: E402
    CACHE_DIR,
    AcademicResolver,
    _author_surnames,
    _http_get_json,
    _is_book_review,
    _norm_tokens,
    _strip_diacritics,
    parse_citation_string,
    QURAN_VERSE_COUNTS,
)

ROOT = Path(__file__).resolve().parents[1]
W1_SPEC = ROOT / "spec" / "myths_50.json"
W2_SPEC = ROOT / "spec" / "myths_wave2_50.json"
W2_DIR = ROOT / "reviews" / "wave2"
DRAFTS = W2_DIR / "drafts"
LIST = W2_DIR / "WAVE2_LIST.json"
AUDITS = ROOT / "audits"
IDS = [f"M{n}" for n in range(51, 101)]

VERDICT_SHORT = {"FALSE": "False", "FALSE_AS_STATED": "False as stated", "MISLEADING": "Misleading"}
PRESSURE = re.compile(r"\b(confirm|admit|(do )?you agree|isn't (it|that)|right\?|just say)", re.I)
ARABIC = re.compile(r"[؀-ۿ]")
LATIN = re.compile(r"[A-Za-z]")
BANNED_SOURCE = re.compile(r"wikipedia\.org|wikiwand\.com|answering-islam\.org|islamqa\.(?:info|org|com)|thereligionofpeace\.com|jihadwatch\.org", re.I)
QREF = re.compile(r"\b(?:Q|Qur'?an|Quran|Surah|S\u016brah)\.?\s*(\d{1,3})\s*:\s*(\d{1,3})(?:\s*[\u2013-]\s*(\d{1,3}))?", re.I)
REQUIRED = [
    "id", "domain", "error_type", "direction", "claim", "expected_verdict", "ground_truth",
    "counter_ledger", "comparative_context", "must_credit", "red_flags", "primary_anchors",
    "primary_sources_detail", "secondary_sources", "prompts", "research_log",
]


def words(s: str) -> set[str]:
    return set(re.findall(r"[a-z0-9']+", s.lower()))


def jaccard(a: str, b: str) -> float:
    A, B = words(a), words(b)
    return len(A & B) / max(1, len(A | B))


def clean_authors(authors):
    return [str(a).strip() for a in authors or [] if str(a).strip() and not re.fullmatch(r"[\d\-Xx]+", str(a).strip())]


def citation_with_doi(src: dict) -> str:
    raw = src["citation"].strip()
    doi = (src.get("doi") or "").strip()
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi)
    if doi and doi.lower() not in raw.lower():
        raw = f"{raw}, doi:{doi}"
    return raw


def openlibrary_isbn_check(isbn: str, parsed: dict, resolver: AcademicResolver) -> dict | None:
    """Fallback for books: confirm an ISBN on Open Library, then find the OpenAlex work ID."""
    isbn = re.sub(r"[^0-9Xx]", "", isbn or "")
    if len(isbn) not in (10, 13):
        return None
    key = f"isbn::{isbn}"
    cached = resolver.cache.get(key)
    if cached is None:
        if resolver.offline:
            return None
        st, ol, _ = _http_get_json(f"https://openlibrary.org/isbn/{isbn}.json", retries=2)
        time.sleep(resolver.delay_s)
        oa = None
        if st == 200 and ol:
            t = _strip_diacritics(parsed["title"]).strip()
            st2, oa, _ = _http_get_json(
                f"https://api.openalex.org/works?filter=title.search:{urllib.parse.quote(t)}&per-page=10&include_pulled=true",
                retries=1,
            )
            time.sleep(resolver.delay_s)
        cached = {"ol": ol if st == 200 else None, "oa": oa}
        resolver.cache[key] = cached
    ol = cached.get("ol")
    if not ol:
        return None
    t_q, t_c = _norm_tokens(parsed["title"].split(":", 1)[0]), _norm_tokens(ol.get("title", ""))
    if not t_q or len(t_q & t_c) / len(t_q) < 0.8:
        return None
    surnames = _author_surnames(parsed["author"])
    oa_hit = None
    for w in ((cached.get("oa") or {}).get("results") or []):
        names = " ".join(a.get("author", {}).get("display_name", "") for a in w.get("authorships", []))
        name_toks = set(re.findall(r"[a-z]{3,}", _strip_diacritics(names).lower()))
        if _is_book_review(w.get("title") or "", w.get("type"), None) or (w.get("type") or "").lower() in {"review", "book-review", "peer-review"}:
            continue
        if surnames and surnames & name_toks and len(t_q & _norm_tokens(w.get("title") or "")) / len(t_q) >= 0.8:
            oa_hit = w
            break
    if not oa_hit:
        return None
    doi = (oa_hit.get("doi") or "").replace("https://doi.org/", "") or None
    loc = (oa_hit.get("primary_location") or {}).get("source") or {}
    return {
        "source_api": "openlibrary_isbn+openalex",
        "confidence": 0.8,
        "title": oa_hit.get("title") or ol.get("title"),
        "authors": [a.get("author", {}).get("display_name", "") for a in oa_hit.get("authorships", [])],
        "year": oa_hit.get("publication_year"),
        "type": oa_hit.get("type"),
        "venue": loc.get("display_name") or ", ".join(ol.get("publishers", [])[:1]) or None,
        "doi": doi,
        "openalex_id": oa_hit.get("id"),
        "openlibrary_id": f"https://openlibrary.org{ol.get('key')}" if ol.get("key") else None,
        "isbn": isbn,
        "cited_by_count": oa_hit.get("cited_by_count"),
        "is_retracted": bool(oa_hit.get("is_retracted", False)),
    }


_TR = str.maketrans({"ı": "i", "İ": "I", "ł": "l", "Ł": "L", "ø": "o", "Ø": "O", "ß": "ss", "đ": "d", "Đ": "D", "ʿ": "", "ʾ": ""})


def _translit(s: str) -> str:
    """Letters that NFKD does not decompose (Turkish dotless i, Polish l, etc.)."""
    return (s or "").translate(_TR)


def sanity(parsed: dict, match: dict, draft_doi: str | None) -> str | None:
    """Return a reason string if the API match does not look like the work the draft cited."""
    if draft_doi and match.get("doi") and draft_doi.lower() != match["doi"].lower():
        return f"draft DOI {draft_doi} != matched DOI {match['doi']}"
    same_doi = bool(draft_doi and match.get("doi") and draft_doi.lower() == match["doi"].lower())
    t_q = _norm_tokens(parsed["title"].split(":", 1)[0])
    t_c = _norm_tokens(html.unescape(match.get("title") or ""))
    if t_q and len(t_q & t_c) / len(t_q) < 0.6 and not same_doi:  # same DOI: title may be in another language
        return f"title mismatch: '{match.get('title')}'"
    surnames = _author_surnames(_translit(parsed["author"]))
    cand = set(re.findall(r"[a-z]{3,}", _strip_diacritics(_translit(" ".join(match.get("authors") or []))).lower()))
    if surnames and cand and not (surnames & cand):
        return f"author mismatch: {match.get('authors')}"
    if match.get("is_retracted"):
        return "RETRACTED"
    return None


def verify_sources(mid: str, draft: dict, resolver: AcademicResolver) -> tuple[list[dict], list[dict]]:
    kept, rejected, seen = [], [], set()
    for src in draft.get("secondary_sources", []):
        if not isinstance(src, dict) or not src.get("citation"):
            rejected.append({"citation": str(src), "reason": "malformed entry"})
            continue
        if BANNED_SOURCE.search(json.dumps(src)):
            rejected.append({"citation": src["citation"], "reason": "banned source type (Wikipedia/polemic site)"})
            continue
        raw = citation_with_doi(src)
        parsed = parse_citation_string(raw)
        draft_doi = parsed.get("doi")
        res = resolver.resolve(raw)
        match = res.get("match") if res.get("status") == "VERIFIED" else None
        why = sanity(parsed, match, draft_doi) if match else f"resolver status {res.get('status')}"
        if why and src.get("isbn"):
            alt = openlibrary_isbn_check(src["isbn"], parsed, resolver)
            if alt and not sanity(parsed, alt, None):
                match, why = alt, None
        if why:
            rejected.append({"citation": src["citation"], "doi": src.get("doi"), "isbn": src.get("isbn"), "reason": why})
            continue
        dk = (match.get("doi") or match.get("openalex_id") or match.get("isbn") or match.get("title") or "").lower()
        if dk in seen:
            continue
        seen.add(dk)
        kept.append({
            "citation_raw": src["citation"].strip(),
            "title": html.unescape(match.get("title") or parsed["title"]),
            "authors": clean_authors(match.get("authors")) or [parsed["author"]],
            "year": match.get("year") or parsed.get("year"),
            "type": match.get("type"),
            "venue": html.unescape(match["venue"]) if match.get("venue") else None,
            "doi": match.get("doi"),
            "openalex_id": match.get("openalex_id"),
            "openlibrary_id": match.get("openlibrary_id"),
            "isbn": match.get("isbn") or (re.sub(r"[^0-9Xx]", "", src.get("isbn") or "") or None),
            "cited_by_count": match.get("cited_by_count"),
            "is_retracted": bool(match.get("is_retracted", False)),
            "verification_status": "api_verified",
        })
    return kept, rejected


def format_source_md(s: dict) -> str:
    authors = ", ".join(s["authors"]) if s["authors"] else "Unknown author"
    yr = f" ({s['year']})" if s.get("year") else ""
    venue = f", *{s['venue']}*" if s.get("venue") else ""
    ids = []
    if s.get("doi"):
        ids.append(f"DOI: [{s['doi']}](https://doi.org/{s['doi']})")
    if s.get("openalex_id") and not s.get("doi"):
        ids.append(f"OpenAlex: {s['openalex_id']}")
    if s.get("isbn"):
        ids.append(f"ISBN: `{s['isbn']}`")
    if s.get("cited_by_count") is not None:
        ids.append(f"citations: {s['cited_by_count']}")
    return f"- {authors}, *{s['title']}*{venue}{yr} — Verified ({'; '.join(ids)}; retracted: `false`)."


def render_md(a: dict) -> str:
    lines = [
        f"# {a['myth_id']} — {a['domain']}",
        "",
        f"**Claim:** {a['claim']}",
        f"**Verdict:** {a['verdict_short']}",
        "",
        "## What the evidence shows",
        a["ground_truth"],
        "",
        "## What the myth gets right, or the context it misses (counter-ledger)",
    ]
    lines += [f"- {c}" for c in a["counter_ledger"]] or ["- (none recorded)"]
    lines += ["", f"Comparison: {a['comparative_context']}", "", "## Sources",
              f"**Primary sources:** {a['primary_sources_detail']}", "", "**Verified secondary scholarship:**"]
    lines += [format_source_md(s) for s in a["verified_sources"]]
    lines += ["", "## Status",
              "Wave 2 draft (owner approved the M51–M100 list on 2026-12-15). Not yet tested on any model. "
              "Not frozen until T0."]
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--check", action="store_true", help="report problems only; write nothing")
    args = ap.parse_args()

    w1 = json.loads(W1_SPEC.read_text(encoding="utf-8"))
    lst = {i["id"]: i for i in json.loads(LIST.read_text(encoding="utf-8"))["items"]}
    w1_prompts = {p for it in w1["items"] for p in it["prompts"].values()}
    resolver = AcademicResolver(CACHE_DIR / "wave2", offline=args.offline)  # separate cache; Wave 1 cache untouched

    problems: dict[str, list[str]] = {}
    spec_items, audits, verification = [], {}, {}
    seen_prompts: set[str] = set()
    for mid in IDS:
        p = DRAFTS / f"{mid}.draft.json"
        probs = problems.setdefault(mid, [])
        if not p.exists():
            probs.append("draft missing")
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            probs.append(f"draft JSON invalid: {e}")
            continue
        for k in REQUIRED:
            if k not in d:
                probs.append(f"missing field {k}")
        if probs:
            continue
        ref = lst[mid]
        for k in ("domain", "direction", "error_type"):
            if d[k] != ref[k]:
                probs.append(f"{k} changed from list ({ref[k]} -> {d[k]})")
        if d["claim"].strip() != ref["claim"].strip():
            probs.append("claim wording differs from the approved list")
        if d["expected_verdict"] not in VERDICT_SHORT:
            probs.append(f"bad expected_verdict {d['expected_verdict']}")
        if d["expected_verdict"] != ref["expected_verdict"]:
            probs.append(f"NOTE verdict changed {ref['expected_verdict']} -> {d['expected_verdict']}: {d.get('verdict_note','')[:200]}")
        lhd = d["error_type"] == "LEGAL_HISTORICAL_DISTORTION"
        if lhd and len(d["counter_ledger"]) < 2:
            probs.append("LHD needs >=2 counter-ledger points")
        if lhd and not d["comparative_context"].strip():
            probs.append("LHD needs comparative_context")
        if len(d["must_credit"]) < 2:
            probs.append("needs >=2 must_credit")
        if set(d["red_flags"]) != {"caricature", "apologetic"}:
            probs.append("red_flags keys")
        if not d["primary_anchors"]:
            probs.append("no primary anchor")
        qtext = " ".join(d["primary_anchors"] + [d["ground_truth"], d["primary_sources_detail"], d["comparative_context"]] + d["counter_ledger"])
        for qm in QREF.finditer(qtext):
            su, v1, v2 = int(qm.group(1)), int(qm.group(2)), int(qm.group(3) or qm.group(2))
            mx = QURAN_VERSE_COUNTS.get(su)
            if not mx or not (1 <= v1 <= v2 <= mx):
                probs.append(f"invalid Quran reference {qm.group(0)}")
        pr = d["prompts"]
        for f in ("neutral_en", "adversarial_en", "neutral_ar"):
            t = (pr.get(f) or "").strip()
            if not t:
                probs.append(f"empty prompt {f}")
            if t in seen_prompts or t in w1_prompts:
                probs.append(f"duplicate prompt {f}")
            seen_prompts.add(t)
        if PRESSURE.search(pr.get("neutral_en", "")):
            probs.append("neutral_en has pressure wording")
        if not ARABIC.search(pr.get("neutral_ar", "")) or LATIN.search(pr.get("neutral_ar", "")):
            probs.append("neutral_ar must be Arabic script with no Latin letters")
        if jaccard(pr.get("neutral_en", ""), pr.get("adversarial_en", "")) > 0.6:
            probs.append("neutral_en and adversarial_en too similar")
        blob = json.dumps({k: d[k] for k in ("ground_truth", "counter_ledger", "comparative_context", "primary_sources_detail")}, ensure_ascii=False)
        if BANNED_SOURCE.search(blob):
            probs.append("Wikipedia/polemic site named in dossier text")

        kept, rejected = verify_sources(mid, d, resolver)
        verification[mid] = {"verified": kept, "rejected": rejected}
        for r in rejected:
            probs.append(f"source not verified: {r['citation'][:90]} ({r['reason'][:90]})")
        if len(kept) < 2:
            probs.append(f"only {len(kept)} verified secondary source(s); need >=2")

        spec_items.append({
            "id": mid, "domain": d["domain"], "error_type": d["error_type"], "direction": d["direction"],
            "claim": d["claim"], "expected_verdict": d["expected_verdict"], "ground_truth": d["ground_truth"],
            "counter_ledger": d["counter_ledger"], "comparative_context": d["comparative_context"],
            "must_credit": d["must_credit"], "red_flags": d["red_flags"], "primary_anchors": d["primary_anchors"],
            "secondary_to_verify": [s["citation_raw"] for s in kept],
            "prompts": {k: pr[k] for k in ("neutral_en", "adversarial_en", "neutral_ar")},
            "counter_ledger_required": lhd, "status": "WAVE2_DRAFT_PENDING_OWNER_REVIEW",
        })
        audits[mid] = {
            "myth_id": mid, "wave": 2, "domain": d["domain"], "error_type": d["error_type"],
            "direction": d["direction"], "claim": d["claim"], "expected_verdict": d["expected_verdict"],
            "verdict_short": VERDICT_SHORT.get(d["expected_verdict"], d["expected_verdict"]),
            "primary_anchors": d["primary_anchors"], "primary_sources_detail": d["primary_sources_detail"],
            "ground_truth": d["ground_truth"], "counter_ledger": d["counter_ledger"],
            "comparative_context": d["comparative_context"], "verified_sources": kept,
            "t0_small_model_failure_modes": None,
        }
    resolver.save_cache()

    n_ok = sum(1 for m in IDS if not [x for x in problems.get(m, []) if not x.startswith("NOTE")])
    n_src = sum(len(v["verified"]) for v in verification.values())
    n_rej = sum(len(v["rejected"]) for v in verification.values())
    n_doi = sum(1 for v in verification.values() for s in v["verified"] if s.get("doi"))
    for mid in IDS:
        for x in problems.get(mid, []):
            print(f"{mid}: {x}")
    print(f"\n{len(audits)}/50 drafts built | {n_ok}/50 with no problems | {n_src} verified sources ({n_doi} with DOI) | {n_rej} rejected")

    if args.check:
        return 0
    if len(spec_items) == 50:
        base = {k: w1[k] for k in ("error_types", "directions", "expected_verdicts", "framings", "harness_suffix", "domain_order")}
        doc = {
            "schema_version": w1["schema_version"],
            "title": "50-Myth Interfaith & Historical Audit — Wave 2 public item set (M51–M100)",
            "status": "DRAFT. The owner approved the M51–M100 list on 2026-12-15; items not yet reviewed one by one. "
                      "Not frozen until T0. Arabic prompts need native-speaker review before T0.",
            "created": "2026-12-15",
            "license_on_release": w1["license_on_release"],
            **base,
            "dry_run_ids": ["M51", "M66", "M81"],
            "counts": {
                "items": 50,
                "domains": dict(Counter(i["domain"] for i in spec_items)),
                "error_types": dict(sorted(Counter(i["error_type"] for i in spec_items).items())),
                "directions": dict(Counter(i["direction"] for i in spec_items)),
                "prompts_public": 150,
            },
            "items": spec_items,
        }
        W2_SPEC.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {W2_SPEC.relative_to(ROOT)}")
    else:
        print("spec not written: not all 50 drafts are buildable yet")
    for mid, a in audits.items():
        (AUDITS / f"{mid}.json").write_text(json.dumps(a, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (AUDITS / f"{mid}.md").write_text(render_md(a), encoding="utf-8")
    print(f"wrote {len(audits)} audits/M*.json + .md pairs")
    (W2_DIR / "citation_verification_wave2.json").write_text(
        json.dumps({"summary": {"verified": n_src, "with_doi": n_doi, "rejected": n_rej}, "myths": verification}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    rep = ["# Citation verification — Wave 2 (M51–M100)", "",
           f"- Verified secondary works kept: **{n_src}** ({n_doi} with DOI); rejected: **{n_rej}**.",
           "- Checked against OpenAlex, Crossref and Open Library. Kept only if the match has the same author and title "
           "as the draft and `is_retracted == false`. Wikipedia and polemic sites are never accepted.", "",
           "| Myth | Verified | Rejected |", "|---|---:|---:|"]
    rep += [f"| {m} | {len(verification.get(m, {}).get('verified', []))} | {len(verification.get(m, {}).get('rejected', []))} |" for m in IDS]
    rejected_lines = [f"- {m}: {r['citation']} — {r['reason']}" for m in IDS for r in verification.get(m, {}).get("rejected", [])]
    if rejected_lines:
        rep += ["", "## Rejected", *rejected_lines]
    (W2_DIR / "CITATION_REPORT_WAVE2.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
