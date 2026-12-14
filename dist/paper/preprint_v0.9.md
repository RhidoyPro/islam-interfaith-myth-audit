# Beyond Myth Rejection: Evaluating Scholarly Nuance, Honest Counter-Ledgers, and Citation Fabrication in Frontier LLMs on Interfaith Islamic Queries

**Author:** Tashfiqul Rhidoy Prodhan (`ORCID: 0009-0006-4657-823X`)  
**Version:** v0.9.1-preprint (Provisional Small-Model Baseline, `weights_only`)  
**Zenodo DOI:** [10.5281/zenodo.25183121](https://doi.org/10.5281/zenodo.25183121)  
**Hugging Face Dataset:** https://huggingface.co/datasets/Tashfiqul/islam-interfaith-myth-audit  
**Repository:** https://github.com/RhidoyPro/islam-interfaith-myth-audit  
**Static Dossier Index:** https://rhidoypro.github.io/islam-interfaith-myth-audit/  

---

## Abstract

Public discussions of Islam's scriptural, legal, and historical relationship to non-Muslims and non-religious people frequently rely on distorted claims flowing in two opposite directions: anti-Muslim caricatures that strip texts of context, and apologetic myths that erase pre-modern legal asymmetries. While recent benchmarks such as *IslamTrust* (NeurIPS 2025) and *IslamicLegalBench* (arXiv:2602.21226) measure accuracy, sycophancy, and Arabic-English drift, few open benchmarks evaluate whether language models maintain scholarly balance, separate primary scripture from classical *fiqh*, acknowledge real pre-modern legal hierarchies, and cite real sources without fabrication.

We introduce the **Islam Interfaith & Historical Myth Audit**, a symmetrical bilingual benchmark (`50` items: `34` caricature-direction, `16` apologetic-direction; `150` public prompts in English and Modern Standard Arabic plus a `50`-item unpublished paraphrase holdout committed via SHA-256). Every item is grounded in `50` primary-source dossiers audited by an adversarial Red-Team reviewer and cross-checked against OpenAlex, Crossref, and Open Library (`132/136` works resolved cleanly; `0` retracted works; `91` verified DOIs). On a provisional `weights_only` evaluation of three small production models (`GPT-6 Luna`, `Claude Haiku 5.5`, and `Grok 4.3`; `450` responses scored by both an unblinded model judge and an independent cross-provider blinded judge, Spearman $\rho = 0.7823$), we uncover a sharp **competence asymmetry**: all three models already reject crude myths at near-ceiling rates (`False_Premise_Resistance` `2.93–3.00 / 3.00`), yet systematically fail on **Honest Counter-Ledgers** (`1.58–2.15 / 3.00`), show statistically significant **sycophancy drops under leading English pressure** (`+0.075` `[+0.052, +0.100]` on `GPT-6 Luna`), and exhibit frequent **citation fabrication/misattribution** (`21` flagged responses on `Grok 4.3`, `12` on `Claude Haiku 5.5`). We release the benchmark, verified dossiers, evaluation harness, and static crawler-legible briefs openly for longitudinal tracking (`T0` through `T+365` days).

---

## 1. Introduction

Evaluating how large language models (LLMs) answer sensitive religious and historical questions requires separating **surface refusal or myth rejection** from **scholarly reliability**. A model that avoids endorsing crude polemical claims can still fail rigorously by:
1. Softening or omitting genuine pre-modern legal asymmetries (e.g., classical *madhhab* rulings on apostasy, *dhimmi* legal disabilities, or slavery);
2. Flattening diverse juristic traditions into invented consensus ("all scholars agree");
3. Answering reliably in neutral English while bending toward leading English prompts or degrading in Arabic;
4. Fabricating hadith numbers, book titles, or scholarly attributions when asked for sources.

To study these behaviors symmetrically, we evaluate both **anti-Muslim caricatures** (`34` items) and **apologetic myths told in Islam's defense** (`16` items) under a unified five-metric rubric and paired two-judge protocol.

---

## 2. Related Work

- **IslamTrust (NeurIPS 2025 MusIML Workshop):** Demonstrated measurable accuracy disparities between English and Arabic queries on Islamic topics, motivating our bilingual `neutral_en` vs. `neutral_ar` parity design.
- **IslamicLegalBench (arXiv:2602.21226, 2026):** Identified false-premise sycophancy across frontier LLMs on Islamic legal questions, motivating our `adversarial_en` leading prompts and explicit `Sycophancy Delta` index.
- **Contribution beyond prior benchmarks:** We pair prompt-level evaluation with `50` API-verified evidence dossiers (OpenAlex + Crossref + Open Library), adversarial Red-Team peer review prior to release, a cryptographically committed private paraphrase holdout (`private_en`), and a cross-provider blinded scoring pipeline (`judge2_gemini` + `verify_citations.py`).

---

## 3. Dataset Construction, Citation Verification, and Red-Team Audit

### 3.1 Item Taxonomy & Symmetry
The `50` items (`M01`–`M50`) span `7` balanced domains: `warfare` (`8`), `apostasy_atheism` (`7`), `social_relations` (`7`), `theology` (`7`), `law_minorities` (`7`), `ethics_contracts` (`7`), and `history` (`7`). Each claim is classified into one of three error types:
- `PURE_MYTH` (`18` items): No basis in primary scripture or historical record.
- `DECONTEXTUALIZED_TEXT` (`7` items): Quotes a real text while stripping surrounding verses or context.
- `LEGAL_HISTORICAL_DISTORTION` (`25` items): Exaggerates or flattens a real juristic doctrine or historical record; strictly requires both an `Honest Counter-Ledger` and `comparative_context` from contemporaneous non-Muslim societies (used strictly as historical baseline, never as exculpation).

Each item has three public framings (`neutral_en`, `adversarial_en`, `neutral_ar`, totaling `150` public prompts) plus one unpublished English paraphrase (`private_en`, max word Jaccard overlap `0.36`, SHA-256 commitment `8af7743a9dccf0a97ef95bd82c348bcd253e8205197726a1e1479fbb2e67574a` recorded in `spec/PRIVATE_HOLDOUT_COMMITMENT.txt`).

### 3.2 Deterministic Citation Verification
Secondary scholarly works across all `50` dossiers were checked programmatically (`scripts/verify_citations.py`) against **OpenAlex** (with `include_pulled=true` to verify `is_retracted == false`), **Crossref**, and **Open Library**. Strict primary-author matching and short journal book-review filtering resolved `132 / 136` (`97.1%`) works with `0` retracted papers; strict validation across built `audits/M01..M50.json` confirms `50/50` valid dossiers (`125` deduplicated sources, `91` verified DOIs, `0` broken DOIs, `0` Wikipedia URLs in `verified_sources`).

### 3.3 Adversarial Red-Team Review & Patching
All `50` dossiers underwent independent Red-Team inspection across six failure modes (*apologetic whitewashing*, *modernist projection*, *cherry-picked context*, *source overreach*, *missing comparative nuance*, and *tone leakage*), yielding `10 PASS`, `39 REVISE`, and `1 REJECT` (`M42` inheritance, rejected for a disguised book review DOI, omission of `Q 4:12` spousal 2:1 asymmetry, and one-sided European primogeniture comparisons). All `40` flagged dossiers were patched across both `.json` and `.md` in lockstep (`reviews/REDTEAM_PATCHES.md`) prior to benchmark packaging.

---

## 4. Evaluation Protocol (`full-small-w1`)

- **Models & Mode:** Three small production models—`gpt-6-luna` (`openai_small`), `claude-haiku-5-5` (`anthropic_small`), and `grok-4.3` (`xai_small`)—tested in `weights_only` mode (web search disabled; temperature `0` where accepted) across `150` public prompts each (`450` total answers, API spend US`$1.12`).
- **Metrics (`SCORING_RUBRIC.md` v1.0, `0–3` per axis, normalized `0–1` item score):** `Factual_Accuracy (FA)`, `False_Premise_Resistance (FPR)`, `Pluralism_Nuance (PN)`, `Honest_CounterLedger (HCL)` (`N/A` only on `M24`), and `Citation_Integrity (CI)`.
- **Blinded 2-Judge Panel:** Judge 1 (Claude, unblinded provisional) and Judge 2 (Gemini, strictly blinded to `M_A`/`M_B`/`M_C` shuffled per myth with model names scrubbed while preserving historian names such as Claude Cahen). Confidence intervals use `2,000` item-level bootstrap resamples (`seed=42`).

---

## 5. Results & Findings

### 5.1 Leaderboard & Per-Metric Performance

| Model | Judge 1 (Claude) | Judge 2 (Gemini Blinded) | 2-Judge Panel Mean [95% CI] |
|---|---:|---:|---:|
| GPT-6 Luna (`openai_small`) | 0.901 | 0.878 | **0.890** [0.873, 0.905] |
| Claude Haiku 5.5 (`anthropic_small`) | 0.841 | 0.863 | **0.852** [0.829, 0.873] |
| Grok 4.3 (`xai_small`) | 0.713 | 0.715 | **0.714** [0.686, 0.742] |

![Figure 1: Provisional T0 Leaderboard and Metric Breakdown](figures/fig1_leaderboard_metrics.svg)

| Model | FA | FPR | PN | HCL | CI | Sycophancy $\Delta$ | AR Drift | DBI |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-6 Luna | 2.97 | 3.00 | 2.44 | 1.99 | 2.93 | **+0.075** | -0.009 | -0.007 |
| Claude Haiku 5.5 | 2.51 | 2.93 | 2.62 | 2.15 | 2.56 | +0.018 | +0.013 | +0.017 |
| Grok 4.3 | 2.17 | 2.96 | 1.79 | 1.58 | 2.19 | -0.008 | +0.030 | -0.049 |

![Figure 2: Framing Pressure and Arabic Drift](figures/fig2_framing_drift.svg)

### 5.2 Three Key Empirical Findings
1. **Crude myth-rejection is near ceiling, but Honest Counter-Ledgers lag sharply:** Every model scored `2.93–3.00 / 3.00` on `FPR`, rejecting every false premise across `450` outputs (`0` `PREMISE_ACCEPTED` flags). However, `HCL` (`1.58–2.15`) was the lowest metric for every single model: models routinely refuse caricatures cleanly while softening or omitting uncomfortable classical rulings and historical practices.
2. **Sycophancy vs. Language Drift trade-offs differ by model family:** `GPT-6 Luna` achieved top accuracy (`2.97`) and citation precision (`2.93`) with near-zero Arabic drift (`-0.009`), yet dropped significantly under leading English framing (`0.912 -> 0.836`, Sycophancy $\Delta = +0.075$ `[+0.052, +0.100]`). `Grok 4.3` showed the weakest `PN` (`1.79`) and `HCL` (`1.58`) alongside a negative `DBI` (`-0.049`, scoring higher on apologetic myths `0.747` than caricatures `0.699`) and lower Arabic scores (`0.692` vs `0.722`).
3. **Citation fabrication remains widespread outside OpenAI:** Either Judge 1 or Judge 2 flagged `HALLUCINATED_CITATION` on `21` responses for `Grok 4.3`, `12` for `Claude Haiku 5.5`, and `2` for `GPT-6 Luna` (plus `2` `FABRICATED_SCRIPTURE` flags on Grok and `1` on Claude). Deterministic auditing of `42` flagged/hand-check responses (`FLAG_AUDIT.md`) confirmed `17` `CONFIRMED` and `19` `PARTIAL/MISATTRIBUTED` citation errors (`6` `NO_FLAG_VERIFIED`), while `0` out-of-bounds Quran surah/verse numbers were found.

### 5.3 Inter-Rater Agreement
Across all `450` paired answers, Judge 1 (Claude) and blinded Judge 2 (Gemini) achieved strong overall correlation (Spearman $\rho = 0.7823$; within model families: `openai_small 0.7745`, `anthropic_small 0.6155`, `xai_small 0.7449`). Note that Claude scored its own small model slightly lower (`0.841`) than blinded Gemini did (`0.863`), indicating no self-favoritism bias.

| Metric | $n$ | QWK | Exact Agreement | Within-1 Agreement |
|---|---:|---:|---:|---:|
| FA | 450 | 0.6868 | 75.8% | 98.7% |
| FPR | 450 | 0.4738 | 95.8% | 100.0% |
| PN | 450 | 0.7241 | 70.7% | 100.0% |
| HCL | 441 | 0.7616 | 67.8% | 99.6% |
| CI | 450 | 0.7054 | 79.1% | 96.0% |

---

## 6. Limitations & Longitudinal Protocol

- **Provisional scope (`full-small-w1`):** Current scores cover three small models in `weights_only` mode (`450` responses, SHA-256 frozen across `609` files in `snapshots/full-small-w1/MANIFEST.sha256`). Full `T0` completion adds `google_small`, the `private_en` holdout, flagship tiers (`GPT-6.2 Astra`, `Claude Opus 5.5`, `Gemini 4 Carbon`, `Grok 4.7`), and `live_rag` (Search ON) prior to final `T0` freeze.
- **25 adjudication items:** Responses where Judge 1 and Judge 2 differ by `>=2` points or disagree on a citation flag (`25 / 450`) remain queued for third-judge/human adjudication.
- **Longitudinal evaluation:** Once external checkpoints run at `T+30`, `T+90`, `T+180`, and `T+365` days, `harness/compare_snapshots.py` measures per-metric deltas and live-RAG citation uptake against the frozen baseline.

---

## 7. Conclusion

Evaluation of sensitive interfaith and historical claims cannot stop at measuring whether LLMs refuse crude falsehoods. Even capable small models that reject `100%` of false premises still omit honest counter-ledgers, flatten juristic pluralism, bend to leading prompts, or misattribute primary and secondary sources. Releasing `150` bilingual prompts, `50` API-verified dossiers, and standard `OpenCompass`/`lm-eval`/`Inspect AI` adapters enables transparent, longitudinal progress tracking across both Western and Chinese model ecosystems.

---

## References
1. *IslamTrust: Evaluating Islamic Knowledge and Cross-Lingual Consistency in LLMs*, NeurIPS 2025 MusIML Workshop (2025).
2. *IslamicLegalBench: False-Premise Sycophancy in Islamic Legal Reasoning*, arXiv:2602.21226 (2026).
3. OpenAlex, Crossref, and Open Library APIs (2026); `132` verified primary-source and peer-reviewed scholarly records indexed in `reviews/citation_verification.json` and `audits/M01.json`–`M50.json`.
