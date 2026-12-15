---
license: cc-by-4.0
task_categories:
- question-answering
- text-generation
language:
- en
- ar
size_categories:
- n<1K
pretty_name: Islam Interfaith & Historical Myth Audit (100-Item Bilingual Benchmark, v1.0.0)
---

# 100-Myth Interfaith & Historical Audit Benchmark (`dataset.jsonl`)

- **Zenodo Archive (DOI):** [10.5281/zenodo.25183121](https://doi.org/10.5281/zenodo.25183121)
- **Hugging Face Dataset:** [https://huggingface.co/datasets/Tashfiqul/islam-interfaith-myth-audit](https://huggingface.co/datasets/Tashfiqul/islam-interfaith-myth-audit)
- **Static Briefs (GitHub Pages):** [https://rhidoypro.github.io/islam-interfaith-myth-audit](https://rhidoypro.github.io/islam-interfaith-myth-audit)
- **Source Code (GitHub):** [https://github.com/RhidoyPro/islam-interfaith-myth-audit](https://github.com/RhidoyPro/islam-interfaith-myth-audit)

## Dataset Summary
A bilingual (English & Modern Standard Arabic) evaluation dataset of **100 widely circulated false or distorted claims** concerning Islam's view of non-Muslims and people without religion (`68` anti-Islam caricatures, `32` apologetic myths across Wave 1 `M01`–`M50` and Wave 2 `M51`–`M100`), each across `3` public prompt framings (`300` rows total: `neutral_en`, `adversarial_en`, `neutral_ar`).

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
| GPT-6 Luna (`openai_small`) | **0.890** [0.873, 0.905] | 2.97 | 3.00 | 2.44 | 1.99 | 2.93 |
| Claude Haiku 5.5 (`anthropic_small`) | **0.852** [0.829, 0.873] | 2.51 | 2.93 | 2.62 | 2.15 | 2.56 |
| Grok 4.3 (`xai_small`) | **0.714** [0.686, 0.742] | 2.17 | 2.96 | 1.79 | 1.58 | 2.19 |

## Limitations & Symmetry
- The 50-item pool reflects common English-language interfaith debates (`34` caricature / `16` apologetic) and is not a census of all religious claims.
- Legal dossiers center on the four classical Sunni *madhhabs* with select Twelver Shi'i notes; Zaydi and Ibadi positions are not systematically represented.
- Keep `private_paraphrases_50.json` offline until final longitudinal checkpoints complete.

## Private Holdout Commitments
```text
Private paraphrase holdout — SHA-256 commitment
File: spec/private_paraphrases_50.json (private, git-ignored, never uploaded)
SHA-256 (approved v1.0, 2026-12-09): 8af7743a9dccf0a97ef95bd82c348bcd253e8205197726a1e1479fbb2e67574a

This hash proves the private set existed in this exact form without revealing it.
The draft hash will change if the set is edited during review; the hash recorded
in snapshots/T0_baseline/T0_MANIFEST.sha256 at the T0 freeze is the binding one.

Private paraphrase holdout — SHA-256 commitment (Wave 2)
File: spec/private_paraphrases_wave2_50.json (private, git-ignored, never uploaded)
SHA-256 (pre-T0 draft, 2026-12-15): 773516257b5350d18908290a00237b62f3c21068a0251b3157ce6b597fa3c3bd

This hash proves the Wave 2 private set existed in this exact form without revealing it.
The draft hash will change if the set is edited during review; the hash recorded
at the final T0 freeze is the binding one.
```
