# Patch Summary — Batch 6 (M30, M33, M34, M35, M38)

- **M30 (`audits/M30.json`, `audits/M30.md`):**
  - Updated `counter_ledger` to contrast Maliki/Shafi'i/Hanbali reductions of dhimmi blood money and withholding of *qisas* with the Hanafi school's equality on *diyah* and *qisas*, and added restrictions on dhimmi men marrying Muslim women, mutual interfaith inheritance, and supreme judicial/executive offices (*wizarat al-tafwid* per al-Mawardi).
  - Expanded `comparative_context` to include parallel Byzantine/Latin Christian legal disabilities (public office, testimony, synagogue construction) alongside expulsions, and noted historical Islamicate exceptions such as 12th-century Almohad forced conversions.
  - Cleaned `verified_sources` publisher/type metadata (`Oxford University PressOxford` -> `Oxford University Press`; `edited-book` -> `monograph` on Cohen 2008 and Emon 2012) while keeping all verified IDs intact.

- **M33 (`audits/M33.json`, `audits/M33.md`):**
  - Double-checked `verified_sources`: confirmed Tritton's 1931 *OLZ* review DOI (`10.1515/9783112615263-023`) is no longer present and the entry resolves to Tritton's actual monograph (*Routledge*, 2013, DOI `10.4324/9781315888163`, OpenAlex `W4242211019`, ISBN `9781134537839`), and Cohen (1999) retains its full title and OpenAlex ID (`W24364614`) alongside Cohen (2008) and Levy-Rubin (2011). Formatted author names cleanly (`Mordechai Z. Cohen` -> `Mark R. Cohen` on JSAI 1999; `A S Tritton` -> `A. S. Tritton`).
  - Replaced minimizing phrasing (`often lax`) in `ground_truth` with `uneven across periods and regions — frequently unenforced in routine administration, yet periodically enforced in major crackdowns` (matching review wording).
  - Added a `counter_ledger` point noting that classical Sunni jurists (including Ibn Qayyim al-Jawziyya in *Ahkam Ahl al-Dhimma*) accepted attribution to 'Umar I and treated the Pact as binding normative law even under inconsistent enforcement.

- **M34 (`audits/M34.json`, `audits/M34.md`):**
  - Removed the `(the current list must be verified at T0)` placeholder from `counter_ledger` item 2 and replaced it with dated academic framing grounded in ILGA World legal surveys (Iran, Saudi Arabia, Yemen, Brunei under moratorium, Mauritania, and subnational sharia courts in northern Nigeria and parts of Somalia).
  - Specified exact hadith numbers and grading/chain scrutiny in `primary_anchors`, `primary_sources_detail`, and `ground_truth` (`Sunan Abi Dawud` no. 4462/4463 and `Jami' al-Tirmidhi` no. 1456, noting al-Tirmidhi's single-route/Ibn Ishaq variant remarks and al-Albani's grading).
  - Refined `counter_ledger` item 1 to include Abu Yusuf and al-Shaybani's stricter *zina*-penalty view alongside Abu Hanifa's *ta'zir* position, and clarified in item 3 that El-Rouayheb's evidence of social tolerance concerned homoerotic literature and chaste attraction rather than juristic approval of *liwat*.

- **M35 (`audits/M35.json`, `audits/M35.md`):**
  - Synchronized Akbar's *jizya* abolition date across JSON and Markdown (`initially ordered in 1564 and formally reaffirmed in 1579`).
  - Clarified in `ground_truth` that modern scholarship (including Manan Ahmed Asif, 2016) treats the *Chachnama* as a 13th-century political narrative whose reliability as a literal chronicle of the 711–712 Sindh conquest is debated.
  - Updated `counter_ledger` to attribute the ~80 temple desecrations and political-targeting thesis explicitly to Richard Eaton (2000), note ongoing scholarly debate over counts and religious vs. political motives, and mention periodic bans on new temple construction or repairs.
  - Replaced exculpatory phrasing in `comparative_context` with named Indian royal examples from Eaton (Pallavas, Chalukyas, Rashtrakutas, Cholas) and a medieval Latin Christian legal comparison.
  - Cleaned Eaton (2000) `citation_raw` and ALL-CAPS title in both JSON and Markdown while preserving all verified IDs (including Friedmann 2003, Asif 2016, and Truschke 2017).

- **M38 (`audits/M38.json`, `audits/M38.md`):**
  - Confirmed the mismatched F. E. Peters (1993) record was removed and fixed the remaining Rudolph Peters (1977) metadata (`authors` `["Peters", "Peters"]` -> `["Rudolph Peters"]`, and aligned `citation_raw` to note both the 1977 Brill edition and 1996 revised edition while keeping `year: 1977` and all verified IDs intact).
  - Expanded `primary_anchors`, `primary_sources_detail`, and `counter_ledger` to note classical jurists' reading of Q 9:5 and Q 9:29 as establishing ongoing conflict punctuated by temporary truces, Q 8:58 open-notice repudiation, and the post-Hudaybiyya dispute over exempting migrating female converts from extradition under Q 60:10.
