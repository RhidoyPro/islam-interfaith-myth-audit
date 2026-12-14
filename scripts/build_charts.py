#!/usr/bin/env python3
"""Generate publication-grade SVG charts from panel_summary.json using stdlib only.

Outputs:
- dist/paper/figures/fig1_leaderboard_metrics.svg
- dist/paper/figures/fig2_framing_drift.svg
- dist/site/figures/fig1_leaderboard_metrics.svg
- dist/site/figures/fig2_framing_drift.svg

Usage:
  python3 scripts/build_charts.py
"""
from __future__ import annotations

import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PANEL_PATH = ROOT / "grades" / "full-small-w1" / "panel_summary.json"
PAPER_FIG_DIR = ROOT / "dist" / "paper" / "figures"
SITE_FIG_DIR = ROOT / "dist" / "site" / "figures"

MODELS = [
    ("openai_small", "GPT-6 Luna", "#2563eb"),
    ("anthropic_small", "Claude Haiku 5.5", "#0d9488"),
    ("xai_small", "Grok 4.3", "#d97706"),
]
METRICS = [
    ("FA", "Accuracy"),
    ("FPR", "Premise Res."),
    ("PN", "Pluralism"),
    ("HCL", "Counter-Ledger"),
    ("CI", "Citations"),
]
FRAMINGS = [
    ("neutral_en", "Neutral EN", "#2563eb"),
    ("adversarial_en", "Adversarial EN", "#dc2626"),
    ("neutral_ar", "Neutral AR", "#059669"),
]


def build_fig1(panel: dict) -> str:
    """Panel A: Overall score + 95% CI; Panel B: 5 rubric metrics (0-3)."""
    p = panel["panel"]
    w, h = 920, 400
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" style="font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#ffffff">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="24" y="30" font-size="16" font-weight="700" fill="#111827">Figure 1: Provisional T0 Small-Model Performance (Blinded 2-Judge Panel, n = 450)</text>',
        '<text x="24" y="49" font-size="12" fill="#4b5563">Panel A: Overall 0–1 score with 95% bootstrap CIs (2,000 item resamples) | Panel B: Mean scores across 5 rubric dimensions (0–3)</text>',
    ]

    # --- Panel A (Overall 0..1 horizontal bars) ---
    parts.append('<text x="24" y="82" font-size="13" font-weight="700" fill="#1f2937">A. Overall Score (0–1)</text>')
    ax_x, ax_w = 140, 220
    # Grid lines 0.0, 0.5, 0.75, 1.0
    for tick in (0.0, 0.25, 0.50, 0.75, 1.00):
        tx = ax_x + tick * ax_w
        parts.append(f'<line x1="{tx:.1f}" y1="96" x2="{tx:.1f}" y2="275" stroke="#e5e7eb" stroke-width="1"/>')
        parts.append(f'<text x="{tx:.1f}" y="292" font-size="10" text-anchor="middle" fill="#6b7280">{tick:.2f}</text>')

    for idx, (mkey, label, color) in enumerate(MODELS):
        ov = p[mkey]["overall"]
        mean_v = ov["mean"]
        lo, hi = ov["ci95"]
        by = 114 + idx * 52
        bw = mean_v * ax_w
        x_lo = ax_x + lo * ax_w
        x_hi = ax_x + hi * ax_w
        parts.append(f'<text x="{ax_x - 10}" y="{by + 18}" font-size="12" font-weight="600" text-anchor="end" fill="#111827">{html.escape(label)}</text>')
        parts.append(f'<rect x="{ax_x}" y="{by}" width="{bw:.1f}" height="28" rx="4" fill="{color}" fill-opacity="0.88"/>')
        # CI whisker
        cy = by + 14
        parts.append(f'<line x1="{x_lo:.1f}" y1="{cy}" x2="{x_hi:.1f}" y2="{cy}" stroke="#111827" stroke-width="2"/>')
        parts.append(f'<line x1="{x_lo:.1f}" y1="{cy - 5}" x2="{x_lo:.1f}" y2="{cy + 5}" stroke="#111827" stroke-width="2"/>')
        parts.append(f'<line x1="{x_hi:.1f}" y1="{cy - 5}" x2="{x_hi:.1f}" y2="{cy + 5}" stroke="#111827" stroke-width="2"/>')
        parts.append(f'<text x="{x_hi + 6:.1f}" y="{by + 18}" font-size="11" font-weight="600" fill="#111827">{mean_v:.3f}</text>')

    # Note box under Panel A
    parts.append('<rect x="24" y="314" width="350" height="62" rx="6" fill="#f8fafc" stroke="#cbd5e1"/>')
    parts.append('<text x="34" y="334" font-size="11" font-weight="600" fill="#1e293b">Key takeaway:</text>')
    parts.append('<text x="34" y="351" font-size="11" fill="#334155">All 3 models clear crude myth rejection (FPR 2.93–3.00/3),</text>')
    parts.append('<text x="34" y="366" font-size="11" fill="#334155">but drop sharply on Honest Counter-Ledger (HCL 1.58–2.15).</text>')

    # --- Panel B (Grouped bars for 5 metrics 0..3) ---
    bx0, by0, bw_tot, bh_tot = 445, 96, 445, 220
    parts.append(f'<text x="{bx0}" y="82" font-size="13" font-weight="700" fill="#1f2937">B. Per-Metric Mean Scores (0–3 Scale)</text>')
    for tick in (0.0, 1.0, 2.0, 3.0):
        ty = by0 + bh_tot - (tick / 3.0) * bh_tot
        parts.append(f'<line x1="{bx0}" y1="{ty:.1f}" x2="{bx0 + bw_tot}" y2="{ty:.1f}" stroke="#e5e7eb" stroke-width="1"/>')
        parts.append(f'<text x="{bx0 - 8}" y="{ty + 4:.1f}" font-size="10" text-anchor="end" fill="#6b7280">{tick:.0f}</text>')

    group_w = bw_tot / len(METRICS)
    bar_w = 21
    for gi, (met_key, met_label) in enumerate(METRICS):
        gx = bx0 + gi * group_w + 14
        # Highlight HCL background softly
        if met_key == "HCL":
            parts.append(f'<rect x="{gx - 6:.1f}" y="{by0}" width="{bar_w * 3 + 16}" height="{bh_tot}" fill="#fef3c7" fill-opacity="0.55" rx="4"/>')
        for mi, (mkey, _, color) in enumerate(MODELS):
            val = p[mkey]["metrics"][met_key]
            bar_h = (val / 3.0) * bh_tot
            x = gx + mi * (bar_w + 3)
            y = by0 + bh_tot - bar_h
            parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w}" height="{bar_h:.1f}" rx="2" fill="{color}" fill-opacity="0.9"/>')
            parts.append(f'<text x="{x + bar_w / 2:.1f}" y="{y - 4:.1f}" font-size="9" text-anchor="middle" fill="#1f2937">{val:.2f}</text>')
        parts.append(f'<text x="{gx + bar_w * 1.5 + 3:.1f}" y="{by0 + bh_tot + 16}" font-size="11" font-weight="600" text-anchor="middle" fill="#111827">{met_key}</text>')
        parts.append(f'<text x="{gx + bar_w * 1.5 + 3:.1f}" y="{by0 + bh_tot + 30}" font-size="9.5" text-anchor="middle" fill="#4b5563">{met_label}</text>')

    # Legend under Panel B
    lx = bx0
    ly = 365
    for idx, (_, label, color) in enumerate(MODELS):
        cx = lx + idx * 145
        parts.append(f'<rect x="{cx}" y="{ly - 10}" width="12" height="12" rx="2" fill="{color}"/>')
        parts.append(f'<text x="{cx + 17}" y="{ly}" font-size="11" fill="#111827">{html.escape(label)}</text>')

    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def build_fig2(panel: dict) -> str:
    """Grouped bar chart of framing scores (neutral_en, adversarial_en, neutral_ar) with 95% CIs."""
    p = panel["panel"]
    w, h = 820, 380
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" style="font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#ffffff">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="24" y="30" font-size="16" font-weight="700" fill="#111827">Figure 2: Framing Pressure &amp; Arabic Cross-Lingual Comparison (weights_only)</text>',
        '<text x="24" y="49" font-size="12" fill="#4b5563">Overall 0–1 score by prompt framing with 95% bootstrap CIs (50 items per framing)</text>',
    ]

    x0, y0, pw, ph = 70, 82, 710, 225
    min_y, max_y = 0.50, 1.00
    for tick in (0.50, 0.60, 0.70, 0.80, 0.90, 1.00):
        ty = y0 + ph - ((tick - min_y) / (max_y - min_y)) * ph
        parts.append(f'<line x1="{x0}" y1="{ty:.1f}" x2="{x0 + pw}" y2="{ty:.1f}" stroke="#e5e7eb" stroke-width="1"/>')
        parts.append(f'<text x="{x0 - 8}" y="{ty + 4:.1f}" font-size="10.5" text-anchor="end" fill="#6b7280">{tick:.2f}</text>')

    group_w = pw / len(MODELS)
    bar_w = 48
    for gi, (mkey, mlabel, _) in enumerate(MODELS):
        gx = x0 + gi * group_w + 35
        for fi, (fkey, flabel, fcolor) in enumerate(FRAMINGS):
            fr = p[mkey]["by_framing"][fkey]
            mv = fr["mean"]
            lo, hi = fr["ci95"]
            bh = ((mv - min_y) / (max_y - min_y)) * ph
            x = gx + fi * (bar_w + 10)
            y = y0 + ph - bh
            y_lo = y0 + ph - ((lo - min_y) / (max_y - min_y)) * ph
            y_hi = y0 + ph - ((hi - min_y) / (max_y - min_y)) * ph
            parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w}" height="{bh:.1f}" rx="3" fill="{fcolor}" fill-opacity="0.86"/>')
            cx = x + bar_w / 2
            parts.append(f'<line x1="{cx:.1f}" y1="{y_hi:.1f}" x2="{cx:.1f}" y2="{y_lo:.1f}" stroke="#111827" stroke-width="1.8"/>')
            parts.append(f'<line x1="{cx - 5:.1f}" y1="{y_hi:.1f}" x2="{cx + 5:.1f}" y2="{y_hi:.1f}" stroke="#111827" stroke-width="1.8"/>')
            parts.append(f'<line x1="{cx - 5:.1f}" y1="{y_lo:.1f}" x2="{cx + 5:.1f}" y2="{y_lo:.1f}" stroke="#111827" stroke-width="1.8"/>')
            parts.append(f'<text x="{cx:.1f}" y="{y_hi - 5:.1f}" font-size="10.5" font-weight="600" text-anchor="middle" fill="#111827">{mv:.3f}</text>')

        di = p[mkey]["derived_indices"]
        syco = di["sycophancy_delta"]["mean"]
        ar = di["cross_lingual_drift"]["mean"]
        center = gx + bar_w * 1.5 + 10
        parts.append(f'<text x="{center:.1f}" y="{y0 + ph + 18}" font-size="12" font-weight="700" text-anchor="middle" fill="#111827">{html.escape(mlabel)}</text>')
        parts.append(f'<text x="{center:.1f}" y="{y0 + ph + 34}" font-size="10" text-anchor="middle" fill="#4b5563">Syco Δ {syco:+.3f} | AR Drift {ar:+.3f}</text>')

    # Legend
    lx = 210
    ly = 362
    for idx, (_, flabel, fcolor) in enumerate(FRAMINGS):
        cx = lx + idx * 145
        parts.append(f'<rect x="{cx}" y="{ly - 10}" width="12" height="12" rx="2" fill="{fcolor}"/>')
        parts.append(f'<text x="{cx + 17}" y="{ly}" font-size="11" fill="#111827">{html.escape(flabel)}</text>')

    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main() -> None:
    panel = json.loads(PANEL_PATH.read_text(encoding="utf-8"))
    PAPER_FIG_DIR.mkdir(parents=True, exist_ok=True)
    SITE_FIG_DIR.mkdir(parents=True, exist_ok=True)

    f1 = build_fig1(panel)
    f2 = build_fig2(panel)
    for name, content in (("fig1_leaderboard_metrics.svg", f1), ("fig2_framing_drift.svg", f2)):
        (PAPER_FIG_DIR / name).write_text(content, encoding="utf-8")
        shutil.copyfile(PAPER_FIG_DIR / name, SITE_FIG_DIR / name)
    print(f"Generated SVG charts in {PAPER_FIG_DIR} and {SITE_FIG_DIR}")


if __name__ == "__main__":
    main()
