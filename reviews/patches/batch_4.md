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
