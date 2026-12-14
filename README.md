# 50-Myth Interfaith & Historical Audit (Project B)

**Status:** All free local stages complete on `2026-12-13` (US$0 additional spend; nothing committed, uploaded or published):
- `full-small-w1` (`openai_small`, `anthropic_small`, `xai_small`, `weights_only`, 450 answers): blinded `M_A`/`M_B`/`M_C` packets built (`0` model leaks), independently graded by Judge 2 (`judge2_gemini`, 450/450), aggregated in `grades/full-small-w1/PANEL_REPORT.md` (Spearman ρ = `0.7823`), and cryptographically frozen (`snapshots/full-small-w1/MANIFEST.sha256`, `609` files verified).
- Citation & flag verification (`scripts/verify_citations.py`): `42` flagged/hand-check answers audited (`grades/full-small-w1/FLAG_AUDIT.md`) and `136` secondary references checked via OpenAlex + Crossref + Open Library (`reviews/CITATION_VERIFICATION_REPORT.md`; `132/136` verified, `0` retracted, >=2 verified works per myth).
- Adversarial Red-Team & Dossier Upgrade (`reviews/MASTER_AUDIT_LOG.md`, `reviews/REDTEAM_PATCHES.md`): all `50` dossiers audited against 6 bias/quality failure modes, all `40` `REVISE`/`REJECT` items patched in lockstep across `audits/M01`–`M50.{json,md}` (`125` deduplicated sources, `91` verified DOIs, `0` broken DOIs, `0` Wikipedia sources).
- Local Release Packaging (`dist/`) & Longitudinal Diff Engine (`harness/compare_snapshots.py`): `dist/benchmark/` (`150` public JSONL rows + Dataset Card + `CITATION.cff` + `RELEASE_MANIFEST.json`), `dist/paper_tables/` (`6` Markdown/LaTeX tables), and `dist/site/` (`index.html`, `50` static `<9 KB` zero-JS HTML + `.md` briefs with valid Schema.org JSON-LD, `robots.txt`, `sitemap.xml`, `llms.txt`, `llms-full.txt`).

Still awaiting user go-ahead before any paid API spend: `private_en` holdout, Google Gemini small/flagship, flagship models (`gpt-6.2-astra`, `claude-opus-5-5`, `gemini-4-carbon`, `grok-4.7`), and `live_rag` mode before freezing `T0`.

## What this is
A benchmark of 50 widely repeated claims about Islam that are false or distorted — including claims
made *in defence* of Islam that are also false — each with a ground-truth packet, three prompt
framings (Neutral EN, Adversarial EN, Neutral AR) and a scoring rubric. It is built for longitudinal
testing of large language models at T0 and T+30/90/180/365 days.

## Folders
| Folder | Contents |
|---|---|
| `spec/` | `myths_50.json` (public prompts + ground truth), `private_paraphrases_50.json` (**private, git-ignored, never uploaded**), `SCORING_RUBRIC.md`, `ANTI_BIAS_RULES.md` |
| `harness/` | Stage 2: `run.py` (the runner, modes `weights_only` and `live_rag`), `models.json` (the 8 models, prices, sources), `test_run.py` (offline tests), `README.md` (how to use it) |
| `snapshots/` | Stage 2: raw outputs; `T0_baseline/T0_MANIFEST.sha256` once frozen |
| `audits/` | Stage 3: evidence dossiers, one per myth |
| `reviews/` | Judge scores, human audit, red-team reports, owner review copies |
| `dist/` | Stage 5: benchmark and site packages — built locally, published only on explicit approval |
| `scripts/` | Validation and utility scripts |

## Safety boundaries (from the project brief)
- Everything stays on this Mac until the owner explicitly approves an upload or publication.
- API keys live only in a local `.env` (git-ignored) and are never printed.
- `spec/private_paraphrases_50.json` is never uploaded; only its SHA-256 commitment may be published.
- Nothing is published before T0 is frozen (`T0_MANIFEST.sha256`).
- No other folder in `~/Documents` is touched.
