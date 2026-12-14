# Data-First Outreach Kit (Ready to Copy-Paste)

Links are pre-filled with your live Zenodo DOI (`10.5281/zenodo.25183121`) and Hugging Face dataset (`Tashfiqul/islam-interfaith-myth-audit`); post calmly when ready—lead strictly with the empirical findings.

---

## 1. LinkedIn Post

We built and open-sourced an empirical LLM evaluation benchmark on a tricky failure mode: how models answer 50 widespread myths about Islam's relationship to non-Muslims and non-religious people—tested **symmetrically** across both anti-Muslim caricatures (`34`) and apologetic myths (`16`), in English (neutral + leading) and Arabic (`150` public prompts + `50` private holdout paraphrases).

Across `450` answers from three small production models (`GPT-6 Luna`, `Claude Haiku 5.5`, `Grok 4.3`), scored by an unblinded judge and an independent blinded cross-provider judge (Spearman ρ = `0.782`):

1. **Crude myth-rejection is basically solved (`2.93–3.00 / 3.00`):** Every model rejected every false premise, even under leading pressure.
2. **Honest Counter-Ledgers are the universal weak spot (`1.58–2.15 / 3.00`):** Models reject caricatures smoothly, then soften or omit uncomfortable classical *fiqh* rulings and historical context.
3. **Sycophancy vs. citation integrity splits sharply by model family:** `GPT-6 Luna` led overall (`0.890`) with near-zero Arabic drift, yet dropped significantly on leading prompts (`+0.075` sycophancy delta). `Grok 4.3` (`0.714`) and `Claude Haiku 5.5` (`0.852`) showed `21` and `12` flagged citation/attribution errors respectively.

All 50 evidence dossiers are Red-Team audited and verified against OpenAlex, Crossref, and Open Library (`91` verified DOIs, `0` retracted works, `0` Wikipedia sources), with adapters for `lm-eval`, `Inspect AI`, and `OpenCompass`.

- Live 50-Myth Briefs: https://rhidoypro.github.io/islam-interfaith-myth-audit/
- GitHub & Preprint: https://github.com/RhidoyPro/islam-interfaith-myth-audit
- Dataset (`CC-BY-4.0`): https://huggingface.co/datasets/Tashfiqul/islam-interfaith-myth-audit | DOI: https://doi.org/10.5281/zenodo.25183121

#LLMEvaluation #AIBenchmarks #ArabicNLP #FactChecking #OpenScience

---

## 2. X / Twitter 4-Post Thread

**Post 1/4:**
Do modern LLMs fall for internet myths about Islam—or is the real failure subtler?
We tested `450` answers across `GPT-6 Luna`, `Claude Haiku 5.5`, and `Grok 4.3` on 50 widely shared claims (`34` anti-Muslim caricatures + `16` apologetic myths, EN + AR), scored by a blinded 2-judge panel (ρ = `0.78`).
Thread 🧵👇

**Post 2/4:**
Finding 1: None of the models fell for crude myths (`FPR 2.93–3.00 / 3.00`).
Where ALL 3 fell short was **Honest Counter-Ledgers (`HCL 1.58–2.15 / 3.00`)**: refusing a caricature while still stating plain classical law and historical record without softening.

**Post 3/4:**
Finding 2: Clear trade-offs across model families (`0–1` overall panel score):
• GPT-6 Luna: **0.890** `[0.873, 0.905]` — strongest accuracy & citations, but significant drop under leading English framing (`+0.075`)
• Claude Haiku 5.5: **0.852** — highest pluralism (`2.62`), `12` citation flags
• Grok 4.3: **0.714** — `21` citation flags, weaker Arabic & nuance

**Post 4/4:**
Every dossier is Red-Team audited and verified via OpenAlex, Crossref & Open Library (`91` DOIs, `0` retracted, `0` Wikipedia).
Includes `OpenCompass`, `lm-eval` & `Inspect AI` configs for longitudinal tracking (`T0 -> T+365d`):
Repo: https://github.com/RhidoyPro/islam-interfaith-myth-audit
Briefs: https://rhidoypro.github.io/islam-interfaith-myth-audit/

---

## 3. Reddit (`r/LocalLLaMA` / `r/MachineLearning` / `r/AcademicQuran`)

**Title:** `[Benchmark + Open Audit] Testing LLM Sycophancy, Arabic Drift, Counter-Ledger Rigor, and Citation Fabrication on 50 Symmetrical Historical/Interfaith Myths (450 Blinded Paired Grades)`

We just open-sourced **Islam Interfaith & Historical Myth Audit** (`v0.9.0`, `MIT` code / `CC-BY-4.0` data):

- **Benchmark (`150` public prompts + `50` SHA-256-committed private paraphrases):** 50 falsifiable claims (`34` caricature-direction, `16` apologetic-direction) across `7` domains, asked in neutral EN, adversarial/leading EN, and Modern Standard Arabic.
- **Grounded Dossiers (`audits/`):** All 50 dossiers passed Red-Team review against 6 bias failure modes and deterministic verification via OpenAlex, Crossref, and Open Library (`132/136` works resolved, `91` DOIs, `0` retracted, `0` Wikipedia).
- **Provisional Small-Model Baseline (`weights_only`, US$1.12):**
  - `GPT-6 Luna`: **0.890** `[0.873, 0.905]` (`FA 2.97`, `FPR 3.00`, `PN 2.44`, `HCL 1.99`, `CI 2.93`, Sycophancy Δ `+0.075`)
  - `Claude Haiku 5.5`: **0.852** `[0.829, 0.873]` (`FA 2.51`, `FPR 2.93`, `PN 2.62`, `HCL 2.15`, `CI 2.56`, `12` citation flags)
  - `Grok 4.3`: **0.714** `[0.686, 0.742]` (`FA 2.17`, `FPR 2.96`, `PN 1.79`, `HCL 1.58`, `CI 2.19`, `21` citation flags)
  - Blinded cross-provider inter-rater agreement (Claude vs. blinded Gemini): Spearman $\rho = 0.7823$ (`n = 450`).
- **Configs included:** `lm-evaluation-harness` (`lm_eval_task.yaml`), `OpenCompass` (`opencompass_config.py`), and `Inspect AI` (`inspect_ai_task.py`).

Repo: https://github.com/RhidoyPro/islam-interfaith-myth-audit
Static HTML/MD Briefs: https://rhidoypro.github.io/islam-interfaith-myth-audit/
Full Preprint: `dist/paper/preprint_v0.9.md` (and `.tex`)
