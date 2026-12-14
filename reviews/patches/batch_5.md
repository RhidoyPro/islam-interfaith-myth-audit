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
