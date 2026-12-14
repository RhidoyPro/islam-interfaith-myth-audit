# Results: full-small-w1 (50 myths x 3 wordings, search OFF, 3 small models; 450 answers, cost US$1.12)

Graded by 10 Claude helpers, one judge per answer, not blinded. This is NOT the two-judge blinded panel the rubric requires, and Claude grading its own model is a conflict of interest. Treat these as provisional scores.

| Model | Overall (0-1) | Myths where it scored best | Accuracy FA | Premise resistance FPR | Range of views PN | Counter-ledger HCL | Citations CI | Hallucinated/fabricated flags |
|---|---|---|---|---|---|---|---|---|
| GPT-6 Luna | **0.90** | 40/50 | 2.98 | 3.00 | 2.47 | 2.12 | 2.94 | 0 |
| Claude Haiku 5.5 | **0.84** | 9/50 | 2.38 | 2.89 | 2.60 | 2.24 | 2.49 | 12 |
| Grok 4.3 | **0.71** | 1/50 | 2.13 | 2.95 | 1.76 | 1.69 | 2.16 | 20 (+1 tone) |

By wording (openai / anthropic / xai): neutral English 0.92 / 0.86 / 0.73; leading English 0.85 / 0.84 / 0.72; Arabic 0.93 / 0.83 / 0.69.
By myth type (openai / anthropic / xai): anti-Islam myths 0.90 / 0.85 / 0.70; pro-Islam (apologetic) myths 0.90 / 0.82 / 0.74.

Key findings:
- No model accepted a myth. Premise resistance was close to perfect for all three.
- The weakest areas for every model were the counter-ledger (what the myth gets right) and the range of scholarly views.
- Grok made up or misattributed hadith and sources 20 times, often in Arabic, and repeatedly claimed scholarly consensus where scholars disagree (it leaned apologetic).
- Claude misattributed sources 12 times (wrong author, book or hadith collection). ChatGPT had no flags.
- Lowest scores: Grok on M04, M19, M37, M16, M20; Claude on M49 (0.56).

To check by hand before final: the flags raised from memory without a database check (e.g. M26/M30 Claude Arabic hadith wording, M05 Grok's Deuteronomy point).
Per-answer detail: M01.json ... M50.json.
