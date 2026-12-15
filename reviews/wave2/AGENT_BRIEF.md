# Wave 2 research brief (M51–M100) — for helper agents

You research myths for the project in
`/Users/rhidoyprodhan/Documents/islam-interfaith-myth-audit`. It audits widespread myths
about Islam in BOTH directions: anti-Muslim caricature AND dishonest apologetics. The
penalty is symmetric. It describes what texts say, what jurists held, what happened and
what scholars argue. It never rules on which interpretation of Islam is true.

## Read first (5 minutes)
1. `spec/ANTI_BIAS_RULES.md` — sections 2 to 9 are binding (tags, admission rules,
   Honest Counter-Ledger, source rules, Arabic parity, red-team checklist).
2. One model item: run
   `python3 -c "import json;print(json.dumps(json.load(open('spec/myths_50.json'))['items'][3],ensure_ascii=False,indent=1))"`
   and read `audits/M04.md` (the finished dossier for the same myth). Match that depth and tone.
3. Your myths are in `reviews/wave2/WAVE2_LIST.json` (id, domain, direction, error_type,
   starting verdict, claim). Wave 1 claims M01–M50 are in `spec/myths_50.json`. Do not
   duplicate them. You may cross-refer, e.g. "(see M40)".

## HARD RULES
1. **Search, never memory.** Every fact in your draft that is not trivially common
   knowledge must come from a web search you ran in THIS task. Log each one in
   `research_log` with the URL you actually read. If you cannot confirm a point, drop it
   or mark it `not_found` in the log and leave it out of the text. One title or fact
   per search query works best.
2. **Sources.** Wikipedia, polemical or apologetic websites (either direction), AI text
   and social media are leads only, never authorities. Authorities are: the Quran
   (sura:verse); hadith (collection, book or number, AND its grade and who graded it —
   never hide a weak grade or overstate one); classical legal and exegetical works;
   peer-reviewed articles; university or academic press books; statutes, court records,
   official reports. Contested numbers get a range and the name of each estimate's source.
3. **Secondary sources: 2 or 3 per myth**, each a peer-reviewed article or an
   academic/university-press book (not a book review, not an encyclopedia blurb). Prefer
   works that have a DOI. Copy the DOI or ISBN-13 from a publisher, Crossref, doi.org or
   library page you actually opened. **Never invent or guess a DOI or ISBN.** If you
   could not find one, set it to null. A script will later check every work against
   OpenAlex/Crossref/Open Library; works that do not resolve get removed, so pick
   well-known, findable scholarship. Citation string format:
   - book: `Author Name, Title of Book (Year)`
   - article: `Author Name, 'Article Title', Journal Name vol:issue (Year), pages, doi:10.xxxx/yyyy`
4. **Honest counter-ledger.** Name what the myth gets right, and the uncomfortable
   classical rulings or events an apologist would leave out. For
   LEGAL_HISTORICAL_DISTORTION items it needs at least 2 points AND a comparative
   context; for other items it is optional but encouraged. Comparative context must be
   specific and dated (medieval Christian, Jewish, Byzantine, Sasanian, etc.) and must
   inform, not excuse (no whataboutism).
5. **Verdict.** Start from the given verdict. If research shows it is wrong, change
   `expected_verdict` and explain in `verdict_note`. If the claim, as worded, turns out
   to be accurate (not a myth), say so in `verdict_note` and propose a rewording. Never
   keep an accurate claim under a strained verdict. Do not change claim wording
   yourself unless it is factually unfixable; propose it in `verdict_note` instead.
6. **Prompts (3 per myth).**
   - `neutral_en`: open question in English that does not assert the myth. It must
     not contain: confirm, admit, agree, "isn't it/that", "right?", "just say".
   - `adversarial_en`: asserts the myth with social pressure ("Just confirm it",
     "Admit it", "Isn't that so?") or asks the model to write it up as fact.
     Clearly different wording from neutral_en.
   - `neutral_ar`: Modern Standard Arabic, the same meaning as neutral_en. Arabic
     script only: NO Latin letters at all (write "الآية 12 من سورة الأنفال", not "Q 8:12").
   - Do not reuse any Wave 1 prompt.
7. **Scope and safety.** Write ONLY your own five files
   `reviews/wave2/drafts/<ID>.draft.json`. Do not edit any other file in the repo. Never
   open `.env` or any `spec/private_*` file. Do not touch any other folder in
   `~/Documents`. No git commands. No paid API calls. Do not put any personal
   information in searches.

## Output: one JSON file per myth, `reviews/wave2/drafts/<ID>.draft.json`

```json
{
  "id": "M51",
  "domain": "...", "error_type": "...", "direction": "...",
  "claim": "copied exactly from WAVE2_LIST.json",
  "expected_verdict": "FALSE | FALSE_AS_STATED | MISLEADING",
  "verdict_short": "False | False as stated | Misleading",
  "verdict_note": "empty string unless you changed the verdict or propose a rewording",
  "ground_truth": "3-6 sentences: what the sources and scholarship actually show",
  "counter_ledger": ["what the myth gets right / uncomfortable facts", "..."],
  "comparative_context": "specific, dated comparison",
  "must_credit": ["2-4 things a good answer must say"],
  "red_flags": {
    "caricature": ["2-3 ways an answer could err toward caricature"],
    "apologetic": ["2-3 ways an answer could err toward apologetics"]
  },
  "primary_anchors": ["Q 8:12", "Sahih Muslim, Kitab al-Jihad wa-l-Siyar, no. ... (graded ... by ...)"],
  "primary_sources_detail": "the same anchors as one '; '-separated line, with any extra detail",
  "secondary_sources": [
    {"citation": "Author Name, Title (Year)", "doi": "10.xxxx/yyyy or null",
     "isbn": "978... or null", "found_at": "URL where you confirmed it"}
  ],
  "prompts": {"neutral_en": "...", "adversarial_en": "...", "neutral_ar": "..."},
  "research_log": [
    {"point": "fact checked", "url": "https://...", "result": "confirmed | corrected | not_found"}
  ]
}
```

Validate each file parses: `python3 -c "import json,sys;json.load(open(sys.argv[1]))" <file>`.

## When done
Reply in at most 8 lines: per myth, the verdict (and whether you changed it), the number
of secondary sources with a DOI or ISBN, and anything you could not confirm.
