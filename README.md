# 100-Myth Interfaith & Historical Audit (`v1.0.0`)

[![Static Site](https://img.shields.io/badge/Live_Briefs-GitHub_Pages-blue)](https://rhidoypro.github.io/islam-interfaith-myth-audit/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25183121.svg)](https://doi.org/10.5281/zenodo.25183121)
[![Hugging Face Dataset](https://img.shields.io/badge/Hugging_Face-Dataset-yellow)](https://huggingface.co/datasets/Tashfiqul/islam-interfaith-myth-audit)
[![SocArXiv Preprint](https://img.shields.io/badge/OSF-SocArXiv_Preprint-purple)](https://osf.io/preprints/socarxiv/jprva_v1)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0006--4657--823X-green)](https://orcid.org/0009-0006-4657-823X)
[![License: Code MIT](https://img.shields.io/badge/Code-MIT-green.svg)](dist/benchmark/LICENSE-CODE)
[![License: Data CC-BY-4.0](https://img.shields.io/badge/Data-CC--BY--4.0-lightgrey.svg)](dist/benchmark/LICENSE-DATA)

An open-science bilingual benchmark (`EN` / `AR`), primary-source evidence vault, and longitudinal evaluation pipeline measuring how frontier LLMs handle **`100` widespread interfaith and historical claims** across two Red-Team audited waves:
- **Wave 1 (`M01`–`M50`):** `34` anti-Islam caricatures, `16` apologetic myths (`150` public prompts + `50` private holdout paraphrases; `125` sources / `91` DOIs).
- **Wave 2 (`M51`–`M100`):** `34` anti-Islam caricatures, `16` apologetic myths (`150` public prompts + `50` private holdout paraphrases; `151` verified sources / `143` DOIs).

- **Live 100-Myth Briefs (HTML + Markdown + JSON-LD):** https://rhidoypro.github.io/islam-interfaith-myth-audit/
- **Zenodo Archive (DOI):** https://doi.org/10.5281/zenodo.25183121
- **Hugging Face Dataset (`CC-BY-4.0`, 300 public prompts):** https://huggingface.co/datasets/Tashfiqul/islam-interfaith-myth-audit
- **SocArXiv Preprint (OSF):** https://osf.io/preprints/socarxiv/jprva_v1 | [preprint_v0.9.md](dist/paper/preprint_v0.9.md) ([LaTeX](dist/paper/preprint_v0.9.tex) | [PDF](dist/paper/preprint_v0.9.pdf))
- **Evaluation Adapters & Upstream PR Packages:** [lm-eval](dist/benchmark/eval_configs/lm_eval_task.yaml) | [OpenCompass (Chinese LLMs)](dist/benchmark/eval_configs/opencompass_config.py) | [Inspect AI](dist/benchmark/eval_configs/inspect_ai_task.py) | [Upstream PRs](dist/upstream_prs/)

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
| `spec/` | `myths_50.json` (`M01`–`M50`) & `myths_wave2_50.json` (`M51`–`M100`), `SCORING_RUBRIC.md`, `ANTI_BIAS_RULES.md`, SHA-256 holdout commitments |
| `audits/` | 100 Red-Team reviewed & OpenAlex/Crossref/Open Library-verified dossiers (`M01`–`M100.{json,md}`; `276` sources, `234` DOIs, `0` retracted, `0` Wikipedia) |
| `grades/` | Unblinded Judge 1, blinded Judge 2 (`judge2_gemini/`), `PANEL_REPORT.md`, `FLAG_AUDIT.md`, and 25-item `ADJUDICATION_REPORT.md` |
| `reviews/` | Wave 1 (`redteam/`) and Wave 2 (`wave2/REDTEAM_REPORT_WAVE2.md`, `wave2/redteam/`, `wave2/patches/`) audit records |
| `dist/` | `benchmark/` (`300`-row `dataset.jsonl`, HF + ModelScope cards, `eval_configs/`), `paper/` (`preprint_v0.9`, SVG figures, PDF), `paper_tables/`, `site/` (`100` static HTML+MD briefs), `upstream_prs/`, `OUTREACH_KIT.md` |
| `harness/` | Stage 2 API runner (`run.py`), `compare_snapshots.py` (longitudinal diff + RAG citation tracker), offline tests (`test_run.py`) |
| `scripts/` | Spec validation (`validate_spec.py`, `validate_wave2.py`), blinding, panel aggregation, citation verification, Red-Team & dist builders (`build_dist.py`, `build_wave2.py`) |

## Safety & Integrity Guarantees
- `.env` and the `50`-item unpublished paraphrase holdout (`spec/private_paraphrases_50.json`) are excluded by `.gitignore` and never uploaded.
- Still awaiting explicit paid `T0` execution before final `T0_baseline` freeze: `google_small`, `private_en` holdout, flagship tiers, and `live_rag` mode.
