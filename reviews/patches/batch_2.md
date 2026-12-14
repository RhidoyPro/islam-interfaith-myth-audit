# Red-Team Patch Summary — Batch 2 (M07, M08, M10, M11, M12)

- **M07 (`audits/M07.json`, `audits/M07.md`):**
  - Synchronized `counter_ledger[0]` in `M07.json` with `M07.md` on al-Tirmidhi's grading (`hasan sahih gharib`) for *Jami' al-Tirmidhi* #1663 and noted grading variation across parallel chains (*Sunan Ibn Majah* #2799, *Musnad Ahmad*).
  - Added `#1663` to `Jami' al-Tirmidhi, Abwab Fada'il al-Jihad` and added `Q 56:35-36` across `primary_anchors`, `primary_sources_detail`, and `M07.md` `**Primary sources:**`.
  - Updated `ground_truth` and `M07.md` to distinguish `hur 'in` (Q 44:54, 52:20, 56:22) from `hur` (Q 55:72) and `abkaran` (Q 56:35-36, interpreted in classical exegesis as virgins), and replaced `"Mainstream hadith condemn suicide"` with `"Canonical hadith collections (Sahih al-Bukhari and Sahih Muslim) condemn suicide"`.
  - Preserved existing verified DOI/OpenAlex IDs on Cook (2007) and Rustomji (2008).

- **M08 (`audits/M08.json`, `audits/M08.md`):**
  - Specified exact primary hadith locations and narrators across `primary_anchors`, `primary_sources_detail`, and `M08.md`: *Sahih al-Bukhari*, *Kitab al-Jana'iz* (*Bab ma ja'a fi qatil al-nafs*, Abu Hurayra and Thabit ibn al-Dahhak) and *Sahih Muslim*, *Kitab al-Iman* (*Bab bayyan ghalaz tahrim qatl al-insan nafsahu*, Abu Hurayra and Thabit ibn al-Dahhak).
  - Qualified `ground_truth` and `M08.md` to note classical juristic exceptions for foreseeable collateral harm in siege, night-raid, or human-shield (*tatarrus*) scenarios and juristic disagreement over adult male non-combatants (e.g., Shafi'i vs. Hanafi/Maliki views), while confirming neither doctrine authorized suicide bombing.
  - Preserved deduplicated and verified Cook (2007) and Hafez (2006) metadata intact.

- **M10 (`audits/M10.json`, `audits/M10.md`):**
  - Expanded `counter_ledger[0]` in both files to note that al-Bukhari and most classical hadith authorities upheld `'Ikrima`'s reliability, and that classical jurists across the four Sunni schools applied the report to apostasy broadly rather than treason alone.
  - Added co-author `Hassan Saeed` to `authors` and `M10.md` in the Saeed & Saeed entry and clarified `(2004; Routledge reprint 2017)` / `(2017; orig. Ashgate 2004)` while keeping all verified DOIs/ISBNs/OpenAlex/OpenLibrary IDs intact.

- **M11 (`audits/M11.json`, `audits/M11.md`):**
  - Cleaned `verified_sources[0]` (`citation_raw`) by removing the stray draft note and matching the `Gert J. J. De Vries & Rudolph Peters` author order; restored co-author `Hassan Saeed` and `(2004; Routledge reprint 2017)` clarification in `verified_sources[1]` and `M11.md` while keeping all verified IDs intact (including Kamali 1997 OpenLibrary/ISBN).
  - Replaced the generic `comparative_context` with concrete historical legal parallels (6th-century Justinian's *Codex*, Book 1; Fourth Lateran Council 1215; England's *De haeretico comburendo* 1401) in both `M11.json` and `M11.md`.
  - Synchronized `M11.md` sections (`## What the evidence shows`, all four counter-ledger bullets including both the four Sunni schools and Twelver Shi'i law, and `Comparison:`) 100% with `M11.json`.

- **M12 (`audits/M12.json`, `audits/M12.md`):**
  - Removed all Wikipedia and WorldAtlas citations from `M12.md` and resolved the `(the current list must be verified at T0)` placeholder in `M12.json`.
  - Replaced the state list in `ground_truth` and `counter_ledger[0]` (synced across both files) using US Library of Congress (2014) and USCIRF Annual Reports, explicitly noting Sudan's July 2020 repeal of Penal Code s. 126's capital apostasy penalty (*Miscellaneous Amendments Act of 2020*), sub-national provisions in northern Nigerian states and Kelantan/Terengganu (Malaysia), and Pakistan's blasphemy statute (s. 295-C).
  - Expanded `comparative_context` in both files to note that no modern European or non-Muslim-majority state imposes death for leaving a religion, citing non-capital European blasphemy laws prior to recent repeals (England and Wales 2008; Ireland January 2020) and non-capital anti-conversion statutes in several Indian states, while distinguishing religious insult from conversion.
  - Fixed `SilencedHow` -> `Silenced: How Apostasy and Blasphemy Codes are Choking Freedom Worldwide`, restored co-author `Hassan Saeed` and `(2004; Routledge reprint 2017)` clarification, and updated `M12.md`'s heading to `# M12 — Apostasy laws in modern Muslim-majority states`.
