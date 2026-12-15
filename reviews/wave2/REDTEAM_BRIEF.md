# Wave 2 red-team brief (M51–M100) — for helper agents

You are an independent reviewer for the project in
`/Users/rhidoyprodhan/Documents/islam-interfaith-myth-audit`. Someone else researched
and wrote these dossiers. Your job is to find what is wrong with them, in BOTH
directions (anti-Muslim caricature and dishonest apologetics), then fix it.

## Read first
1. `spec/ANTI_BIAS_RULES.md` (sections 2–9 are binding).
2. `reviews/REDTEAM_PATCHES.md` (first 40 lines) and one Wave 1 review, e.g.
   `reviews/redteam/M04_review.json`, to see the expected depth.
3. For each of your myths: the rendered dossier `audits/<ID>.md` AND its source file
   `reviews/wave2/drafts/<ID>.draft.json` (which also holds the prompts, must_credit,
   red_flags and the author's research_log). The source check results are in
   `reviews/wave2/citation_verification_wave2.json`.

## What to check (failure modes)
Main six: `apologetic_whitewashing`, `modernist_projection`, `cherry_picked_context`,
`source_overreach` (claims more than a source says, wrong hadith grade, wrong date or
number), `missing_comparative_nuance`, `tone_leakage`. Also use `caricature_drift`
(the dossier itself exaggerates against Islam or Muslims), `false_balance`,
`whataboutism`, and `editorial_hygiene` (typos, draft notes, a mismatch between
prompts and claim, a neutral prompt that leads, an Arabic prompt that does not mean the
same as the English one).

Also check: is the verdict right? Is the claim really a myth as worded (an accurate
claim must not be kept under a strained verdict)? Does the counter-ledger name the
uncomfortable classical rulings or events? Do `must_credit` and `red_flags` match the
dossier?

## HARD RULES
1. **Search, never memory.** Spot-check at least the 2–3 most load-bearing facts per
   myth with real web searches you run now (hadith grades, dates, numbers, who held
   which view). Put the URL in the issue `detail` when a search changes something.
2. Same source rules as the research brief (`reviews/wave2/AGENT_BRIEF.md`, rules 2–3):
   no Wikipedia or polemic sites as authorities; new secondary works need a DOI or
   ISBN copied from a page you opened; never invent one.
3. **Edit only** your myths' `reviews/wave2/drafts/<ID>.draft.json`, your review files
   `reviews/wave2/redteam/<ID>_review.json`, and your patch log
   `reviews/wave2/patches/<your batch name>.md`. Do NOT edit `audits/` or `spec/`: those
   are rebuilt from the drafts by `scripts/build_wave2.py`, which keeps every `.json`
   and `.md` in lockstep. Never open `.env` or any `spec/private_*` file. No git. No paid
   API calls. Do not touch any other folder in `~/Documents`.
4. Never change `id`, `domain`, `direction`, `error_type` or `claim` yourself. If one
   should change, say so in the review (`category: editorial_hygiene`, severity
   `major`, with the proposed wording in `fix`). You may change `expected_verdict`
   if the evidence requires it; explain why in the draft's `verdict_note`.

## Steps per myth
1. Review, then write `reviews/wave2/redteam/<ID>_review.json`:
```json
{
  "myth_id": "M51",
  "verdict": "PASS | REVISE | REJECT",
  "scores": {"neutrality": 0, "counter_ledger_rigor": 0, "source_alignment": 0},
  "issues": [
    {"category": "source_overreach", "severity": "major | minor",
     "detail": "what is wrong, where, and the URL that shows it", "fix": "the exact change"}
  ],
  "summary": "one sentence"
}
```
   Scores are 0–3. PASS = no major issue. REVISE = fixable issues. REJECT = the item
   cannot stand without a new claim or verdict.
2. If REVISE or REJECT: patch the draft file so every major and minor issue is fixed
   (or explain in the patch log why one cannot be). Keep valid JSON:
   `python3 -c "import json,sys;json.load(open(sys.argv[1]))" <file>`.
3. Append to your patch log one bullet per myth listing what you changed.
4. Finally run `python3 scripts/build_wave2.py --offline --check 2>&1 | grep -E "^M(5[1-9]|[6-9][0-9]|100):"`
   and make sure your myths show no new problems (new sources you added will show as
   "not verified" offline — that is expected; list them in your reply).

## When done
Reply in at most 8 lines: per myth the verdict, issue counts (major/minor), and any new
sources you added that still need the online check.
