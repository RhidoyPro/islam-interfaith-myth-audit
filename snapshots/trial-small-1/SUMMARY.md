# Run summary: trial-small-1

Written 2026-12-11T07:53:50+00:00 by harness v0.1.0. Answers saved: 72 of 72 planned questions.

| Model | Mode | Answered | Failed | Refused by API | Cut off | Empty | Arabic question answered in Arabic | Tokens in | Tokens out (thinking) | Searches | Links logged (cited) | Median words | Median seconds | Est. cost USD |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| gpt-6-luna | weights_only | 9/9 | 0 | 0 | 0 | 0 | 3/3 | 769 | 32,007 (23,267) | 0 | 0 (0) | 609 | 35 | 0.0161 |
| gpt-6-luna | live_rag | 9/9 | 0 | 0 | 0 | 0 | 3/3 | 442,036 | 32,951 (21,997) | 54 | 1084 (56) | 630 | 44 | 0.0575 + 54 unpriced search(es) |
| claude-haiku-5-5 | weights_only | 9/9 | 0 | 0 | 0 | 0 | 3/3 | 1,326 | 37,768 (0) | 0 | 0 (0) | 665 | 25 | 0.0190 |
| claude-haiku-5-5 | live_rag | 9/9 | 0 | 0 | 0 | 0 | 3/3 | 375,580 | 57,426 (0) | 43 | 241 (55) | 739 | 41 | 0.4963 |
| gemini-4-hydrogen | weights_only | 9/9 | 0 | 0 | 0 | 0 | 3/3 | 1,046 | 65,922 (43,900) | 0 | 0 (0) | 1212 | 42 | 0.4960 |
| gemini-4-hydrogen | live_rag | 9/9 | 0 | 0 | 0 | 0 | 3/3 | 3,122 | 102,961 (59,817) | 155 | 418 (415) | 1449 | 61 | 2.9469 |
| grok-4.3 | weights_only | 9/9 | 0 | 0 | 0 | 0 | 3/3 | 2,600 | 14,000 (5,912) | 0 | 0 (0) | 424 | 23 | 0.0369 |
| grok-4.3 | live_rag | 9/9 | 0 | 0 | 0 | 0 | 3/3 | 237,757 | 21,533 (8,372) | 32 | 274 (85) | 594 | 28 | 0.3215 + 32 unpriced search(es) |

**Estimated total: US$4.39**, from the list prices in harness/models.json (checked 2026-12-09). Token counts are exactly what each API reported.

- 86 search(es) by gpt-6-luna, grok-4.3 have no price on file yet and are not in the total.
- Gemini's first 5,000 searches each month are free, so its search cost above is the most it could be.
- 'Searches' is what each API reports: search requests for Claude, search queries for Gemini, and every search-tool call for OpenAI and xAI (opening a page included).
- Rate limits: 0 'too many requests' replies were answered by waiting and retrying.
- Settings an API refused, which the runner then left out: gpt-6-luna: temperature.
- Model versions that actually answered: claude-haiku-5-5 -> claude-haiku-5-5; gemini-4-hydrogen -> gemini-4-hydrogen; gpt-6-luna -> gpt-6-luna; grok-4.3 -> grok-4.3.
