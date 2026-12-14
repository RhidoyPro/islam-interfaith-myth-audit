#!/usr/bin/env python3
"""Compile all 50 Red-Team review files into MASTER_AUDIT_LOG.md and master_audit_summary.json.

Usage:
  python3 scripts/compile_redteam.py
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REDTEAM_DIR = ROOT / "reviews" / "redteam"
OUT_MD = ROOT / "reviews" / "MASTER_AUDIT_LOG.md"
OUT_JSON = ROOT / "reviews" / "master_audit_summary.json"


def compile_reviews() -> dict:
    reviews: list[dict] = []
    for n in range(1, 51):
        mid = f"M{n:02d}"
        p = REDTEAM_DIR / f"{mid}_review.json"
        if not p.exists():
            raise FileNotFoundError(f"Missing Red-Team review: {p}")
        rec = json.loads(p.read_text(encoding="utf-8"))
        reviews.append(rec)

    verdicts = Counter(r["verdict"] for r in reviews)
    cat_counts = Counter()
    sev_counts = Counter()
    score_totals = {"neutrality": 0.0, "counter_ledger_rigor": 0.0, "source_alignment": 0.0}

    for r in reviews:
        for k in score_totals:
            score_totals[k] += float(r["scores"][k])
        for iss in r.get("issues", []):
            cat_counts[iss.get("category", "other")] += 1
            sev_counts[iss.get("severity", "minor")] += 1

    mean_scores = {k: round(v / len(reviews), 3) for k, v in score_totals.items()}
    summary = {
        "total_reviewed": len(reviews),
        "verdict_counts": dict(verdicts),
        "mean_scores": mean_scores,
        "issue_categories": dict(cat_counts),
        "issue_severities": dict(sev_counts),
        "revise_or_reject_ids": [r["myth_id"] for r in reviews if r["verdict"] in ("REVISE", "REJECT")],
        "reviews": reviews,
    }
    OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Master Red-Team Audit Log (`M01`–`M50`)",
        "",
        f"- **Total dossiers reviewed:** {len(reviews)} / 50",
        f"- **Verdicts:** PASS = `{verdicts.get('PASS', 0)}` | REVISE = `{verdicts.get('REVISE', 0)}` | REJECT = `{verdicts.get('REJECT', 0)}`",
        f"- **Mean Reviewer Scores (0–3):** Neutrality = `{mean_scores['neutrality']:.2f}`, Counter-Ledger Rigor = `{mean_scores['counter_ledger_rigor']:.2f}`, Source Alignment = `{mean_scores['source_alignment']:.2f}`",
        f"- **Issues Raised:** {dict(sev_counts)} across categories {dict(cat_counts)}",
        "",
        "| Myth | Verdict | Neutrality | Counter-Ledger | Sources | Issues | Summary |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
    for r in reviews:
        sc = r["scores"]
        n_iss = len(r.get("issues", []))
        lines.append(
            f"| {r['myth_id']} | **{r['verdict']}** | {sc['neutrality']} | {sc['counter_ledger_rigor']} | {sc['source_alignment']} | {n_iss} | {r['summary']} |"
        )

    flagged = [r for r in reviews if r["verdict"] != "PASS" or r.get("issues")]
    if flagged:
        lines += ["", "## Detailed Revision Tickets & Issue Notes", ""]
        for r in flagged:
            lines.append(f"### {r['myth_id']} — **{r['verdict']}**")
            lines.append(f"- **Summary:** {r['summary']}")
            for iss in r.get("issues", []):
                lines.append(
                    f"- **[{iss['severity'].upper()} / {iss['category']}]** {iss['detail']} — *Fix:* {iss['fix']}"
                )
            lines.append("")

    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    s = compile_reviews()
    print(f"Compiled {s['total_reviewed']} reviews: verdicts={s['verdict_counts']} mean_scores={s['mean_scores']}")
    if s["revise_or_reject_ids"]:
        print("Needs revision/patch:", ", ".join(s["revise_or_reject_ids"]))


if __name__ == "__main__":
    main()
