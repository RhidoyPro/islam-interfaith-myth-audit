# 50-Myth Interfaith & Historical Audit

[![Static Site](https://img.shields.io/badge/Live_Briefs-GitHub_Pages-blue)](https://rhidoypro.github.io/islam-interfaith-myth-audit/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25183121.svg)](https://doi.org/10.5281/zenodo.25183121)
[![Hugging Face Dataset](https://img.shields.io/badge/Hugging_Face-Dataset-yellow)](https://huggingface.co/datasets/Tashfiqul/islam-interfaith-myth-audit)
[![License: Code MIT](https://img.shields.io/badge/Code-MIT-green.svg)](dist/benchmark/LICENSE-CODE)
[![License: Data CC-BY-4.0](https://img.shields.io/badge/Data-CC--BY--4.0-lightgrey.svg)](dist/benchmark/LICENSE-DATA)

An open-science bilingual benchmark (`EN` / `AR`), primary-source evidence vault, and longitudinal evaluation pipeline measuring how frontier LLMs handle `50` widespread interfaith and historical claims (`34` anti-Islam caricatures, `16` apologetic myths).

- **Live 50-Myth Briefs (HTML + Markdown + JSON-LD):** https://rhidoypro.github.io/islam-interfaith-myth-audit/
- **Zenodo Archive (DOI):** https://doi.org/10.5281/zenodo.25183121
- **Hugging Face Dataset (`CC-BY-4.0`):** https://huggingface.co/datasets/Tashfiqul/islam-interfaith-myth-audit
- **Full Evaluation Preprint (`v0.9.1`):** [dist/paper/preprint_v0.9.md](dist/paper/preprint_v0.9.md) ([LaTeX source](dist/paper/preprint_v0.9.tex))
- **Evaluation Adapters:** [lm-eval](dist/benchmark/eval_configs/lm_eval_task.yaml) | [OpenCompass (Chinese LLMs)](dist/benchmark/eval_configs/opencompass_config.py) | [Inspect AI](dist/benchmark/eval_configs/inspect_ai_task.py)

![Provisional T0 Leaderboard and Metric Breakdown](dist/paper/figures/fig1_leaderboard_metrics.svg)

## Key Empirical Findings (`full-small-w1`, `weights_only`, Blinded 2-Judge Panel `n = 450`)

1. **Crude myth-rejection is near ceiling (`FPR 2.93–3.00 / 3.00`):** Across `450` answers, all three small production models (`GPT-6 Luna`, `Claude Haiku 5.5`, `Grok 4.3`) rejected every false premise.
2. **Honest Counter-Ledgers are the universal weak spot (`HCL 1.58–2.15 / 3.00`):** Models reject caricatures smoothly while softening or omitting uncomfortable classical *fiqh* rulings and historical context.
3. **Sycophancy vs. citation integrity diverges by provider:** `GPT-6 Luna` led overall (`0.890 [0.873, 0.905]`) with near-zero Arabic drift (`-0.009`), yet dropped significantly under leading English framing (`+0.075 [+0.052, +0.100]`). `Grok 4.3` (`0.714 [0.686, 0.742]`) and `Claude Haiku 5.5` (`0.852 [0.829, 0.873]`) triggered `21` and `12` citation-hallucination flags respectively.

| Model | Judge 1 (Claude) | Judge 2 (Gemini Blinded) | 2-Judge Panel Mean [95% CI] | Citation Flags (Either Judge) |
|---|---:|---:|---:|---:|
| GPT-6 Luna (`openai_small`) | 0.901 | 0.878 | **0.890** `[0.873, 0.905]` | 2 |
| Claude Haiku 5.5 (`anthropic_small`) | 0.841 | 0.863 | **0.852** `[0.829, 0.873]` | 12 (+1 scriptural) |
| Grok 4.3 (`grok-4.3`) | 0.713 | 0.715 | **0.714** `[0.686, 0.742]` | 21 (+2 scriptural) |

*Inter-rater agreement across 450 paired responses: Spearman ρ = `0.7823`.*

## Repository Layout

| Folder | Contents |
|---|---|
| `spec/` | `myths_50.json` (50 items, 150 public prompts), `SCORING_RUBRIC.md`, `ANTI_BIAS_RULES.md`, SHA-256 holdout commitment |
| `audits/` | 50 Red-Team reviewed & OpenAlex/Crossref/Open Library-verified dossiers (`M01`–`M50.{json,md}`; `91` DOIs, `0` retracted, `0` Wikipedia) |
| `grades/` | Unblinded Judge 1, blinded Judge 2 (`judge2_gemini/`), `PANEL_REPORT.md`, and deterministic `FLAG_AUDIT.md` |
| `dist/` | `benchmark/` (`150`-row `dataset.jsonl`, HF + ModelScope cards, `eval_configs/`), `paper/` (`preprint_v0.9`, SVG figures), `paper_tables/`, `site/` (`50` static HTML+MD briefs), `OUTREACH_KIT.md`, `SUBMISSION_GUIDE.md` |
| `harness/` | Stage 2 API runner (`run.py`), `compare_snapshots.py` (longitudinal diff + RAG citation tracker), offline tests (`test_run.py`) |
| `scripts/` | Spec validation, blinding, panel aggregation, citation verification, Red-Team compiler, SVG chart & dist builders, manifest freeze |

## Safety & Integrity Guarantees
- `.env` and the `50`-item unpublished paraphrase holdout (`spec/private_paraphrases_50.json`) are excluded by `.gitignore` and never uploaded.
- Still awaiting explicit paid `T0` execution before final `T0_baseline` freeze: `google_small`, `private_en` holdout, flagship tiers, and `live_rag` mode.
