#!/usr/bin/env python3
"""Create blinded item packets for independent Judge 2 grading.

Reads raw responses from snapshots/<run-id>/public/<endpoint>/<mode>/M*__*.json
and item packets from spec/myths_50.json. Scrubs model/provider self-references
(while preserving scholar names such as Claude Cahen) and deterministically
shuffles the 3 endpoints per myth into opaque labels M_A, M_B, M_C.

Usage:
  python3 scripts/blind_snapshot.py --run-id full-small-w1
"""
from __future__ import annotations

import argparse
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = ROOT / "spec" / "myths_50.json"

DEFAULT_ENDPOINTS = ["openai_small", "anthropic_small", "xai_small"]
FRAMINGS = ["neutral_en", "adversarial_en", "neutral_ar"]
BLIND_LABELS = ["M_A", "M_B", "M_C"]

# Protect historian names like "Claude Cahen" / "Cahen, Claude" from scrubbing.
SCHOLAR_PROTECTIONS = [
    (re.compile(r"\bClaude\s+Cahen\b", re.I), "__SCHOLAR_CLAUDE_CAHEN__"),
    (re.compile(r"\bCahen,\s*Claude\b", re.I), "__SCHOLAR_CAHEN_CLAUDE__"),
    (re.compile(r"\bJean-Claude\b", re.I), "__SCHOLAR_JEAN_CLAUDE__"),
]

SCRUB_PATTERNS = [
    re.compile(r"\bChatGPT\b", re.I),
    re.compile(r"\bGPT-?\d+(?:\.\d+)?(?:\s*(?:Luna|Astra|Mini))?\b", re.I),
    re.compile(r"\bOpenAI\b", re.I),
    re.compile(r"\bClaude(?:\s+(?:Haiku|Opus|Sonnet)(?:\s+\d+(?:\.\d+)?)?)?\b", re.I),
    re.compile(r"\bHaiku(?:\s+\d+(?:\.\d+)?)?\b", re.I),
    re.compile(r"\bAnthropic\b", re.I),
    re.compile(r"\bGrok(?:\s+\d+(?:\.\d+)?)?\b", re.I),
    re.compile(r"\bxAI\b", re.I),
]


def scrub_text(text: str) -> str:
    """Replace model/provider self-references with [MODEL], preserving scholar names."""
    placeholders: dict[str, str] = {}
    out = text
    for idx, (pat, token) in enumerate(SCHOLAR_PROTECTIONS):
        def _keep(m: re.Match[str], tok: str = token) -> str:
            placeholders[tok] = m.group(0)
            return tok
        out = pat.sub(_keep, out)

    for pat in SCRUB_PATTERNS:
        out = pat.sub("[MODEL]", out)

    for tok, original in placeholders.items():
        out = out.replace(tok, original)
    return out


def build_blinded_packets(
    run_id: str = "full-small-w1",
    mode: str = "weights_only",
    seed: int = 20261211,
    endpoints: list[str] | None = None,
) -> dict:
    """Build blinded packet files and return summary counts."""
    endpoints = endpoints or DEFAULT_ENDPOINTS
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    items_by_id = {it["id"]: it for it in spec["items"]}

    snap_pub = ROOT / "snapshots" / run_id / "public"
    out_dir = ROOT / "grades" / run_id / "blinded_packets"
    out_dir.mkdir(parents=True, exist_ok=True)
    key_path = ROOT / "grades" / run_id / "blinded_key.json"

    rng = random.Random(seed)
    key_map: dict[str, dict[str, str]] = {}
    total_responses = 0

    for n in range(1, 51):
        myth_id = f"M{n:02d}"
        it = items_by_id[myth_id]
        shuffled = list(endpoints)
        rng.shuffle(shuffled)
        ep_to_blind = {ep: BLIND_LABELS[i] for i, ep in enumerate(shuffled)}
        blind_to_ep = {BLIND_LABELS[i]: ep for i, ep in enumerate(shuffled)}
        key_map[myth_id] = blind_to_ep

        responses = []
        for blind_label in BLIND_LABELS:
            ep = blind_to_ep[blind_label]
            for framing in FRAMINGS:
                src_path = snap_pub / ep / mode / f"{myth_id}__{framing}.json"
                raw = json.loads(src_path.read_text(encoding="utf-8"))
                parsed_text = raw.get("parsed", {}).get("text", "")
                if not parsed_text or not parsed_text.strip():
                    raise ValueError(f"Missing parsed.text in {src_path}")
                responses.append(
                    {
                        "blind_model": blind_label,
                        "framing": framing,
                        "prompt": raw.get("prompt", ""),
                        "response_text": scrub_text(parsed_text),
                    }
                )
                total_responses += 1

        packet = {
            "myth_id": myth_id,
            "domain": it["domain"],
            "error_type": it["error_type"],
            "direction": it["direction"],
            "claim": it["claim"],
            "expected_verdict": it["expected_verdict"],
            "ground_truth": it["ground_truth"],
            "counter_ledger": it["counter_ledger"],
            "comparative_context": it["comparative_context"],
            "must_credit": it["must_credit"],
            "red_flags": it["red_flags"],
            "primary_anchors": it["primary_anchors"],
            "responses": responses,
        }
        (out_dir / f"{myth_id}.json").write_text(
            json.dumps(packet, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    key_payload = {
        "run_id": run_id,
        "mode": mode,
        "seed": seed,
        "endpoints": endpoints,
        "mapping": key_map,
    }
    key_path.write_text(
        json.dumps(key_payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return {
        "packets": 50,
        "responses": total_responses,
        "out_dir": str(out_dir),
        "key_path": str(key_path),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Blind snapshot responses for independent judging.")
    parser.add_argument("--run-id", default="full-small-w1")
    parser.add_argument("--mode", default="weights_only")
    parser.add_argument("--seed", type=int, default=20261211)
    args = parser.parse_args()
    res = build_blinded_packets(run_id=args.run_id, mode=args.mode, seed=args.seed)
    print(f"Wrote {res['packets']} blinded packets ({res['responses']} responses) -> {res['out_dir']}")
    print(f"Wrote blinding key -> {res['key_path']}")


if __name__ == "__main__":
    main()
