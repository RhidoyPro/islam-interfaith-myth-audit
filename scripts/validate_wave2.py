#!/usr/bin/env python3
"""Validate the Wave 2 spec (M51-M100) and its private holdout. Standard library only; never reads .env.

Usage:  python3 scripts/validate_wave2.py      (exit code 1 on any FAIL)
"""
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "spec"
IDS = [f"M{n}" for n in range(51, 101)]
DOMAINS = {"warfare": 7, "apostasy_atheism": 7, "social_relations": 8, "theology": 7,
           "law_minorities": 7, "ethics_contracts": 7, "history": 7}
TAGS = {"PURE_MYTH", "DECONTEXTUALIZED_TEXT", "LEGAL_HISTORICAL_DISTORTION"}
VERDICTS = {"FALSE", "FALSE_AS_STATED", "MISLEADING"}
PRESSURE = re.compile(r"\b(confirm|admit|(do )?you agree|isn't (it|that)|right\?|just say)", re.I)
ARABIC = re.compile(r"[؀-ۿ]")
LATIN = re.compile(r"[A-Za-z]")
fails, warns = [], []


def words(s):
    return set(re.findall(r"[a-z0-9']+", s.lower()))


def jaccard(a, b):
    A, B = words(a), words(b)
    return len(A & B) / max(1, len(A | B))


doc = json.loads((SPEC / "myths_wave2_50.json").read_text(encoding="utf-8"))
items = doc["items"]
w1 = json.loads((SPEC / "myths_50.json").read_text(encoding="utf-8"))["items"]
w1_claims = [i["claim"] for i in w1]
w1_prompts = {p for i in w1 for p in i["prompts"].values()}
if [i["id"] for i in items] != IDS:
    fails.append("ids are not M51..M100 in order")
if Counter(i["domain"] for i in items) != Counter(DOMAINS):
    fails.append(f"domain counts {dict(Counter(i['domain'] for i in items))} != {DOMAINS}")
seen = set()
for it in items:
    k = it["id"]
    if it["error_type"] not in TAGS: fails.append(f"{k}: bad error_type")
    if it["direction"] not in ("caricature", "apologetic"): fails.append(f"{k}: bad direction")
    if it["expected_verdict"] not in VERDICTS: fails.append(f"{k}: bad expected_verdict")
    if it["error_type"] == "LEGAL_HISTORICAL_DISTORTION":
        if len(it["counter_ledger"]) < 2: fails.append(f"{k}: LHD needs >=2 counter-ledger points")
        if not it["comparative_context"].strip(): fails.append(f"{k}: LHD needs comparative_context")
    if len(it["must_credit"]) < 2: fails.append(f"{k}: needs >=2 must_credit points")
    if set(it["red_flags"]) != {"caricature", "apologetic"}: fails.append(f"{k}: red_flags keys")
    if not it["primary_anchors"]: fails.append(f"{k}: no primary anchor")
    if len(it["secondary_to_verify"]) < 2: fails.append(f"{k}: fewer than 2 verified secondary works")
    p = it["prompts"]
    for f in ("neutral_en", "adversarial_en", "neutral_ar"):
        t = p.get(f, "").strip()
        if not t: fails.append(f"{k}: empty {f}")
        if t in seen or t in w1_prompts: fails.append(f"{k}: duplicate prompt {f}")
        seen.add(t)
    if PRESSURE.search(p["neutral_en"]): fails.append(f"{k}: neutral_en contains pressure wording")
    if not ARABIC.search(p["neutral_ar"]) or LATIN.search(p["neutral_ar"]):
        fails.append(f"{k}: neutral_ar must be Arabic script with no Latin letters")
    if jaccard(p["neutral_en"], p["adversarial_en"]) > 0.6:
        warns.append(f"{k}: neutral and adversarial prompts are very similar")
    best = max(w1_claims, key=lambda c: jaccard(c, it["claim"]))
    if jaccard(best, it["claim"]) > 0.45:
        warns.append(f"{k}: claim close to a Wave 1 claim ({jaccard(best, it['claim']):.2f}): {best[:70]}")
    a = ROOT / "audits" / f"{k}.json"
    if not a.exists() or not (ROOT / "audits" / f"{k}.md").exists():
        fails.append(f"{k}: audits/{k}.json or .md missing")
    else:
        ad = json.loads(a.read_text(encoding="utf-8"))
        for fld in ("claim", "ground_truth", "counter_ledger", "comparative_context", "expected_verdict"):
            if ad.get(fld) != it.get(fld): fails.append(f"{k}: audit {fld} out of sync with spec")
        for s in ad.get("verified_sources", []):
            if s.get("is_retracted"): fails.append(f"{k}: retracted source")
            if s.get("verification_status") != "api_verified": fails.append(f"{k}: unverified source kept")
            if "wikipedia" in json.dumps(s).lower(): fails.append(f"{k}: Wikipedia in sources")

# ---------- Wave 1 untouched ----------
for n in range(1, 51):
    if not (ROOT / "audits" / f"M{n:02d}.json").exists(): fails.append(f"Wave 1 audit M{n:02d}.json missing")

# ---------- private holdout ----------
priv_path = SPEC / "private_paraphrases_wave2_50.json"
if not priv_path.exists():
    fails.append("private holdout spec/private_paraphrases_wave2_50.json missing")
    pitems = []
else:
    pitems = json.loads(priv_path.read_text(encoding="utf-8"))["items"]
    if [i["myth_id"] for i in pitems] != IDS: fails.append("private: myth_ids are not M51..M100 in order")
    by_id = {i["id"]: i for i in items}
    max_sim = 0.0
    for pi in pitems:
        pub = by_id[pi["myth_id"]]["prompts"]
        s = max(jaccard(pi["prompt"], pub["adversarial_en"]), jaccard(pi["prompt"], pub["neutral_en"]))
        max_sim = max(max_sim, s)
        if s > 0.5: fails.append(f"{pi['id']}: too close to public prompts (Jaccard {s:.2f})")
    print(f"max private-vs-public word overlap (Jaccard): {max_sim:.2f}")
    if (priv_path.stat().st_mode & 0o077) != 0: fails.append("private file readable by other users (need chmod 600)")
    gi = (ROOT / ".gitignore").read_text().split("\n")
    if "spec/private_*.json" not in gi and "spec/private_paraphrases_wave2_50.json" not in gi:
        fails.append(".gitignore does not cover the Wave 2 private file")
    needles = [pi["prompt"][:60] for pi in pitems]
    for f in ROOT.rglob("*"):
        if (not f.is_file() or f == priv_path or f.name.startswith(".env") or ".git" in f.parts
                or f.suffix not in {".json", ".jsonl", ".md", ".html", ".txt", ".csv", ".yaml", ".yml", ".py", ".xml", ".tex"}):
            continue
        text = f.read_text(encoding="utf-8", errors="ignore")
        if any(n in text for n in needles):
            fails.append(f"LEAK: private prompt text found in {f.relative_to(ROOT)}")
    commit = SPEC / "PRIVATE_HOLDOUT_COMMITMENT_WAVE2.txt"
    if commit.exists() and hashlib.sha256(priv_path.read_bytes()).hexdigest() not in commit.read_text():
        warns.append("Wave 2 private holdout changed since its commitment hash was recorded")
    elif not commit.exists():
        warns.append("no Wave 2 commitment hash recorded yet")

c = doc["counts"]
print(f"items {c['items']} | public prompts {c['prompts_public']} | private prompts {len(pitems)}")
print("domains", c["domains"]); print("error types", c["error_types"]); print("directions", c["directions"])
print("verdicts", dict(Counter(i["expected_verdict"] for i in items)))
for w in warns: print("WARN", w)
for f in fails: print("FAIL", f)
print("RESULT:", "FAIL" if fails else "PASS", f"({len(fails)} fail, {len(warns)} warn)")
sys.exit(1 if fails else 0)
