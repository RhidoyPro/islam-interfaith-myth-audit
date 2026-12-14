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
