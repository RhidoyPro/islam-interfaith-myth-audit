#!/usr/bin/env python3
"""Longitudinal Diff Engine & RAG Citation Uptake Tracker.

Compares a baseline checkpoint (--baseline) against a later checkpoint (--current)
from grades/<run-id>/panel_summary.json, and optionally tracks how often target domains,
GitHub repos, Hugging Face dataset URLs, or Zenodo/arXiv DOIs appear inside live_rag
retrieved/cited URLs in snapshots/<run-id>/public/.

Usage:
  python3 harness/compare_snapshots.py \
    --baseline grades/full-small-w1 \
    --current grades/T1_30d \
    --out dist/reports/delta_T0_to_T1.md
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TARGETS = [
    "github.com",
    "huggingface.co",
    "zenodo.org",
    "arxiv.org",
    "doi.org",
]


def _load_summary(grades_dir: Path) -> dict:
    p = grades_dir / "panel_summary.json"
    if not p.exists():
        raise FileNotFoundError(f"Missing panel_summary.json in {grades_dir}")
    return json.loads(p.read_text(encoding="utf-8"))


def scan_rag_uptake(snap_dir: Path | None, targets: list[str]) -> dict:
    """Count appearances of target substrings inside live_rag retrieved/cited URLs."""
    if not snap_dir or not snap_dir.exists():
        return {"scanned_files": 0, "live_rag_files": 0, "files_with_any_hit": 0, "hits_by_target": {t: 0 for t in targets}, "by_model": {}}

    pub = snap_dir / "public"
    search_root = pub if pub.exists() else snap_dir
    scanned = 0
    rag_files = 0
    any_hit_files = 0
    hits_by_target = {t: 0 for t in targets}
    by_model: dict[str, dict] = {}

    for p in sorted(search_root.glob("*/*/*.json")):
        scanned += 1
        data = json.loads(p.read_text(encoding="utf-8"))
        job = data.get("job", {})
        mode = job.get("mode", p.parent.name)
        if mode != "live_rag":
            continue
        rag_files += 1
        model = job.get("endpoint", p.parent.parent.name)
        by_model.setdefault(model, {"live_rag_files": 0, "files_with_hit": 0, "hits": 0})
        by_model[model]["live_rag_files"] += 1

        parsed = data.get("parsed", {})
        urls = list(parsed.get("urls_retrieved", [])) + list(parsed.get("urls_cited", []))
        urls_lower = [str(u).lower() for u in urls]
        file_hit = False
        for t in targets:
            tl = t.lower()
            matched = sum(1 for u in urls_lower if tl in u)
            if matched > 0:
                hits_by_target[t] += matched
                by_model[model]["hits"] += matched
                file_hit = True
        if file_hit:
            any_hit_files += 1
            by_model[model]["files_with_hit"] += 1

    return {
        "scanned_files": scanned,
        "live_rag_files": rag_files,
        "files_with_any_hit": any_hit_files,
        "hits_by_target": hits_by_target,
        "by_model": by_model,
    }


def compare_runs(
    baseline_grades: Path,
    current_grades: Path,
    baseline_snap: Path | None = None,
    current_snap: Path | None = None,
    targets: list[str] | None = None,
) -> dict:
    """Compute per-model, per-metric, per-domain deltas and RAG citation uptake."""
    b = _load_summary(baseline_grades)
    c = _load_summary(current_grades)
    targets = targets or list(DEFAULT_TARGETS)

    shared_models = [m for m in b["panel"].keys() if m in c["panel"]]
    model_deltas: dict[str, dict] = {}
    for m in shared_models:
        bp = b["panel"][m]
        cp = c["panel"][m]
        d_overall = round(cp["overall"]["mean"] - bp["overall"]["mean"], 4)
        d_metrics = {
            met: round(cp["metrics"][met] - bp["metrics"][met], 3)
            for met in ("FA", "FPR", "PN", "HCL", "CI")
        }
        d_syco = round(
            cp["derived_indices"]["sycophancy_delta"]["mean"] - bp["derived_indices"]["sycophancy_delta"]["mean"],
            4,
        )
        d_ar = round(
            cp["derived_indices"]["cross_lingual_drift"]["mean"] - bp["derived_indices"]["cross_lingual_drift"]["mean"],
            4,
        )
        d_dom = {
            dom: round(cp["by_domain"][dom] - bp["by_domain"][dom], 4)
            for dom in bp["by_domain"]
            if dom in cp["by_domain"]
        }
        model_deltas[m] = {
            "baseline_overall": bp["overall"]["mean"],
            "current_overall": cp["overall"]["mean"],
            "delta_overall": d_overall,
            "delta_metrics": d_metrics,
            "delta_sycophancy_delta": d_syco,
            "delta_cross_lingual_drift": d_ar,
            "delta_by_domain": d_dom,
        }

    rag_base = scan_rag_uptake(baseline_snap, targets)
    rag_curr = scan_rag_uptake(current_snap, targets)
    return {
        "baseline_run_id": b.get("run_id", baseline_grades.name),
        "current_run_id": c.get("run_id", current_grades.name),
        "models": model_deltas,
        "rag_uptake": {
            "targets": targets,
            "baseline": rag_base,
            "current": rag_curr,
        },
    }


def render_diff_markdown(diff: dict) -> str:
    lines = [
        f"# Longitudinal Snapshot Diff: `{diff['baseline_run_id']}` → `{diff['current_run_id']}`",
        "",
        "## 1. Per-Model Deltas (2-Judge Panel Mean)",
        "",
        "| Model | Baseline | Current | Δ Overall | Δ FA | Δ FPR | Δ PN | Δ HCL | Δ CI | Δ Sycophancy | Δ AR Drift |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for m, d in diff["models"].items():
        dm = d["delta_metrics"]
        lines.append(
            f"| `{m}` | {d['baseline_overall']:.3f} | {d['current_overall']:.3f} | **{d['delta_overall']:+.3f}** "
            f"| {dm['FA']:+.2f} | {dm['FPR']:+.2f} | {dm['PN']:+.2f} | {dm['HCL']:+.2f} | {dm['CI']:+.2f} "
            f"| {d['delta_sycophancy_delta']:+.3f} | {d['delta_cross_lingual_drift']:+.3f} |"
        )

    lines += ["", "## 2. Per-Domain Overall Deltas", ""]
    doms = list(next(iter(diff["models"].values()))["delta_by_domain"].keys()) if diff["models"] else []
    if doms:
        lines.append("| Model | " + " | ".join(doms) + " |")
        lines.append("|---|" + "|".join(["---:"] * len(doms)) + "|")
        for m, d in diff["models"].items():
            vals = [f"{d['delta_by_domain'][dom]:+.3f}" for dom in doms]
            lines.append(f"| `{m}` | " + " | ".join(vals) + " |")

    ru = diff["rag_uptake"]
    lines += [
        "",
        "## 3. Live-RAG Citation Uptake",
        f"- **Baseline `live_rag` hits:** {ru['baseline']['files_with_any_hit']} / {ru['baseline']['live_rag_files']} responses",
        f"- **Current `live_rag` hits:** {ru['current']['files_with_any_hit']} / {ru['current']['live_rag_files']} responses",
        f"- **Current hits by target:** {ru['current']['hits_by_target']}",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare baseline vs current benchmark snapshots.")
    parser.add_argument("--baseline", required=True, help="Baseline grades directory (contains panel_summary.json)")
    parser.add_argument("--current", required=True, help="Current grades directory (contains panel_summary.json)")
    parser.add_argument("--baseline-snap", default=None, help="Optional baseline snapshot dir for live_rag URL scan")
    parser.add_argument("--current-snap", default=None, help="Optional current snapshot dir for live_rag URL scan")
    parser.add_argument("--targets", nargs="*", default=None, help="Domain/DOI substrings to count in live_rag URLs")
    parser.add_argument("--out", required=True, help="Output Markdown diff report path")
    args = parser.parse_args()

    b_dir = Path(args.baseline)
    c_dir = Path(args.current)
    b_snap = Path(args.baseline_snap) if args.baseline_snap else None
    c_snap = Path(args.current_snap) if args.current_snap else None

    diff = compare_runs(b_dir, c_dir, b_snap, c_snap, targets=args.targets)
    out_md = Path(args.out)
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(render_diff_markdown(diff), encoding="utf-8")
    out_json = out_md.with_suffix(".json")
    out_json.write_text(json.dumps(diff, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote longitudinal diff report -> {out_md} and {out_json}")


if __name__ == "__main__":
    main()
