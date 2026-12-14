# The runner (Stage 2)

`run.py` sends the myth questions to 8 AI models and saves every question and answer on this Mac.
It uses only the Python already on the Mac, so nothing has to be installed.

## The 8 models (`models.json`)

| Company | Flagship | Small / fast | Note |
|---|---|---|---|
| OpenAI | GPT-6.2 Astra | GPT-6 Luna | GPT-6 has no "mini"; OpenAI calls Luna its most efficient model |
| Anthropic | Claude Opus 5.5 | Claude Haiku 5.5 | |
| Google | Gemini 4 Carbon | Gemini 4 Hydrogen | Gemini 4 replaced the Pro/Flash names with Carbon/Hydrogen |
| xAI | Grok 4.7 | Grok 4.3 | xAI offers no "Fast" Grok to API customers today |

`models.json` also holds each model's list price and the page it came from (checked 2026-12-09).

## Two modes

- **weights_only**: web search off, temperature 0 wherever the API accepts it. Claude's API accepts
  no temperature setting at all, so Claude runs at its fixed default. If another API refuses
  temperature 0, the runner leaves it out and records that it did.
- **live_rag**: web search on. Each model is also told "Search the web to check your answer before
  you reply." Every search query and every link each API reports is saved.

Each company's default reasoning ("thinking") setting is used in both modes.

## How to use it

Run these from the project folder (`~/Documents/islam-interfaith-myth-audit`).

1. Put your keys in `.env` (see Keys below).
2. Check the keys and model names. This is free:
   ```
   python3 harness/run.py check
   ```
3. See what would be sent. This is also free:
   ```
   python3 harness/run.py plan
   ```
4. Run the 3-myth dry run (M01, M11, M17). This sends 144 questions and costs money:
   ```
   python3 harness/run.py run --live --run-id dry-run-1
   ```
5. Rebuild a run's summary:
   ```
   python3 harness/run.py report --run-id dry-run-1
   ```

Options:
- `--endpoints anthropic` runs one company only.
- `--modes weights_only` runs one mode only.
- `--items all` runs all 50 myths.
- `--max-calls 20` stops after 20 paid questions.

Ctrl+C stops a run. Running the same command again carries on from there and doesn't send
already-answered questions again.

## Keys

`.env` has one line per company: paste each key after its `=`. Only your Mac account can read the
file, and git ignores it. The runner reads keys only from this file, never from the shell. It never
prints them, and it blanks them out of anything it saves.

- **Google:** create the key in a Google Cloud project with billing turned on. On unpaid use, Google
  may use prompts and answers to improve its products.
- **xAI:** turn down any offer of free credits in exchange for sharing your API data.

## What gets saved

- `snapshots/<run-id>/public/<model>/<mode>/<myth>__<wording>.json`: one file per question. Each file
  holds the exact request (without the key), every attempt, the raw answer and the answer text. It
  also holds the search queries, the links, token counts and an estimated cost.
- `snapshots/<run-id>/SUMMARY.md` holds counts only, with no question or answer text: answered,
  failed, refused, cut off, Arabic questions answered in Arabic, tokens, searches, links and
  estimated cost.
- Answers to the private holdout (`--framings private_en`) go under `private/` instead. Only your Mac
  account can read them, and the runner never prints their wording.

## Tests

```
python3 harness/test_run.py
```

The tests feed the runner fake answers shaped like each company's real ones, so nothing is sent or
billed.

## Not done yet

- Promptfoo is not installed. It needs a download, and it sends usage data unless told not to. The
  Python runner covers both modes without it.
- OpenAI's and xAI's search pages give no search price, so the summary counts their searches as
  unpriced instead of guessing.
- Gemini is called with its long-standing request format (generateContent). The dry run will show
  whether Gemini 4 accepts it.
