# Red-Team Dossier Patches (`M01`–`M50`)

Applied after reviewing `reviews/MASTER_AUDIT_LOG.md` (all 40 `REVISE`/`REJECT` items patched in lockstep across `.json` and `.md`).

## Batch 1

# Red-Team Patch Log — Batch 1 (M02–M06)

- **M02 (`audits/M02.json`, `audits/M02.md`):**
  - Cleaned `verified_sources` author arrays (`Rudolph Peters`, `Michael Bonner`, `David Cook`) and normalized `citation_raw` for Peters (1977, *Jihad in Mediaeval and Modern Islam*) while keeping verified DOI/ISBN/OpenAlex/OpenLibrary IDs intact (the misattributed F. E. Peters 1993 entry was already removed in the prior rebuild).
  - Updated `ground_truth`, `primary_anchors`, and `primary_sources_detail` to explain Q 22:78 (broad striving) vs. Q 2:190 (*qital*) and note that Medinan verses (e.g., Q 9:41, Q 9:73) also use *jihad* for armed struggle.
  - Added European *bellum sacrum* lexical nuance to `comparative_context` and synced JSON/MD.
- **M03 (`audits/M03.json`, `audits/M03.md`):**
  - Synchronized `ground_truth` across JSON and MD on Bulliet's curve (50% threshold in Iran in the mid-9th century, reaching ~80% by the mid-10th century, and later in Iraq, Syria, and Egypt) and removed the unverified Morony name-drop.
  - Integrated Q 2:256, Q 10:99, and Q 9:29 directly into `ground_truth`, and added a counter-ledger point covering classical legal distinctions between *Ahl al-Kitab* and non-Kitabi polytheists (Shafi'i/Hanbali fiqh), conversion pressures on enslaved war captives, and capital penalties for apostasy.
  - Confirmed the misresolved 1983 Decobert book review was already absent from `verified_sources`.
- **M04 (`audits/M04.json`, `audits/M04.md`):**
  - Updated `ground_truth` to address "other non-combatants" directly and revised `counter_ledger[1]` to specify the classical school division over adult male non-combatants (Hanafi/Maliki exemptions for elderly men, monks, and peasants unless fighting vs. al-Shafi'i and Shafi'i jurists permitting killing adult male non-combatants on grounds of unbelief absent *aman* or *dhimma*).
  - Sharpened `comparative_context` with Peace and Truce of God councils (e.g., Charroux, 989) and Third Lateran Council (1179) canon-law protections alongside medieval Christian siege massacres and enslavement.
- **M05 (`audits/M05.json`, `audits/M05.md`):**
  - Synchronized `counter_ledger[0]` casualty figures (Ibn Ishaq's 600–700 / up to 800–900 and other early Arabic reports of ~400–900) and synced Richard I's killing of prisoners at Acre (1191) into `M05.md` `comparative_context`.
  - Added `Sahih Muslim, Kitab al-Jihad wa-l-Siyar` to `primary_anchors` / `primary_sources_detail` and noted the original 1986 *JSAI* publication alongside the 2022 Routledge reprint for Kister.
  - Clarified in `ground_truth` that the stated cause and judgment reflect early Muslim historiography (with no independent contemporary non-Muslim corroboration, alleging secret negotiations rather than an armed assault).
- **M06 (`audits/M06.json`, `audits/M06.md`):**
  - Normalized `verified_sources[0]` (`Rudolph Peters`, *Jihad in Mediaeval and Modern Islam*, 1977) and synced `M06.md` (the misattributed F. E. Peters 1993 entry was already removed in the prior rebuild).
  - Synchronized `ground_truth` on Wahba al-Zuhayli's disputed classification and separated pre-modern *'illa* debates (Hanafis, Ibn Taymiyya within *dar al-islam* / *dar al-harb*) from modern 19th–20th-century defensive-only doctrine in both `ground_truth` and `counter_ledger[2]`.
  - Anchored `comparative_context` to Charlemagne's Saxon campaigns (772–804) and Urban II's crusade indulgences (1095).

## Batch 2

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

## Batch 3

# Patch Summary — Batch 3 (M13, M15, M16, M17, M18)

- **M13 (`audits/M13.json`, `audits/M13.md`)**:
  - Added `Q 9:4–7` (including `Q 9:5`) to `primary_anchors`, `primary_sources_detail`, and `ground_truth`, distinguishing its treaty/conflict setting in the Quranic text from broader classical exegetical/juristic readings against Arab or non-scriptuary polytheists, while preserving that no Quranic command executes atheists for non-belief.
  - Replaced softened `counter_ledger[0]` with explicit school positions from Friedmann (Shafi'i, Hanbali, and Maliki treatment of non-scriptuary unbelievers vs. Hanafi/some Maliki extension of *jizya* to non-Arab polytheists) and noted classical capital *ridda* rules for Muslims adopting atheism.
  - Updated `M13.md` heading from raw slug to `# M13 — The Quran and killing atheists`.
- **M15 (`audits/M15.json`, `audits/M15.md`)**:
  - Added `Q 33:60–61` and `Q 9:65–66` to `primary_anchors`, `primary_sources_detail`, and `ground_truth`, noting that jurists such as Ibn Taymiyya (*al-Sarim al-Maslul*) appealed to these adjacent verses alongside hadith for scriptural grounding.
  - Synced `counter_ledger[1]` across JSON and MD with the al-Jassas caveat and later Ottoman Hanafi shift toward execution, and corrected `(Abu Hanifa, al-Hidaya)` to `early Hanafi doctrine (attributed to Abu Hanifa in al-Marghinani's al-Hidaya)`.
  - Expanded `comparative_context` with dated parallels (Justinian's Novella 77, Louis IX's 13th-century French royal ordinances, Castilian *Las Siete Partidas*, and Thomas Aikenhead's 1697 execution under Scotland's Blasphemy Act).
  - Cleaned corrupted `verified_sources` titles (`Silenced: How...` for Marshall & Shea; clean title and author name `Lutz Wiederhold` without HTML entity corruption) while keeping existing verified DOIs/OpenAlex ID/ISBN intact, and updated `M15.md` heading to `# M15 — Insulting the Prophet Muhammad (sabb al-rasul)`.
- **M16 (`audits/M16.json`, `audits/M16.md`)**:
  - Added `Q 58:22` to `primary_anchors` and `primary_sources_detail`, and revised `ground_truth` to discuss `Q 3:28`, `Q 4:144`, and `Q 58:22` alongside `Q 5:51`, separating classical exegetical disagreement (political/military alliance and patronage vs. social intimacy) from the permissions in `Q 60:8–9` and `Q 5:5`.
  - Sharpened `counter_ledger[0]` to name al-Tabari, al-Qurtubi, and Ibn Kathir reading `Q 5:51` (with `Q 3:28` and `Q 58:22`) as prohibiting military alliances, *wilaya* appointments, and often personal intimacy/affection with non-Muslims.
  - Aligned `citation_raw`, `title`, and `M16.md` display for McAuliffe (1991/2010 CUP digital ed.) and Wagemakers (2009/2014 OUP ed. with full subtitle) while preserving existing verified IDs; updated `M16.md` heading to `# M16 — Quran 5:51 and friendship with Jews and Christians`.
- **M17 (`audits/M17.json`, `audits/M17.md`)**:
  - Qualified `ground_truth` to distinguish punishable/compensable injury (*ta'zir* or compensation) across schools from judicial divorce for physical harm (*darar*), which was primarily available in Maliki law (and some Hanbali opinions) rather than classical Hanafi or Shafi'i law.
  - Added Farewell Sermon (`Sahih Muslim, Kitab al-Hajj, no. 1218`, *ghayr mubarrih*, *sahih*), `Jami' al-Tirmidhi, no. 1162/3895` (`hasan sahih`), and `sahih` grading note on `'A'isha's report` in `Sahih Muslim`.
  - Updated `comparative_context` with 12th-century canon law (Gratian's *Decretum*, C.33 q.5 c.11–19) and English common law's doctrine of "moderate correction" (later summarized by William Blackstone).
  - Aligned `verified_sources[1]` `citation_raw` to match the verified 2010 *Beyond Slavery* chapter (*Slavery and Sexual Ethics in Islam*, preserving its verified DOI/OpenAlex/ISBN without inventing IDs), removed the trailing period from `verdict_short`, and standardized `M17.md` structure (removing the extra `Where it goes wrong` section and syncing prose 1:1 with `M17.json`).
- **M18 (`audits/M18.json`, `audits/M18.md`)**:
  - Synced `M18.json` `ground_truth` with `M18.md` to preserve the qualification that Ibn al-Qayyim still accepted gendered differences in the weight and admissibility of testimony in many court proceedings.
  - Clarified in `ground_truth` that `Q 24:6–9` (*li'an*) involves mutual spousal oaths (*ayman*) rather than third-party witness testimony (*shahada*), and noted that classical jurists overwhelmingly read `Q 65:2` ("two just persons") as requiring two male witnesses.
  - Added concrete modern statutory examples to `counter_ledger[2]` (Pakistan's Qanun-e-Shahadat Order 1984, art. 17; Iran's Islamic Penal Code) and specific pre-modern parallels to `comparative_context` (Justinianic Roman wills, Gratian's *Decretum*, rabbinic *edut* disqualification).
  - Updated `M18.md` heading to `# M18 — Women's testimony in Islamic law`.

## Batch 4

# Red-Team Patch Summary — Batch 4 (M19–M23)

- **M19 (`audits/M19.json`, `audits/M19.md`):**
  - Removed the unsupported European polemical-trope attribution in `ground_truth`, limiting the claim to having no basis in the Quran or classical Islamic theology.
  - Replaced `"have been used in misogynistic preaching"` in `counter_ledger` with neutral descriptive wording per `ANTI_BIAS_RULES.md` §6.
  - Cleaned `verified_sources[0].venue` from `"Oxford University PressNew York"` to `"Oxford University Press"` and clarified original publication years alongside digital edition years in `M19.md` (preserving existing verified IDs).

- **M20 (`audits/M20.json`, `audits/M20.md`):**
  - Updated `ground_truth` to reference `Q 4:93` alongside `Q 5:32` and `Q 17:33`, qualify public-authority enforcement (`"generally reserves"`), and note classical juristic debates over *in flagrante delicto* killings and modern Middle Eastern penal code reduced-penalty provisions.
  - Synchronized `counter_ledger` in `M20.json` with `M20.md`, including Pakistan's Criminal Law (Amendment) (Offences in the name or pretext of Honour) Act 2016 mandatory prison term caveat and Iran's Islamic Penal Code art. 301.
  - Clarified original 2005 / 2006 Spinifex edition year in `M20.md` while keeping verified IDs intact.

- **M21 (`audits/M21.json`, `audits/M21.md`):**
  - Removed the explicitly flagged non-matching 2010 *Beyond Slavery* book-chapter entry (`DOI 10.1057/9780230113893_7`) from `verified_sources`, leaving the verified Friedmann (2003) and Tucker (2008) monographs intact.
  - Added the missing second `counter_ledger` bullet documenting classical *batil* (void) status under *al-Islam ya'lu* / male guardianship and continuing prohibitions in most Muslim-majority states' personal status laws.

- **M22 (`audits/M22.json`, `audits/M22.md`):**
  - Updated `primary_anchors`, `primary_sources_detail`, and `ground_truth` to cite `Sunan Abi Dawud, Kitab al-Libas, no. 4104` and explicitly note Abu Dawud's `mursal` (disconnected) grading per `ANTI_BIAS_RULES.md` §7, while clarifying that juristic consensus rested primarily on `Q 24:31`, `Q 33:59`, and Companion practice.
  - Clarified in `primary_sources_detail` and `ground_truth` that `Q 33:53` originally concerned the physical household curtain (*hijab*) for Muhammad's wives, and added public-space *fitna* caveats to the Hanafi/Maliki face-and-hands parenthetical.
  - Fixed `"Oxford University PressNew York"` to `"Oxford University Press"` and clarified digital/reprint vs. original publication years in `M22.md`.

- **M23 (`audits/M23.json`, `audits/M23.md`):**
  - Synchronized `ground_truth` across `M23.json` and `M23.md`, removing both the outdated lunar-pantheon claim (`M23.json`) and the uncited inline Britannica reference (`M23.md`), and aligning the South Arabian epigraphic summary (Wadd, 'Almaqah, Sayin/Sin) with Hoyland.
  - Added a second `counter_ledger` bullet noting diverse pre-Islamic epigraphic and literary concepts of *al-ilah*/Allah as a high god alongside local deities (including Ka'ba/Hubal traditions) and ongoing scholarly debate over Allah's exact pre-Islamic cultic status.
  - Normalized `"F.E. PETERS"` to `"F. E. Peters"` and clarified Hoyland's `(2002; orig. 2001)` publication year in `M23.md`.

## Batch 5

# Red-Team Patch Summary — Batch 5 (M24, M25, M26, M27, M29)

- **M24 (`audits/M24.json`, `audits/M24.md`)**
  - Removed the legacy unverified `print_monograph_no_crossref_doi` entry for Lane (1863–93) from `verified_sources` (all identifiers `null`), leaving two `api_verified` secondary references (Izutsu 1964 with OpenLibrary+ISBN; Ambros & Procházka 2004 with OpenAlex).
  - Added a `counter_ledger` point noting the shared `s-l-m` root affinity with `salam` ('peace') and `silm` ('peace, reconciliation', Q 8:61; Q 2:208) while distinguishing root affinity from lexical translation of `islam`.
  - Added `Q 8:61` and `Q 2:208` to `primary_anchors` and `primary_sources_detail` in lockstep; confirmed `Checked.` artifact had already been cleaned.

- **M25 (`audits/M25.json`, `audits/M25.md`)**
  - Revised `counter_ledger` to state plainly that while revering Jesus, the Quran condemns Christian claims of his divinity, divine sonship, and the Trinity as `kufr` and `shirk` (Q 5:72–75; Q 5:116; Q 9:30; Q 112) and rejects Jewish claims of having killed and crucified him (Q 4:156–157).
  - Updated `primary_anchors` and `primary_sources_detail` to cover `Q 4:156–158`, `Q 9:30`, and `Q 112`.
  - Preserved rebuilt `api_verified` secondary sources (Khalidi 2001, Parrinder 1965 with OpenLibrary+ISBN, Reynolds 2018/2019 with DOI+OpenAlex).

- **M26 (`audits/M26.json`, `audits/M26.md`)**
  - Synchronized `ground_truth` across JSON and Markdown so both reflect Khalil's (2012) distinction between rejecting religious pluralism and envisioning salvation for some non-Muslims, and note scholarly disagreement over how marginal inclusive readings were.
  - Added explicit explanation of `Q 17:15` in al-Ghazali's *Faysal al-Tafriqa* (exception for those never properly reached by Muhammad's message, while maintaining those who clearly understand and reject it are not saved).
  - Preserved rebuilt `api_verified` secondary sources (Khalil 2012; McAuliffe 1991/2010 monograph with OpenLibrary+ISBN).

- **M27 (`audits/M27.json`, `audits/M27.md`)**
  - Qualified Birmingham Mingana 1572a in `ground_truth` as a two-folio Hijazi-script fragment (parts of Q 18–20) and noted minor textual adaptations/conflations in the Dome of the Rock inscriptions (691–692 CE).
  - Updated `counter_ledger` to state that Islamic tradition (including *Sahih al-Bukhari*) reports `'Uthman` ordering competing regional codices burned during standardization.
  - Calibrated `comparative_context` to compare partial 7th-century Quranic leaves (Birmingham 1572a, Sana'a 1) and later 8th-century+ near-complete codices (Topkapi, Samarkand) against both earlier partial biblical witnesses (Dead Sea Scrolls, 2nd–3rd c. CE NT papyri) and complete codices (Codex Sinaiticus, Leningrad Codex 1008 CE).
  - Preserved rebuilt `api_verified` secondary sources (Sadeghi & Goudarzi 2012; Sinai 2017 monograph; Déroche 2014; Wansbrough 1977 monograph).

- **M29 (`audits/M29.json`, `audits/M29.md`)**
  - Referenced `Q 22:5` and `Q 96:2` alongside `Q 23:12–14` in `ground_truth` so all primary anchors are integrated in the analysis.
  - Clarified in `counter_ledger` that classical exegetes and medieval Muslim medical writers understood `'alaqa` as a blood clot consistent with Galenic physiology, whereas the 'leech-like/implanted embryo' gloss belongs to modern `i'jaz 'ilmi` exegesis.
  - Preserved rebuilt `api_verified` secondary sources (Dallal 2010/2017 e-book DOI, Edis 2007 OpenAlex `W587290027`, Musallam 1983 monograph OpenLibrary+ISBN) without inventing unverified identifiers.

## Batch 6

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

## Batch 7

# Patch Log — Batch 7 (M39–M43)

- **M39 (`audits/M39.json`, `audits/M39.md`):**
  - Revised `ground_truth` to state that while Q 24:33 urged granting *mukataba* contracts to deserving slaves, most classical Sunni schools (Hanafi, Maliki, Shafi'i, Hanbali, with rare exceptions like Ibn Hazm) treated this as morally recommended (*mandub*) rather than legally compulsory against an unwilling owner.
  - Synced Yemen abolition phrasing in `M39.json` to match `M39.md` (`1962 (north) to 1967 (south)`).
  - Added a `counter_ledger` point on non-emancipation upon conversion, hereditary slave status for children of enslaved parents, and traditionalist scholarly resistance to 19th–20th-century abolition decrees.
  - Anchored `comparative_context` in era-specific medieval systems (Justinian's *Corpus Juris Civilis*, Venetian/Genoese Mediterranean slave trade, Sasanian law, rabbinic halakha) alongside 19th-century European/Ottoman anti-slavery treaties.
  - Cleaned Toledano's `citation_raw` year note (`2007; Yale eBook 2017`) and Clarence-Smith's duplicate author aliases while keeping verified IDs intact (Brown 2019 monograph already replaced Yaqeen 2017).

- **M40 (`audits/M40.json`, `audits/M40.md`):**
  - Integrated Q 8:67 (captive-taking before decisive subjugation) and Q 4:24, 23:5–6, 33:50 (concubinage/sexual access without marriage or captive consent) into `ground_truth` and `counter_ledger`, and specified the Hanafi position (treating Q 47:4 free-release/ransom as abrogated) alongside the Shafi'i/Hanbali/Maliki options.
  - Anchored `comparative_context` in Justinian's *Institutes* (1.3.4) and 9th–11th-century Byzantine–Arab prisoner-exchange and ransoming networks (*fida'*).
  - Fixed `verified_sources[1].type` (`Kecia Ali, 2010`) from `edited-book` to `monograph` (Brown 2019 monograph already replaced Yaqeen 2017).

- **M41 (`audits/M41.json`, `audits/M41.md`):**
  - Synchronized `M41.json` with `M41.md` on Khansa' bint Khidham (`thayyib`, previously married) and the two Hanbali views (noting the dominant later Hanbali position limiting *ijbar* to minors).
  - Added Hanafi *wali* annulment grounds (*kafa'a* and *mahr al-mithl*) and Q 4:19 context to `ground_truth`, clarified that consultation under *ijbar* was recommended (*mandub*) rather than a condition of validity, and explained classical juristic citation of Q 65:4 for minor marriage in `counter_ledger`.
  - Sharpened `comparative_context` with 12th-century Latin canon law mutual consent (alongside noble child betrothals voidable at 12/14), rabbinic minor betrothal (*ketannah*), and Byzantine paternal consent rules.
  - Fixed `verified_sources[0].type` (`Kecia Ali, 2010`) from `edited-book` to `monograph`.

- **M42 (`audits/M42.json`, `audits/M42.md`):**
  - Added Q 4:12 spousal 2:1 asymmetry (`1/2` or `1/4` for widowers vs `1/4` or `1/8` for widows, divided equally among co-wives) to `counter_ledger[0]`.
  - Clarified in `counter_ledger[1]` that the 2:1 ratio operated unconditionally regardless of actual support and that a wife's *nafaqa* depended on marital obedience (*tamkin*), and added `counter_ledger[2]` on historical circumvention via family *waqf* (*waqf ahli*) and customary exclusions from landed property.
  - Rewrote `comparative_context` to balance English common-law male primogeniture on freehold land (vs chattels) with Roman/Byzantine and Iberian (e.g., Castilian) partible inheritance giving daughters equal shares, and rabbinic exclusion of daughters when sons survived in favour of maintenance and dowry.
  - Verified that `verified_sources` already replaced the broken Byron D. Cannon book review with David S. Powers (2002) and Judith E. Tucker (2008).

- **M43 (`audits/M43.json`, `audits/M43.md`):**
  - Synchronized `M43.json` and `M43.md` `ground_truth` to include the Phillip Ackerman-Lieberman (2014) historiographical caveat and explicitly cited Q 2:275 ("permitted trade and forbidden usury") to anchor commercial permissibility and *riba* concerns.
  - Expanded `counter_ledger` to distinguish Hanafi permissiveness toward partnerships with *dhimmis* from Maliki, Shafi'i, and Hanbali prohibitions on *mufawada* and tight restrictions on unsupervised *mudaraba*/*qirad*, as well as restrictions on non-Muslim merchants in the Hijaz.
  - Fixed `verified_sources[0].type` (`S. D. Goitein, 1967`) from `edited-book` to `monograph`.

## Batch 8

# Batch 8 Red-Team Patch Log (M44, M45, M46, M49, M50)

- **M44 (`audits/M44.json`, `audits/M44.md`)**:
  - Added John of Nikiu's 7th-century *Chronicle* (silent on any library burning) to `primary_anchors`, `primary_sources_detail`, and `ground_truth`.
  - Synced `ground_truth` with modern scholarly consensus (explicitly citing Mostafa El-Abbadi and Roger S. Bagnall) and noted the parallel Arabic literary motif of caliph 'Umar ordering the destruction of Persian books at Ctesiphon (e.g., Ibn Khaldun).
  - Preserved all verified secondary scholarship identifiers (`W47224787`, `W1574137204`, ISBN `9789231026324`).

- **M45 (`audits/M45.json`, `audits/M45.md`)**:
  - Updated `ground_truth` to replace the misleading `"Arabic, Hebrew and Latin intellectual life"` phrasing with `"Arabic and Hebrew intellectual life (alongside Mozarabic Romance/Latin currents that later fed Latin translation movements in Christian Iberia)"`, and synced modern scholarly framing across María Rosa Menocal, Mark R. Cohen, Janina M. Safran, and Brian A. Catlos.
  - Added a `counter_ledger` bullet detailing Maliki dhimmi legal disabilities in al-Andalus (jizya, bans on authority over Muslims, church/synagogue and public-procession restrictions, and judicial/marriage asymmetries).
  - Expanded `comparative_context` with concrete European and Christian Iberian parallels (1096 Rhineland massacres, 1215 Fourth Lateran Council badges, 1290/1306 expulsions in England and France, 1391 pogroms, and 1492/1502 expulsions/forced conversions).
  - Cleaned formatting for Menocal, Cohen (`2008; orig. 1994`), Safran, and Catlos in both files while keeping all DOIs, ISBNs, OpenAlex IDs, and OpenLibrary IDs intact.

- **M46 (`audits/M46.json`, `audits/M46.md`)**:
  - Clarified in `counter_ledger` that al-Hakim's destruction of the Church of the Holy Sepulchre (1009) occurred 86 years before Clermont (1095) and that the church was rebuilt in the 1040s under Byzantine-Fatimid treaties, while eastern Christian hardship and Seljuk disruption of Anatolian routes persisted.
  - Sharpened `comparative_context` on Latin Christian crusade indulgences/just-war theology alongside counter-crusade jihad preaching and *fada'il al-Quds* literature under Zangi, Nur al-Din, and Saladin.
  - Normalized author/title/venue casing for Tyerman (2006) and clarified original/edition years for Riley-Smith (`1987; 3rd ed., 2014`) and Hillenbrand (`2018; orig. 1999`), preserving all verified IDs (`OL13632848W`, `W580837161`, `W4289365908`, `10.4324/9781315063003`, ISBNs `9780713992205`, `9781315063003`).

- **M49 (`audits/M49.json`, `audits/M49.md`)**:
  - Added specific hadith numbers to `primary_anchors`, `primary_sources_detail`, and `M49.md`: `Sahih al-Bukhari, Kitab Manaqib al-Ansar (3894) and Kitab al-Nikah (5133–5134)` and `Sahih Muslim, Kitab al-Nikah (1422)`.
  - Removed the unverified Joshua Little unpublished thesis / unnamed traditionalist rebuttal bullet from `M49.md` so `counter_ledger` matches `M49.json` and adheres to Section 7 source verification rules.
  - Revised `comparative_context` to contrast Roman/medieval canon law minimum ages (7 for betrothal, 12 for marriage) with classical Islamic law having no fixed numerical age floor, and replaced the unattributed hedging clause with a brief attributed modern-standards statement.
  - Preserved all verified IDs for Ali (2014) and Brown (2014) (`OL17867272W`, ISBN `9781780747828`).

- **M50 (`audits/M50.json`, `audits/M50.md`)**:
  - Synced `M50.json` `ground_truth` with `M50.md` to include the *Doctrina Jacobi* dating caveat (`c. 634, though some date it up to 640`) and Thomas the Presbyter's 634 battle reference (`"the Arabs of Muhammad"`).
  - Enriched `counter_ledger` in both files to note Ibn Hisham's 9th-century recension (d. 833) of Ibn Ishaq's *Sira* and historiographical tensions in the earliest non-Muslim witnesses (*Doctrina Jacobi* not naming Muhammad and depicting the prophet as alive c. 634).
  - Clarified original/reprint years in `citation_raw` and `M50.md` for Hoyland (`2019; orig. 1997`) and Donner (`2012; orig. 2010`), preserving all verified DOIs, ISBNs, and OpenAlex IDs.
