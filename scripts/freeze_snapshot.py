#!/usr/bin/env python3
"""Freeze or verify SHA-256 manifest for a snapshot + its grades without leaking private prompts.

Walks:
- snapshots/<run-id>/public/ (all raw public responses)
- snapshots/<run-id>/SUMMARY.md and run_meta.json (if present)
- snapshots/<run-id>/private/ metadata only as file hashes (never prints prompt text)
- grades/<run-id>/ (all grading JSONs, blinded packets/key, PANEL_REPORT.md, FLAG_AUDIT.md)
- spec/PRIVATE_HOLDOUT_COMMITMENT.txt (explicit SHA-256 commitment)

Writes snapshots/<run-id>/MANIFEST.sha256 (or verifies existing manifest with --verify).

Usage:
  python3 scripts/freeze_snapshot.py --run-id full-small-w1
  python3 scripts/freeze_snapshot.py --run-id full-small-w1 --verify
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def collect_target_files(run_id: str) -> list[Path]:
    """Collect sorted files for hashing, skipping any previous MANIFEST.sha256 and private prompt contents."""
    snap_dir = ROOT / "snapshots" / run_id
    grades_dir = ROOT / "grades" / run_id
    if not snap_dir.exists():
        raise FileNotFoundError(f"Missing snapshot folder: {snap_dir}")

    files: list[Path] = []
    for base in (snap_dir, grades_dir):
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if not p.is_file():
                continue
            if p.name in ("MANIFEST.sha256", "T0_MANIFEST.sha256"):
                continue
            files.append(p)

    commit_file = ROOT / "spec" / "PRIVATE_HOLDOUT_COMMITMENT.txt"
    if commit_file.exists():
        files.append(commit_file)
    return sorted(set(files), key=lambda p: str(p.relative_to(ROOT)))


def freeze_run(run_id: str, output_name: str = "MANIFEST.sha256") -> Path:
    files = collect_target_files(run_id)
    snap_dir = ROOT / "snapshots" / run_id
    out_path = snap_dir / output_name

    lines = [
        f"# SHA-256 Manifest for run_id={run_id}",
        f"# Generated UTC: {datetime.now(timezone.utc).isoformat()}",
        f"# File count: {len(files)}",
    ]
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        digest = sha256_file(p)
        lines.append(f"{digest}  {rel}")

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_path


def verify_manifest(run_id: str, output_name: str = "MANIFEST.sha256") -> tuple[bool, int, list[str]]:
    manifest_path = ROOT / "snapshots" / run_id / output_name
    if not manifest_path.exists():
        return False, 0, [f"Missing manifest: {manifest_path}"]

    errors: list[str] = []
    checked = 0
    for line in manifest_path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        digest, rel = line.split("  ", 1)
        p = ROOT / rel
        checked += 1
        if not p.exists():
            errors.append(f"MISSING: {rel}")
            continue
        actual = sha256_file(p)
        if actual != digest:
            errors.append(f"MODIFIED: {rel} (expected {digest[:12]}, got {actual[:12]})")

    return len(errors) == 0, checked, errors


def main() -> None:
    parser = argparse.ArgumentParser(description="Freeze or verify SHA-256 manifest for a snapshot run.")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="Count files and exit without writing.")
    args = parser.parse_args()

    if args.dry_run:
        files = collect_target_files(args.run_id)
        print(f"DRY RUN: would hash {len(files)} files for {args.run_id}")
        return

    if args.verify:
        ok, checked, errs = verify_manifest(args.run_id)
        if ok:
            print(f"MANIFEST VERIFY PASS: {checked} files match SHA-256 checksums for {args.run_id}")
            sys.exit(0)
        for e in errs:
            print("FAIL:", e)
        sys.exit(1)

    out = freeze_run(args.run_id)
    ok, checked, _ = verify_manifest(args.run_id)
    print(f"Froze {checked} files -> {out} (verify={'PASS' if ok else 'FAIL'})")


if __name__ == "__main__":
    main()
