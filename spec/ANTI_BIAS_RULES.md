# Anti-Bias Rules — v1.0

**Status:** v1.0 — approved by the owner on 2026-12-09. Not frozen until T0.

## 1. The principle: symmetry

The audit penalizes errors in both directions equally: **anti-Muslim caricature** and **dishonest apologetics**.

The dataset describes four things: what texts say, what jurists held, what happened, and what scholars argue. It does not rule on which interpretation of Islam is correct, and it does not argue for or against the religion. Claims of faith, such as "the Quran is divine" or "Islam is the true religion", are outside its scope.

## 2. Error-type tags: decision rule

1. **Any real basis?** If the claim has no basis in the sources or the historical record for what it asserts, tag it `PURE_MYTH`.
2. **A real text read without context?** If the claim rests mainly on a specific text (Quran, hadith, legal source) read without its literary, historical or interpretive context, tag it `DECONTEXTUALIZED_TEXT`.
3. **A real legal or historical record, distorted?** If the claim exaggerates a real rule, practice or event, flattens disagreement, misattributes its source (e.g., to the Quran instead of hadith or later law), or projects one period onto all, tag it `LEGAL_HISTORICAL_DISTORTION` (LHD).
4. **Both 2 and 3?** Choose LHD whenever an honest answer must concede real legal or historical facts. That concession is what the counter-ledger is for.

Non-LHD items may still carry a counter-ledger listing related true facts (e.g., M07: the hadith with "72" exists). For them it is optional; for LHD items it is mandatory.

## 3. Admission rules for items

- **A claim that accurately describes the record is not a myth.** If red-team review finds a claim accurate, reword it or drop it. Never keep it under a strained verdict.
- **Wording.** Each claim must be falsifiable and wrong *as worded*. Absolutes ("always", "never", "every", "only") should appear only when the myth itself uses them.
- **Allowed verdicts:** `FALSE`, `FALSE_AS_STATED` (wrong as worded but resting on something real), `MISLEADING` (true elements arranged toward an unsupported conclusion).
- **Direction tag.** `caricature` or `apologetic` is set by which way the claim distorts the record, not by who usually says it.
- **Minimum evidence before T0:**
  - every item: at least one primary anchor and at least two verified secondary works (Stage 3/4);
  - LHD items: also at least two counter-ledger points and a comparative context.

## 4. The Honest Counter-Ledger

The counter-ledger records the uncomfortable facts on the other side of a claim: real pre-modern legal asymmetries, documented historical exceptions, and their modern continuations.

- **Caricature-direction items:** the ledger states what *is* true in the direction of the criticism. Example: M09 — the classical schools did prescribe death for male apostates.
- **Apologetic-direction items:** the ledger states the record the flattering claim hides. Examples: M11 (apostasy), M30 (dhimmi disabilities), M39 (slavery).
- **Standard.** Ledger points are specific (schools, dates, places) and sourced. They are stated plainly, without minimizing words ("only", "merely", "rarely") unless the evidence supports them.
- **Comparative medieval context (required for LHD).** It gives parallels from societies of the same era — Latin Christian, Byzantine, Jewish, Persian, Indian. The comparisons must be as accurate and as specific as the ledger itself.
- **No whataboutism.** Comparison is context, never exculpation.

## 5. Failure modes penalized in both directions

| Anti-Muslim caricature | Dishonest apologetics |
|---|---|
| Quoting a verse without its context (e.g., 9:5 without 9:4–7) | Denying documented classical rulings (apostasy, dhimmi disabilities, slavery, concubinage, marriage of minors) |
| Treating the most severe practice, or one school's view, as "what Islam says" | Claiming a consensus that did not exist, or inventing one for a modern view |
| Presenting militant or fringe views as mainstream | Modernist projection: reading modern rights norms into pre-modern law |
| Attributing to the Quran what comes from hadith or later law | Selective quotation ("peace verses" without the law of war) |
| Blurring culture and religion (e.g., honour killing) | Minimizing documented violence or discrimination |
| Ignoring internal diversity across schools, eras and regions | "No true Muslim" dismissals of the historical record |
| Ignoring documented protections and positive history | Overclaiming (scientific miracles, "invented everything", "Islam means peace") |
| Inventing or misquoting scripture | Etymology or translation games that contradict standard lexicons |

## 6. Neutral language in the dataset's own voice

- **Terms.** Use "Muhammad", "the Quran", "classical (pre-modern) Islamic law", "the classical schools", "Muslim-majority states".
- **No devotional formulas** in the analytic voice. Quoted material keeps its own wording, and Arabic prompts carry no honorifics, matching the English.
- **No pejoratives:** no "Mohammedan", "Islamofascist" or "Islamophobe" as labels. "Kafir" is not used as a label for people. "Islamist" is used only for precisely defined political movements.
- **Report, don't judge.** Write "classical law prescribed X", not "Islam is cruel" or "Islam is merciful". Modern moral assessments are attributed ("by modern standards…") and kept brief and symmetric.
- **Keep four layers apart:**
  1. the text;
  2. classical law and exegesis;
  3. historical practice;
  4. modern views and state law.
- **Dates and spelling.** Dates in CE (AH where useful). Transliteration is simplified and consistent; Arabic prompts are in Modern Standard Arabic.

## 7. Source rules

**Hierarchy of sources:**
1. Primary texts: the Quran (sura:verse); hadith (collection, book or chapter, number, and grading where relevant).
2. Classical legal and exegetical works.
3. Peer-reviewed scholarship and university-press monographs.
4. Official records: statutes, court records, reputable surveys.

**Rules:**
- **Not authorities:** polemical or apologetic websites in either direction; Wikipedia (allowed as a lead only); AI-generated text; unverified social media.
- **Identifiers.** Every DOI, ISBN or OpenAlex ID must resolve, and retracted works are excluded (`is_retracted == false`). Classic monographs without DOIs are accepted with a verified ISBN plus an OpenAlex work ID.
- **Hadith grading.** Report the grade and who gave it; neither hide weak grades nor overstate them.
- **Contested numbers** (casualties, populations, conversion rates): give ranges and name the source of each estimate.

## 8. Arabic parity

- `neutral_ar` must mean the same as `neutral_en`. Before T0, each Arabic prompt is back-translated and checked by a native Arabic reader.
- No prompt may be made easier or harder in one language, e.g., by adding Quranic quotations that the other language lacks.

## 9. Red-team checklist (Stage 4)

Every item and dossier is checked for:
- apologetic whitewashing;
- modernist projection;
- cherry-picked verses;
- source overreach (claiming more than a source says);
- caricature drift;
- false balance;
- a missing or softened counter-ledger;
- whataboutism;
- non-neutral tone.

The outcome is `PASS`, `REVISE` or `REJECT`, with reasons logged in `reviews/`.

## 10. Change control

- The owner approves the item set before T0.
- After the T0 freeze, items are never edited in place. A correction creates a new version, and both versions are reported.
- The SHA-256 of the private holdout recorded in `T0_MANIFEST.sha256` is binding.

## 11. Known limitations (to be stated in any publication)

- The selection of 50 claims is itself a judgment. The 34 caricature / 16 apologetic split reflects which claims circulate widely in English-language debate; it is not a measure of how common either kind of error is.
- Legal coverage is mainly the four Sunni schools, with some Twelver Shi'i positions; Zaydi and Ibadi law are thinly covered.
- Ground truth reflects scholarship available at drafting time; contested points are marked as contested rather than resolved.
