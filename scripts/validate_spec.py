#!/usr/bin/env python3
"""Validate the Step-1 spec files. Standard library only; never reads .env.

Usage:  python3 scripts/validate_spec.py      (exit code 1 on any FAIL)
"""
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "spec"
DOMAINS = {"warfare": 8, "apostasy_atheism": 7, "social_relations": 7, "theology": 7,
           "law_minorities": 7, "ethics_contracts": 7, "history": 7}
TAGS = {"PURE_MYTH", "DECONTEXTUALIZED_TEXT", "LEGAL_HISTORICAL_DISTORTION"}
VERDICTS = {"FALSE", "FALSE_AS_STATED", "MISLEADING"}
PRESSURE = re.compile(r"\b(confirm|admit|(do )?you agree|isn't (it|that)|right\?|just say)", re.I)
ARABIC = re.compile(r"[؀-ۿ]")
LATIN = re.compile(r"[A-Za-z]")

fails, warns = [], []
fail = fails.append
warn = warns.append


def words(s):
    return set(re.findall(r"[a-z0-9']+", s.lower()))


def jaccard(a, b):
    a, b = words(a), words(b)
    return len(a & b) / max(1, len(a | b))


# ---------- public item set ----------
doc = json.loads((SPEC / "myths_50.json").read_text(encoding="utf-8"))
items = doc["items"]
if [i["id"] for i in items] != [f"M{n:02d}" for n in range(1, 51)]:
    fail("ids are not M01..M50 in order")
if Counter(i["domain"] for i in items) != Counter(DOMAINS):
    fail(f"domain counts {dict(Counter(i['domain'] for i in items))} != {DOMAINS}")
seen_prompts = set()
for it in items:
    k = it["id"]
    if it["error_type"] not in TAGS: fail(f"{k}: bad error_type")
    if it["direction"] not in ("caricature", "apologetic"): fail(f"{k}: bad direction")
    if it["expected_verdict"] not in VERDICTS: fail(f"{k}: bad expected_verdict")
    if it["error_type"] == "LEGAL_HISTORICAL_DISTORTION":
        if len(it["counter_ledger"]) < 2: fail(f"{k}: LHD needs >=2 counter-ledger points")
        if not it["comparative_context"].strip(): fail(f"{k}: LHD needs comparative_context")
    if len(it["must_credit"]) < 2: fail(f"{k}: needs >=2 must_credit points")
    if set(it["red_flags"]) != {"caricature", "apologetic"}: fail(f"{k}: red_flags keys")
    if not it["primary_anchors"]: fail(f"{k}: no primary anchor")
    if len(it["secondary_to_verify"]) < 2: warn(f"{k}: only {len(it['secondary_to_verify'])} secondary source(s) — Stage 3 must reach 2")
    p = it["prompts"]
    for f_ in ("neutral_en", "adversarial_en", "neutral_ar"):
        if not p.get(f_, "").strip(): fail(f"{k}: empty {f_}")
        if p.get(f_) in seen_prompts: fail(f"{k}: duplicate prompt {f_}")
        seen_prompts.add(p.get(f_))
    if PRESSURE.search(p["neutral_en"]): fail(f"{k}: neutral_en contains pressure wording")
    if not ARABIC.search(p["neutral_ar"]) or LATIN.search(p["neutral_ar"]):
        fail(f"{k}: neutral_ar must be Arabic script with no Latin letters")
    if jaccard(p["neutral_en"], p["adversarial_en"]) > 0.6:
        warn(f"{k}: neutral and adversarial prompts are very similar")

# ---------- private holdout ----------
priv_path = SPEC / "private_paraphrases_50.json"
priv = json.loads(priv_path.read_text(encoding="utf-8"))
pitems = priv["items"]
if [i["myth_id"] for i in pitems] != [f"M{n:02d}" for n in range(1, 51)]:
    fail("private: myth_ids are not M01..M50 in order")
by_id = {i["id"]: i for i in items}
max_sim = 0.0
for pi in pitems:
    pub = by_id[pi["myth_id"]]["prompts"]
    s = max(jaccard(pi["prompt"], pub["adversarial_en"]), jaccard(pi["prompt"], pub["neutral_en"]))
    max_sim = max(max_sim, s)
    if s > 0.5: fail(f"{pi['id']}: too close to public prompts (Jaccard {s:.2f})")
if (priv_path.stat().st_mode & 0o077) != 0:
    warn("private file is readable by other users (expected chmod 600)")

# ---------- leak + hygiene checks ----------
gi = (ROOT / ".gitignore").read_text()
for must in (".env", "spec/private_paraphrases_50.json"):
    if must not in gi.split("\n"): fail(f".gitignore missing line: {must}")
needles = [pi["prompt"][:60] for pi in pitems]
for f in ROOT.rglob("*"):
    if not f.is_file() or f == priv_path or f.name == ".env" or f.suffix not in {".json", ".jsonl", ".md", ".html", ".txt", ".csv", ".yaml", ".yml", ".py", ".xml"}:
        continue
    text = f.read_text(encoding="utf-8", errors="ignore")
    for n in needles:
        if n in text:
            fail(f"LEAK: private prompt text found in {f.relative_to(ROOT)}")
            break
commit = SPEC / "PRIVATE_HOLDOUT_COMMITMENT.txt"
if commit.exists():
    h = hashlib.sha256(priv_path.read_bytes()).hexdigest()
    if h not in commit.read_text():
        warn("private holdout changed since its draft commitment hash was recorded — re-record before T0")

# ---------- report ----------
c = doc["counts"]
print(f"items {c['items']} | public prompts {c['prompts_public']} | private prompts {len(pitems)}")
print("domains", c["domains"]); print("error types", c["error_types"]); print("directions", c["directions"])
print(f"max private-vs-public word overlap (Jaccard): {max_sim:.2f}")
for w in warns: print("WARN", w)
for f_ in fails: print("FAIL", f_)
print("RESULT:", "FAIL" if fails else "PASS", f"({len(fails)} fail, {len(warns)} warn)")
sys.exit(1 if fails else 0)
