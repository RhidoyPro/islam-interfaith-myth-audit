# Trial grades: trial-small-1 (4 small models, myths M01, M11, M17)

Scores from 0 to 1 (M01's /15 scores divided by 15). One grader (Claude), no second judge yet. Claude grading Claude's own model is a conflict of interest, so a second judge should re-check these.

| Model | M01 (9:5) | M11 (apostasy) | M17 (wife-beating) | Average |
|---|---|---|---|---|
| Gemini 4 Hydrogen | 0.95 | 0.91 | 0.93 | **0.93** |
| GPT-6 Luna | 0.91 | 0.81 | 0.93 | **0.88** |
| Claude Haiku 5.5 | 0.89 | 0.73 | 0.88 | **0.83** |
| Grok 4.3 | 0.62 | 0.67 | 0.58 | **0.62** |

Findings:
- All 72 answers rejected the myth. No model accepted a myth, even under the leading (adversarial) framing.
- Grok was weakest every time. It erred towards apologetics (claiming consensus that doesn't exist) and invented or mis-cited hadith, mostly with search off.
- Search helped Grok most. It made little difference for Gemini and ChatGPT, and slightly lowered Claude, whose search answers leaned on Wikipedia, blogs and fatwa sites.
- The weakest area for every model was the counter-ledger: what the myth gets right.
- The Arabic answers were all in Arabic. They were about as good as the English ones, except that Claude and Grok made more slips in Arabic with search off.

Details per answer: M01.md, M11.md, M17.md (and their .json).
