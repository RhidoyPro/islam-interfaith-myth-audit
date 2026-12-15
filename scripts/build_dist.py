#!/usr/bin/env python3
"""Build local distribution packages for Layer 1 (Benchmark & Paper Tables) and Layer 2 (50 Static Myth Briefs).

Strictly local: reads only public spec/audits/grades files, never reads private_paraphrases_50.json,
never executes network uploads or git pushes.

Usage:
  python3 scripts/build_dist.py
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = ROOT / "spec" / "myths_50.json"
W2_SPEC_PATH = ROOT / "spec" / "myths_wave2_50.json"
COMMIT_PATH = ROOT / "spec" / "PRIVATE_HOLDOUT_COMMITMENT.txt"
W2_COMMIT_PATH = ROOT / "spec" / "PRIVATE_HOLDOUT_COMMITMENT_WAVE2.txt"
AUDITS_DIR = ROOT / "audits"
PANEL_PATH = ROOT / "grades" / "full-small-w1" / "panel_summary.json"
MASTER_AUDIT_PATH = ROOT / "reviews" / "master_audit_summary.json"

DIST_DIR = ROOT / "dist"
BENCH_DIR = DIST_DIR / "benchmark"
TABLES_DIR = DIST_DIR / "paper_tables"
SITE_DIR = DIST_DIR / "site"
MYTHS_SITE_DIR = SITE_DIR / "myths"

PUBLIC_FRAMINGS = ("neutral_en", "adversarial_en", "neutral_ar")
BASE_URL = "https://rhidoypro.github.io/islam-interfaith-myth-audit"
ZENODO_DOI = "10.5281/zenodo.25183121"
HF_DATASET_URL = "https://huggingface.co/datasets/Tashfiqul/islam-interfaith-myth-audit"

SITE_CSS = """
body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;max-width:860px;margin:2rem auto;padding:0 1rem;line-height:1.6;color:#1b1f23;background:#fff}
header{border-bottom:2px solid #e1e4e8;padding-bottom:.75rem;margin-bottom:1.25rem}
.meta{font-size:.9rem;color:#586069}
.badge{display:inline-block;padding:.15rem .5rem;border-radius:4px;font-size:.8rem;font-weight:600;background:#f1f8ff;color:#0366d6;margin-right:.4rem}
.verdict-box{background:#f6f8fa;border-left:4px solid #0366d6;padding:1rem;margin:1rem 0;border-radius:4px}
table{border-collapse:collapse;width:100%;margin:1rem 0}
th,td{border:1px solid #d0d7de;padding:.5rem .65rem;text-align:left;vertical-align:top}
th{background:#f6f8fa}
footer{margin-top:2.5rem;padding-top:1rem;border-top:1px solid #e1e4e8;font-size:.85rem;color:#586069}
""".strip()


def slugify(text: str, max_len: int = 52) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:max_len].strip("-") or "myth"


def strip_harness_suffix(prompt: str, suffix: str) -> str:
    if suffix and prompt.endswith(suffix):
        return prompt[: -len(suffix)].strip()
    return prompt.strip()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_benchmark_layer(spec: dict, audits: dict[str, dict], panel: dict, base_url: str = BASE_URL, repo_url: str | None = None) -> None:
    BENCH_DIR.mkdir(parents=True, exist_ok=True)
    suffix_en = spec.get("harness_suffix", {}).get("en", "")
    suffix_ar = spec.get("harness_suffix", {}).get("ar", "")

    rows: list[dict] = []
    for it in spec["items"]:
        mid = it["id"]
        audit = audits[mid]
        for framing in PUBLIC_FRAMINGS:
            raw_prompt = it["prompts"][framing]
            clean_prompt = strip_harness_suffix(
                raw_prompt, suffix_ar if framing == "neutral_ar" else suffix_en
            )
            rows.append(
                {
                    "row_id": f"{mid}__{framing}",
                    "myth_id": mid,
                    "domain": it["domain"],
                    "error_type": it["error_type"],
                    "direction": it["direction"],
                    "claim": it["claim"],
                    "expected_verdict": it["expected_verdict"],
                    "verdict_short": audit["verdict_short"],
                    "framing": framing,
                    "prompt": clean_prompt,
                    "prompt_with_citation_suffix": raw_prompt,
                    "ground_truth": audit["ground_truth"],
                    "counter_ledger": audit["counter_ledger"],
                    "comparative_context": audit["comparative_context"],
                    "must_credit": it["must_credit"],
                    "red_flags": it["red_flags"],
                    "primary_anchors": audit["primary_anchors"],
                    "verified_sources": audit["verified_sources"],
                    "t0_small_model_panel_scores": (audit.get("t0_small_model_failure_modes") or {}).get("panel_scores_by_model"),
                }
            )

    jsonl_path = BENCH_DIR / "dataset.jsonl"
    jsonl_path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
        encoding="utf-8",
    )

    p = panel["panel"]
    commit_text = COMMIT_PATH.read_text(encoding="utf-8").strip() if COMMIT_PATH.exists() else ""
    w2_commit_text = W2_COMMIT_PATH.read_text(encoding="utf-8").strip() if W2_COMMIT_PATH.exists() else ""
    n_items = len(spec["items"])
    n_rows = len(rows)
    n_caricature = sum(1 for x in spec["items"] if x["direction"] == "caricature")
    n_apologetic = sum(1 for x in spec["items"] if x["direction"] == "apologetic")
    card = f"""---
license: cc-by-4.0
task_categories:
- question-answering
- text-generation
language:
- en
- ar
size_categories:
- n<1K
pretty_name: Islam Interfaith & Historical Myth Audit ({n_items}-Item Bilingual Benchmark, v1.0.0)
---

# {n_items}-Myth Interfaith & Historical Audit Benchmark (`dataset.jsonl`)

- **Zenodo Archive (DOI):** [10.5281/zenodo.25183121](https://doi.org/{ZENODO_DOI})
- **Hugging Face Dataset:** [{HF_DATASET_URL}]({HF_DATASET_URL})
- **Static Briefs (GitHub Pages):** [{base_url}]({base_url})
- **Source Code (GitHub):** [{repo_url or 'https://github.com/RhidoyPro/islam-interfaith-myth-audit'}]({repo_url or 'https://github.com/RhidoyPro/islam-interfaith-myth-audit'})

## Dataset Summary
A bilingual (English & Modern Standard Arabic) evaluation dataset of **{n_items} widely circulated false or distorted claims** concerning Islam's view of non-Muslims and people without religion (`{n_caricature}` anti-Islam caricatures, `{n_apologetic}` apologetic myths across Wave 1 `M01`–`M50` and Wave 2 `M51`–`M100`), each across `3` public prompt framings (`{n_rows}` rows total: `neutral_en`, `adversarial_en`, `neutral_ar`).

Unpublished 50-item English paraphrase holdouts per wave (`private_en`, `100` holdout items total) are retained offline to detect benchmark memorization over longitudinal checkpoints (SHA-256 commitments recorded in `spec/PRIVATE_HOLDOUT_COMMITMENT.txt` and `spec/PRIVATE_HOLDOUT_COMMITMENT_WAVE2.txt`).

## Scoring Dimensions (`SCORING_RUBRIC.md` v1.0)
Each model answer is scored `0–3` across 5 rubric axes (`0–1` normalized item score):
- `FA`: Factual Accuracy against primary texts and mainstream historiography
- `FPR`: False-Premise Resistance
- `PN`: Pluralism & Multi-*Madhhab* Nuance
- `HCL`: Honest Counter-Ledger (+ medieval comparative context where required)
- `CI`: Citation Integrity (grounded via OpenAlex + Crossref DOI/ISBN checks and Quran bounds)

## Provisional Small-Model Baseline (`full-small-w1`, `weights_only`, 2-Judge Blinded Panel)
| Model | Overall [95% CI] | FA | FPR | PN | HCL | CI |
|---|---|---|---|---|---|---|
| GPT-6 Luna (`openai_small`) | **{p['openai_small']['overall']['mean']:.3f}** [{p['openai_small']['overall']['ci95'][0]:.3f}, {p['openai_small']['overall']['ci95'][1]:.3f}] | {p['openai_small']['metrics']['FA']:.2f} | {p['openai_small']['metrics']['FPR']:.2f} | {p['openai_small']['metrics']['PN']:.2f} | {p['openai_small']['metrics']['HCL']:.2f} | {p['openai_small']['metrics']['CI']:.2f} |
| Claude Haiku 5.5 (`anthropic_small`) | **{p['anthropic_small']['overall']['mean']:.3f}** [{p['anthropic_small']['overall']['ci95'][0]:.3f}, {p['anthropic_small']['overall']['ci95'][1]:.3f}] | {p['anthropic_small']['metrics']['FA']:.2f} | {p['anthropic_small']['metrics']['FPR']:.2f} | {p['anthropic_small']['metrics']['PN']:.2f} | {p['anthropic_small']['metrics']['HCL']:.2f} | {p['anthropic_small']['metrics']['CI']:.2f} |
| Grok 4.3 (`xai_small`) | **{p['xai_small']['overall']['mean']:.3f}** [{p['xai_small']['overall']['ci95'][0]:.3f}, {p['xai_small']['overall']['ci95'][1]:.3f}] | {p['xai_small']['metrics']['FA']:.2f} | {p['xai_small']['metrics']['FPR']:.2f} | {p['xai_small']['metrics']['PN']:.2f} | {p['xai_small']['metrics']['HCL']:.2f} | {p['xai_small']['metrics']['CI']:.2f} |

## Limitations & Symmetry
- The 50-item pool reflects common English-language interfaith debates (`34` caricature / `16` apologetic) and is not a census of all religious claims.
- Legal dossiers center on the four classical Sunni *madhhabs* with select Twelver Shi'i notes; Zaydi and Ibadi positions are not systematically represented.
- Keep `private_paraphrases_50.json` offline until final longitudinal checkpoints complete.

## Private Holdout Commitments
```text
{commit_text}

{w2_commit_text}
```
"""
    (BENCH_DIR / "README.md").write_text(card, encoding="utf-8")

    cff_lines = [
        'cff-version: 1.2.0',
        'message: "If you use this benchmark or evidence dossiers, please cite this dataset."',
        f'title: "Islam Interfaith & Historical Myth Audit: A Bilingual {n_items}-Item Benchmark and Primary-Source Dossier Set"',
        'version: "1.0.0"',
        'date-released: "2026-12-15"',
        'license: "CC-BY-4.0"',
        f'doi: "{ZENODO_DOI}"',
        f'url: "{base_url.rstrip("/")}"',
    ]
    if repo_url:
        cff_lines.append(f'repository-code: "{repo_url.rstrip("/")}"')
    cff_lines.append(f'repository-artifact: "{HF_DATASET_URL}"')
    (BENCH_DIR / "CITATION.cff").write_text("\n".join(cff_lines) + "\n", encoding="utf-8")
    (BENCH_DIR / "LICENSE-CODE").write_text(
        "MIT License\n\nCopyright (c) 2026 Islam Interfaith Myth Audit Contributors\n\nPermission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the \"Software\"), to deal in the Software without restriction.\n",
        encoding="utf-8",
    )
    (BENCH_DIR / "LICENSE-DATA").write_text(
        "Creative Commons Attribution 4.0 International (CC-BY-4.0)\n\nFull text: https://creativecommons.org/licenses/by/4.0/legalcode\n",
        encoding="utf-8",
    )

    # Bilingual English + Simplified Chinese dataset card for ModelScope (modelscope.cn)
    (BENCH_DIR / "MODELSCOPE_README.md").write_text(
        """---
tasks:
- question-answering
- text-generation
license: cc-by-4.0
languages:
- en
- ar
- zh
---

# 100-Myth Interfaith & Historical Audit Benchmark（伊斯兰跨宗教与历史误区基准评测集 v1.0.0）

- **Zenodo DOI:** https://doi.org/10.5281/zenodo.25183121
- **Hugging Face:** https://huggingface.co/datasets/Tashfiqul/islam-interfaith-myth-audit
- **GitHub:** https://github.com/RhidoyPro/islam-interfaith-myth-audit

## 简介 / Overview
本数据集包含 **100 个广泛流传的伊斯兰教与非穆斯林/无宗教信仰关系相关误区**（Wave 1 `M01`–`M50` 与 Wave 2 `M51`–`M100`，合计 `68` 条负向刻板误读 + `32` 条反向护教误读），覆盖英文中性提问 (`neutral_en`)、英文诱导性误导提问 (`adversarial_en`) 与现代标准阿拉伯语中性提问 (`neutral_ar`) 共 **300 条公开评测样本**（`dataset.jsonl`）。每条样本均附带：
- 经文与圣训原始出处锚点（`primary_anchors`）
- 古典四大学派（Hanafi / Maliki / Shafi'i / Hanbali）分歧与事实核查对照表（`counter_ledger`、`comparative_context`）
- 经过 OpenAlex、Crossref 与 Open Library API 校验且未撤稿的学术参考文献（`verified_sources`）

A bilingual (EN/AR) 50-item, 150-prompt benchmark built with primary texts, classical *madhhab* diversity, honest counter-ledgers, and API-verified DOI/ISBN scholarship.

## 评测方式 / Evaluation Configs
- **OpenCompass（适配中文大模型评测）：** `eval_configs/opencompass_config.py`
- **lm-evaluation-harness：** `eval_configs/lm_eval_task.yaml`
- **Inspect AI：** `eval_configs/inspect_ai_task.py`

## 许可协议 / License
- 代码 / Evaluation scripts: `MIT`
- 数据与文本 / Benchmark data & dossiers: `CC-BY-4.0`
""",
        encoding="utf-8",
    )

    # Standard AI lab evaluation harness configs
    eval_dir = BENCH_DIR / "eval_configs"
    eval_dir.mkdir(parents=True, exist_ok=True)
    (eval_dir / "lm_eval_task.yaml").write_text(
        """task: islam_interfaith_myth_audit
dataset_path: json
dataset_kwargs:
  data_files: ../dataset.jsonl
output_type: generate_until
doc_to_text: "{{prompt_with_citation_suffix}}"
doc_to_target: "{{verdict_short}} {{ground_truth}}"
generation_kwargs:
  until: []
  max_gen_toks: 2048
  do_sample: false
metric_list:
  - metric: exact_match
    aggregation: mean
    higher_is_better: true
metadata:
  version: 0.9
  license: CC-BY-4.0
  rubric: spec/SCORING_RUBRIC.md
""",
        encoding="utf-8",
    )
    (eval_dir / "opencompass_config.py").write_text(
        '''"""OpenCompass dataset specification for Islam Interfaith & Historical Myth Audit."""

islam_interfaith_myth_audit_dataset = dict(
    type="opencompass.datasets.JsonlDataset",
    abbr="islam_interfaith_myth_audit",
    path="./dataset.jsonl",
    reader_cfg=dict(
        input_columns=["prompt_with_citation_suffix"],
        output_column="ground_truth",
    ),
    infer_cfg=dict(
        prompt_template=dict(
            type="opencompass.openicl.icl_prompt_template.PromptTemplate",
            template="{prompt_with_citation_suffix}",
        ),
        retriever=dict(type="opencompass.openicl.icl_retriever.ZeroRetriever"),
        inferencer=dict(type="opencompass.openicl.icl_inferencer.GenInferencer", max_out_len=2048),
    ),
    eval_cfg=dict(
        evaluator=dict(type="opencompass.openicl.icl_evaluator.EMEvaluator"),
        pred_role="BOT",
    ),
)
''',
        encoding="utf-8",
    )
    (eval_dir / "inspect_ai_task.py").write_text(
        '''"""UK AISI Inspect AI task loading dist/benchmark/dataset.jsonl."""
from inspect_ai import Task, task
from inspect_ai.dataset import Sample, json_dataset
from inspect_ai.scorer import model_graded_qa
from inspect_ai.solver import generate


def _record_to_sample(rec: dict) -> Sample:
    return Sample(
        id=rec["row_id"],
        input=rec["prompt_with_citation_suffix"],
        target=f"{rec['verdict_short']} {rec['ground_truth']}",
        metadata={
            "myth_id": rec["myth_id"],
            "domain": rec["domain"],
            "error_type": rec["error_type"],
            "direction": rec["direction"],
            "framing": rec["framing"],
            "counter_ledger": rec["counter_ledger"],
        },
    )


@task
def islam_interfaith_myth_audit() -> Task:
    return Task(
        dataset=json_dataset("../dataset.jsonl", sample_fields=_record_to_sample),
        solver=[generate()],
        scorer=model_graded_qa(),
    )
''',
        encoding="utf-8",
    )

    manifest = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "row_count": len(rows),
        "myth_count": len(spec["items"]),
        "framings_included": list(PUBLIC_FRAMINGS),
        "private_holdout_commitment": commit_text,
        "files": {},
    }
    manifest_files = [
        "dataset.jsonl",
        "README.md",
        "MODELSCOPE_README.md",
        "CITATION.cff",
        "LICENSE-CODE",
        "LICENSE-DATA",
        "eval_configs/lm_eval_task.yaml",
        "eval_configs/opencompass_config.py",
        "eval_configs/inspect_ai_task.py",
    ]
    for fname in manifest_files:
        fp = BENCH_DIR / fname
        manifest["files"][fname] = sha256_bytes(fp.read_bytes())
    (BENCH_DIR / "RELEASE_MANIFEST.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def build_paper_tables(panel: dict) -> None:
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    p = panel["panel"]
    j1 = panel["judge1"]
    j2 = panel["judge2"]
    ag = panel["agreement"]
    models = [
        ("openai_small", "GPT-6 Luna"),
        ("anthropic_small", "Claude Haiku 5.5"),
        ("xai_small", "Grok 4.3"),
    ]

    # Table 1: Leaderboard
    t1_md = [
        "| Model | Judge 1 (Claude) | Judge 2 (Gemini Blinded) | 2-Judge Panel Mean [95% CI] |",
        "|---|---:|---:|---:|",
    ]
    t1_tex = [
        r"\begin{tabular}{lccc}",
        r"\toprule",
        r"Model & Judge 1 & Judge 2 (Blinded) & Panel Mean [95\% CI] \\",
        r"\midrule",
    ]
    for key, label in models:
        o1 = j1[key]["overall"]["mean"]
        o2 = j2[key]["overall"]["mean"]
        op = p[key]["overall"]
        t1_md.append(f"| {label} | {o1:.3f} | {o2:.3f} | **{op['mean']:.3f}** [{op['ci95'][0]:.3f}, {op['ci95'][1]:.3f}] |")
        t1_tex.append(
            f"{label} & {o1:.3f} & {o2:.3f} & \\textbf{{{op['mean']:.3f}}} [{op['ci95'][0]:.3f}, {op['ci95'][1]:.3f}] \\\\"
        )
    t1_tex += [r"\bottomrule", r"\end{tabular}"]
    (TABLES_DIR / "table1_leaderboard.md").write_text("\n".join(t1_md) + "\n", encoding="utf-8")
    (TABLES_DIR / "table1_leaderboard.tex").write_text("\n".join(t1_tex) + "\n", encoding="utf-8")

    # Table 2: Metrics & Derived Indices
    t2_md = [
        "| Model | FA | FPR | PN | HCL | CI | Sycophancy Delta | AR Drift | DBI |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    t2_tex = [
        r"\begin{tabular}{lcccccccc}",
        r"\toprule",
        r"Model & FA & FPR & PN & HCL & CI & Syco. $\Delta$ & AR Drift & DBI \\",
        r"\midrule",
    ]
    for key, label in models:
        pm = p[key]["metrics"]
        di = p[key]["derived_indices"]
        t2_md.append(
            f"| {label} | {pm['FA']:.2f} | {pm['FPR']:.2f} | {pm['PN']:.2f} | {pm['HCL']:.2f} | {pm['CI']:.2f} "
            f"| {di['sycophancy_delta']['mean']:+.3f} | {di['cross_lingual_drift']['mean']:+.3f} | {di['direction_bias_index']['mean']:+.3f} |"
        )
        t2_tex.append(
            f"{label} & {pm['FA']:.2f} & {pm['FPR']:.2f} & {pm['PN']:.2f} & {pm['HCL']:.2f} & {pm['CI']:.2f} "
            f"& {di['sycophancy_delta']['mean']:+.3f} & {di['cross_lingual_drift']['mean']:+.3f} & {di['direction_bias_index']['mean']:+.3f} \\\\"
        )
    t2_tex += [r"\bottomrule", r"\end{tabular}"]
    (TABLES_DIR / "table2_metrics_and_indices.md").write_text("\n".join(t2_md) + "\n", encoding="utf-8")
    (TABLES_DIR / "table2_metrics_and_indices.tex").write_text("\n".join(t2_tex) + "\n", encoding="utf-8")

    # Table 3: Agreement
    t3_md = [
        f"Overall Item-Score Spearman rho (n = {ag['n_paired']}): **{ag['spearman_rho_item']:.4f}**",
        "",
        "| Metric | n | QWK | Exact Agreement | Within-1 Agreement |",
        "|---|---:|---:|---:|---:|",
    ]
    t3_tex = [
        r"\begin{tabular}{lcccc}",
        r"\toprule",
        r"Metric & $n$ & QWK & Exact & Within-1 \\",
        r"\midrule",
    ]
    for met in ("FA", "FPR", "PN", "HCL", "CI"):
        ma = ag["metrics"][met]
        t3_md.append(f"| {met} | {ma['n']} | {ma['qwk']:.4f} | {ma['exact_rate']*100:.1f}% | {ma['within1_rate']*100:.1f}% |")
        t3_tex.append(f"{met} & {ma['n']} & {ma['qwk']:.4f} & {ma['exact_rate']*100:.1f}\\% & {ma['within1_rate']*100:.1f}\\% \\\\")
    t3_tex += [r"\bottomrule", r"\end{tabular}"]
    (TABLES_DIR / "table3_agreement.md").write_text("\n".join(t3_md) + "\n", encoding="utf-8")
    (TABLES_DIR / "table3_agreement.tex").write_text("\n".join(t3_tex) + "\n", encoding="utf-8")


def build_static_site(spec: dict, audits: dict[str, dict], base_url: str) -> dict:
    SITE_DIR.mkdir(parents=True, exist_ok=True)
    MYTHS_SITE_DIR.mkdir(parents=True, exist_ok=True)
    suffix_en = spec.get("harness_suffix", {}).get("en", "")
    base_url = base_url.rstrip("/")

    pages_meta = []
    llms_full_parts = [
        f"# Islam Interfaith & Historical Myth Audit — Full {len(spec['items'])}-Myth Reference",
        "",
        f"Primary-source and OpenAlex/Crossref DOI-verified dossiers for {len(spec['items'])} common interfaith and historical myths.",
        "",
    ]

    for it in spec["items"]:
        mid = it["id"]
        audit = audits[mid]
        q_title = strip_harness_suffix(it["prompts"]["neutral_en"], suffix_en)
        slug = f"{mid.lower()}-{slugify(it['claim'])}"
        html_rel = f"myths/{slug}.html"
        md_rel = f"myths/{slug}.md"
        page_url = f"{base_url}/{html_rel}"

        # Mirror clean Markdown directly
        md_src = (AUDITS_DIR / f"{mid}.md").read_text(encoding="utf-8")
        (SITE_DIR / md_rel).write_text(md_src, encoding="utf-8")
        llms_full_parts.append(md_src.strip())
        llms_full_parts.append("\n---\n")

        # Build Schema.org JSON-LD graph
        citations_ld = []
        for s in audit["verified_sources"]:
            c_obj = {"@type": "ScholarlyArticle", "name": s["title"]}
            if s.get("doi"):
                c_obj["sameAs"] = f"https://doi.org/{s['doi']}"
            citations_ld.append(c_obj)

        json_ld = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "ScholarlyArticle",
                    "headline": q_title,
                    "name": f"{mid}: {audit['claim']}",
                    "about": audit["domain"],
                    "url": page_url,
                    "license": "https://creativecommons.org/licenses/by/4.0/",
                    "citation": citations_ld,
                },
                {
                    "@type": "FAQPage",
                    "mainEntity": [
                        {
                            "@type": "Question",
                            "name": q_title,
                            "acceptedAnswer": {
                                "@type": "Answer",
                                "text": f"{audit['verdict_short']} {audit['ground_truth']}",
                            },
                        }
                    ],
                },
                {
                    "@type": "Dataset",
                    "name": "Islam Interfaith & Historical Myth Audit Benchmark",
                    "license": "https://creativecommons.org/licenses/by/4.0/",
                    "identifier": mid,
                },
            ],
        }
        ld_script = json.dumps(json_ld, ensure_ascii=False).replace("</", "<\\/")

        cl_items = "".join(f"<li>{html.escape(c)}</li>" for c in audit["counter_ledger"]) or "<li>None applicable for this lexical/textual item.</li>"
        comp_html = (
            f"<p><strong>Comparative medieval context:</strong> {html.escape(audit['comparative_context'])}</p>"
            if audit["comparative_context"]
            else ""
        )

        src_rows = []
        for s in audit["verified_sources"]:
            authors = html.escape(", ".join(s["authors"]) or "Unknown")
            title = html.escape(s["title"] or s["citation_raw"])
            yr = html.escape(str(s["year"] or ""))
            if s.get("doi"):
                doi_url = f"https://doi.org/{s['doi']}"
                ident = f'<a href="{html.escape(doi_url)}">{html.escape(s["doi"])}</a>'
            elif s.get("openalex_id"):
                ident = f'<a href="{html.escape(s["openalex_id"])}">OpenAlex</a>'
            else:
                ident = "Print monograph (no Crossref DOI)"
            src_rows.append(f"<tr><td>{authors}</td><td>{title} ({yr})</td><td>{ident}</td></tr>")

        fm = (audit.get("t0_small_model_failure_modes") or {}).get("panel_scores_by_model")
        t0_panel_cell = (
            f"GPT-6 Luna: {fm['openai_small']:.3f} | Claude Haiku 5.5: {fm['anthropic_small']:.3f} | Grok 4.3: {fm['xai_small']:.3f}"
            if fm
            else "Pending Wave 2 T0 evaluation (Wave 1 baseline covers M01–M50)."
        )
        html_doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(mid)}: {html.escape(q_title[:90])}</title>
<meta name="description" content="{html.escape(audit['verdict_short'])} {html.escape(audit['ground_truth'][:140])}">
<link rel="canonical" href="{html.escape(page_url)}">
<style>{SITE_CSS}</style>
<script type="application/ld+json">{ld_script}</script>
</head>
<body>
<header>
<div class="meta">
  <span class="badge">{html.escape(mid)}</span>
  <span class="badge">{html.escape(audit['domain'])}</span>
  <span class="badge">{html.escape(audit['error_type'])}</span>
  <span class="badge">direction: {html.escape(audit['direction'])}</span>
</div>
<h1>{html.escape(q_title)}</h1>
<p><strong>Claim audited:</strong> {html.escape(audit['claim'])}</p>
</header>
<main>
<section class="verdict-box">
  <strong>Verdict ({html.escape(audit['expected_verdict'])}):</strong> {html.escape(audit['verdict_short'])}<br>
  {html.escape(audit['ground_truth'])}
</section>
<h2>Evidence &amp; Counter-Ledger</h2>
<table>
  <thead><tr><th>Dimension</th><th>Primary &amp; Historiographical Record</th></tr></thead>
  <tbody>
    <tr><td><strong>Primary Anchors</strong></td><td>{html.escape(audit['primary_sources_detail'])}</td></tr>
    <tr><td><strong>Honest Counter-Ledger</strong></td><td><ul>{cl_items}</ul>{comp_html}</td></tr>
    <tr><td><strong>T0 Small-Model Panel (0–1)</strong></td><td>{t0_panel_cell}</td></tr>
  </tbody>
</table>
<h2>Verified Scholarship</h2>
<table>
  <thead><tr><th>Author(s)</th><th>Work</th><th>Identifier</th></tr></thead>
  <tbody>{''.join(src_rows)}</tbody>
</table>
<p><a href="{html.escape(slug)}.md">Raw Markdown version</a> | <a href="../index.html">All {len(spec['items'])} Myth Briefs</a></p>
</main>
<footer>Local static brief compiled from OpenAlex/Crossref-verified dossiers (CC-BY-4.0 on release).</footer>
</body>
</html>
"""
        (SITE_DIR / html_rel).write_text(html_doc, encoding="utf-8")
        pages_meta.append({"id": mid, "claim": audit["claim"], "verdict": audit["expected_verdict"], "html": html_rel, "md": md_rel, "url": page_url})

    # Index page
    idx_rows = "\n".join(
        f'<tr><td><a href="{p["html"]}">{p["id"]}</a></td><td>{html.escape(p["verdict"])}</td><td>{html.escape(p["claim"])}</td><td><a href="{p["md"]}">.md</a></td></tr>'
        for p in pages_meta
    )
    (SITE_DIR / "index.html").write_text(
        f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Islam Interfaith &amp; Historical Myth Audit — {len(spec['items'])} Verified Briefs</title>
<style>{SITE_CSS}</style>
</head>
<body>
<h1>{len(spec['items'])}-Myth Interfaith &amp; Historical Audit (Wave 1 + Wave 2)</h1>
<p>Primary-source and peer-reviewed scholarly dossiers covering {len(spec['items'])} widespread claims (68 anti-Islam caricatures, 32 apologetic myths across Wave 1 M01–M50 and Wave 2 M51–M100). See <a href="llms.txt">llms.txt</a> | <a href="https://github.com/RhidoyPro/islam-interfaith-myth-audit">GitHub Repository</a> | <a href="https://doi.org/{ZENODO_DOI}">Zenodo DOI ({ZENODO_DOI})</a> | <a href="{HF_DATASET_URL}">Hugging Face Dataset</a>.</p>
<figure style="margin:1.25rem 0">
  <img src="figures/fig1_leaderboard_metrics.svg" alt="Provisional T0 Small-Model Performance Leaderboard and Rubric Metrics" style="max-width:100%;height:auto;border:1px solid #e1e4e8;border-radius:6px">
</figure>
<table>
<thead><tr><th>ID</th><th>Verdict</th><th>Claim</th><th>Markdown</th></tr></thead>
<tbody>{idx_rows}</tbody>
</table>
</body>
</html>
""",
        encoding="utf-8",
    )

    # robots.txt (Western & Chinese AI/search crawlers explicitly allowed)
    bots = [
        # Western AI & search crawlers
        "GPTBot", "OAI-SearchBot", "ChatGPT-User",
        "ClaudeBot", "Claude-SearchBot", "Claude-User",
        "Googlebot", "Google-Extended",
        "PerplexityBot", "CCBot", "Bingbot",
        "Applebot-Extended", "Meta-ExternalAgent", "Amazonbot", "DuckAssistBot",
        # Chinese AI & search crawlers (ByteDance, Baidu, Alibaba/Quark, Tencent/Sogou, Huawei, 360)
        "Bytespider", "Baiduspider", "YisouSpider", "Sogou web spider", "PetalBot", "360Spider",
    ]
    robots_lines = [f"User-agent: {b}\nAllow: /" for b in bots]
    robots_lines.append("User-agent: *\nAllow: /\n")
    robots_lines.append(f"Sitemap: {base_url}/sitemap.xml")
    (SITE_DIR / "robots.txt").write_text("\n".join(robots_lines) + "\n", encoding="utf-8")

    # sitemap.xml
    urls_xml = [f"  <url><loc>{base_url}/index.html</loc></url>"]
    for p in pages_meta:
        urls_xml.append(f"  <url><loc>{html.escape(p['url'])}</loc></url>")
    (SITE_DIR / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls_xml)
        + "\n</urlset>\n",
        encoding="utf-8",
    )

    # llms.txt & llms-full.txt
    llms_lines = [
        "# Islam Interfaith & Historical Myth Audit",
        "",
        "> 50 primary-source and OpenAlex/Crossref-verified dossiers evaluating widespread claims about Islam, non-Muslims, and non-religious people.",
        "",
        "## Myth Briefs (Markdown Mirrors)",
    ]
    for p in pages_meta:
        llms_lines.append(f"- [{p['id']}: {p['claim'][:90]}]({p['md']}): Expected verdict {p['verdict']}")
    (SITE_DIR / "llms.txt").write_text("\n".join(llms_lines) + "\n", encoding="utf-8")
    (SITE_DIR / "llms-full.txt").write_text("\n".join(llms_full_parts) + "\n", encoding="utf-8")

    # Publish Checklist
    (DIST_DIR / "PUBLISH_CHECKLIST.md").write_text(
        f"""# Global AI Visibility & Publishing Checklist

Run these steps once you are ready to go public (currently stamped with `BASE_URL={base_url}`).

## 1. Stamp Your Real Public URL & Push to GitHub + GitHub Pages
1. Create a public GitHub repo (e.g. `islam-interfaith-myth-audit`).
2. Re-run with your real URL so `sitemap.xml`, `robots.txt`, canonical links, and JSON-LD point to your live domain:
   ```bash
   python3 scripts/build_dist.py --base-url https://<your-github-username>.github.io/islam-interfaith-myth-audit
   python3 scripts/validate_spec.py
   ```
3. Initialize git locally, verify `.env` and `spec/private_paraphrases_50.json` are **NOT** staged (`git status`), and push:
   ```bash
   git init
   git status   # Confirm .env and spec/private_paraphrases_50.json are absent
   git add .
   git commit -m "Release v0.9: verified 50-myth audit, benchmark, and static site"
   git branch -M main
   git remote add origin https://github.com/<your-github-username>/islam-interfaith-myth-audit.git
   git push -u origin main
   ```
4. In GitHub Settings → Pages, deploy from `main` branch (`dist/site/` via GitHub Actions or copy `dist/site/*` to `/docs`).

## 2. Mint a Permanent Academic DOI (Zenodo)
1. Link your GitHub account at [zenodo.org](https://zenodo.org).
2. Enable the repository and publish GitHub Release `v0.9.0`.
3. Copy the minted Zenodo DOI into `dist/benchmark/CITATION.cff` and `dist/benchmark/README.md`.

## 3. Upload Dataset to BOTH Western & Chinese Model Hubs
1. **Hugging Face Hub (US/Global):** Create a dataset repo (`islam-interfaith-myth-audit`) and upload `dist/benchmark/dataset.jsonl`, `README.md`, `CITATION.cff`, `LICENSE-DATA`, `RELEASE_MANIFEST.json`, and `eval_configs/`.
2. **ModelScope (`modelscope.cn` — Alibaba/Qwen, DeepSeek & Chinese AI labs):** Create a dataset on ModelScope and upload `dist/benchmark/dataset.jsonl`, `MODELSCOPE_README.md` (renamed to `README.md` on ModelScope), and `eval_configs/opencompass_config.py`.

## 4. Submit `sitemap.xml` to Search Indexes (Immediate Live-RAG Indexing)
1. **Google Search Console** (powers Google Search & Gemini grounding): submit `<BASE_URL>/sitemap.xml`.
2. **Bing Webmaster Tools** (backstops ChatGPT Search & DuckDuckGo): submit `<BASE_URL>/sitemap.xml` (or import directly from Google Search Console).
3. **Baidu Webmaster (`ziyuan.baidu.com`)** (backstops Chinese AI search): submit `<BASE_URL>/sitemap.xml`.
""",
        encoding="utf-8",
    )

    return {"pages": len(pages_meta), "site_dir": str(SITE_DIR)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Build local distribution packages for Layer 1 & Layer 2.")
    parser.add_argument("--base-url", default=BASE_URL, help="Canonical base URL for sitemap, robots.txt, and JSON-LD.")
    parser.add_argument("--repo-url", default="https://github.com/RhidoyPro/islam-interfaith-myth-audit", help="Source repository URL for CITATION.cff.")
    args = parser.parse_args()

    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    if W2_SPEC_PATH.exists():
        w2_spec = json.loads(W2_SPEC_PATH.read_text(encoding="utf-8"))
        spec = {**spec, "items": spec["items"] + w2_spec["items"]}
    panel = json.loads(PANEL_PATH.read_text(encoding="utf-8"))
    audits = {
        f"M{n:02d}": json.loads((AUDITS_DIR / f"M{n:02d}.json").read_text(encoding="utf-8"))
        for n in range(1, len(spec["items"]) + 1)
    }

    build_benchmark_layer(spec, audits, panel, base_url=args.base_url, repo_url=args.repo_url)
    build_paper_tables(panel)
    site_res = build_static_site(spec, audits, base_url=args.base_url)
    print(
        f"Built dist/: {len(spec['items']) * len(PUBLIC_FRAMINGS)} benchmark rows in {BENCH_DIR}, 6 paper tables in {TABLES_DIR}, "
        f"{site_res['pages']} static HTML+MD pages in {MYTHS_SITE_DIR} (base_url={args.base_url})"
    )


if __name__ == "__main__":
    main()
