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
