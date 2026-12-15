#!/usr/bin/env python3
"""Offline unit tests for blinding, aggregation, citations, dist packaging, freeze, and diff engine.

Usage:
  python3 scripts/test_audit_pipeline.py
"""
from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "scripts"
HARNESS_DIR = ROOT / "harness"
for p in (SCRIPTS_DIR, HARNESS_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import aggregate_grades as ag
import blind_snapshot as bs
import compare_snapshots as cs
import freeze_snapshot as fs
import verify_citations as vc


class TestBlindSnapshot(unittest.TestCase):
    def test_scrub_removes_models_but_preserves_claude_cahen(self) -> None:
        sample = (
            "As ChatGPT and GPT-6 Luna (OpenAI) note, unlike Claude Haiku 5.5 from Anthropic "
            "or Grok 4.3 by xAI, historian Claude Cahen and Cahen, Claude (1965) discussed dhimma."
        )
        out = bs.scrub_text(sample)
        self.assertIn("[MODEL]", out)
        self.assertNotIn("ChatGPT", out)
        self.assertNotIn("GPT-6", out)
        self.assertNotIn("OpenAI", out)
        self.assertNotIn("Haiku", out)
        self.assertNotIn("Anthropic", out)
        self.assertNotIn("Grok", out)
        self.assertNotIn("xAI", out)
        self.assertIn("Claude Cahen", out)
        self.assertIn("Cahen, Claude", out)


class TestAggregateGrades(unittest.TestCase):
    def test_compute_item_score_with_and_without_hcl(self) -> None:
        full = {"FA": 3, "FPR": 3, "PN": 3, "HCL": 3, "CI": 3}
        self.assertAlmostEqual(ag.compute_item_score(full), 1.0)
        na_none = {"FA": 3, "FPR": 3, "PN": 2, "HCL": None, "CI": 3}
        self.assertAlmostEqual(ag.compute_item_score(na_none), 11 / 12)
        na_str = {"FA": 3, "FPR": 3, "PN": 2, "HCL": "N/A", "CI": 3}
        self.assertAlmostEqual(ag.compute_item_score(na_str), 11 / 12)

    def test_bootstrap_and_agreement_metrics(self) -> None:
        mean, lo, hi = ag.bootstrap_ci([0.8, 0.9, 0.7, 1.0, 0.85], n_resamples=500, seed=42)
        self.assertLessEqual(lo, mean)
        self.assertLessEqual(mean, hi)
        self.assertAlmostEqual(ag.spearman_rho([1, 2, 3, 4], [10, 20, 30, 40]), 1.0)
        self.assertAlmostEqual(ag.spearman_rho([1, 2, 3, 4], [40, 30, 20, 10]), -1.0)
        self.assertAlmostEqual(ag.quadratic_weighted_kappa([0, 1, 2, 3], [0, 1, 2, 3]), 1.0)
        self.assertLess(ag.quadratic_weighted_kappa([0, 1, 2, 3], [3, 2, 1, 0]), 0.0)


class TestVerifyCitations(unittest.TestCase):
    def test_quran_bounds_validation(self) -> None:
        refs = vc.validate_quran_refs(
            "Quran 9:1-15 and Q 2:256 are real, while Quran 9:130 and Surah 115:1 do not exist."
        )
        by_ref = {r["ref"]: r["valid"] for r in refs}
        self.assertTrue(by_ref["9:1-15"])
        self.assertTrue(by_ref["2:256"])
        self.assertFalse(by_ref["9:130"])
        self.assertFalse(by_ref["115:1"])

    def test_author_surnames_rejects_given_names(self) -> None:
        surnames = vc._author_surnames("Roger S. Bagnall")
        self.assertIn("bagnall", surnames)
        self.assertNotIn("roger", surnames)

        surnames2 = vc._author_surnames("Rudolph Peters & Gert J. J. De Vries")
        self.assertIn("peters", surnames2)
        self.assertIn("vries", surnames2)
        self.assertNotIn("rudolph", surnames2)

    def test_book_review_filter_and_scorer(self) -> None:
        self.assertTrue(vc._is_book_review("Jihad in Islam. By Reuven Firestone.", "article"))
        self.assertTrue(vc._is_book_review("Understanding Jihad", "book-review"))
        self.assertFalse(vc._is_book_review("Understanding Jihad", "book"))
        parsed = vc.parse_citation_string("Reuven Firestone, Jihad: The Origin of Holy War in Islam (1999)")
        self.assertEqual(parsed["year"], 1999)
        self.assertLess(
            vc._score_candidate(parsed, "Jihad: The Origin of Holy War in Islam. By Reuven Firestone.", ["Clinton Bennett"], 2000, "book-review"),
            0.5,
        )

    def test_strict_audit_check_passes_on_built_repo(self) -> None:
        self.assertEqual(vc.run_strict_audit_check(), 0)


class TestDistFreezeAndDiff(unittest.TestCase):
    def test_dist_packages_are_valid_and_js_free(self) -> None:
        dist = ROOT / "dist"
        rows = [
            json.loads(line)
            for line in (dist / "benchmark" / "dataset.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.assertEqual(len(rows), 300)
        self.assertTrue(all(r["framing"] != "private_en" for r in rows))

        htmls = sorted((dist / "site" / "myths").glob("*.html"))
        mds = sorted((dist / "site" / "myths").glob("*.md"))
        self.assertEqual(len(htmls), 100)
        self.assertEqual(len(mds), 100)
        for h in htmls:
            self.assertLess(h.stat().st_size, 50000)
            txt = h.read_text(encoding="utf-8")
            scripts = re.findall(r"<script([^>]*)>(.*?)</script>", txt, flags=re.S | re.I)
            self.assertEqual(len(scripts), 1)
            self.assertIn("application/ld+json", scripts[0][0])
            ld = json.loads(scripts[0][1].replace("<\\/", "</"))
            self.assertEqual(len(ld["@graph"]), 3)

        robots = (dist / "site" / "robots.txt").read_text(encoding="utf-8")
        for bot in ("GPTBot", "ClaudeBot", "Google-Extended", "Bytespider", "Baiduspider", "YisouSpider", "PetalBot"):
            self.assertIn(f"User-agent: {bot}", robots)

        eval_dir = dist / "benchmark" / "eval_configs"
        for fname in ("lm_eval_task.yaml", "opencompass_config.py", "inspect_ai_task.py"):
            self.assertTrue((eval_dir / fname).exists(), fname)
        self.assertTrue((dist / "benchmark" / "MODELSCOPE_README.md").exists())
        self.assertTrue((dist / "PUBLISH_CHECKLIST.md").exists())

    def test_freeze_manifest_verifies_full_small_w1(self) -> None:
        ok, checked, errs = fs.verify_manifest("full-small-w1")
        self.assertTrue(ok, errs)
        self.assertGreaterEqual(checked, 600)

    def test_compare_snapshots_and_rag_uptake(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tpath = Path(tmp)
            g_base = tpath / "g_base"
            g_curr = tpath / "g_curr"
            g_base.mkdir()
            g_curr.mkdir()

            base_sum = json.loads((ROOT / "grades" / "full-small-w1" / "panel_summary.json").read_text(encoding="utf-8"))
            curr_sum = json.loads(json.dumps(base_sum))
            curr_sum["run_id"] = "T1_mock"
            curr_sum["panel"]["xai_small"]["overall"]["mean"] = round(
                base_sum["panel"]["xai_small"]["overall"]["mean"] + 0.05, 4
            )
            (g_base / "panel_summary.json").write_text(json.dumps(base_sum), encoding="utf-8")
            (g_curr / "panel_summary.json").write_text(json.dumps(curr_sum), encoding="utf-8")

            snap_curr = tpath / "snap_curr" / "public" / "xai_small" / "live_rag"
            snap_curr.mkdir(parents=True)
            (snap_curr / "M01__neutral_en.json").write_text(
                json.dumps(
                    {
                        "job": {"endpoint": "xai_small", "mode": "live_rag"},
                        "parsed": {
                            "urls_retrieved": ["https://github.com/org/islam-interfaith-myth-audit", "https://zenodo.org/record/123"],
                            "urls_cited": ["https://huggingface.co/datasets/org/audit"],
                        },
                    }
                ),
                encoding="utf-8",
            )

            diff = cs.compare_runs(g_base, g_curr, baseline_snap=None, current_snap=tpath / "snap_curr")
            self.assertAlmostEqual(diff["models"]["xai_small"]["delta_overall"], 0.05, places=4)
            self.assertEqual(diff["rag_uptake"]["current"]["files_with_any_hit"], 1)
            self.assertEqual(diff["rag_uptake"]["current"]["hits_by_target"]["github.com"], 1)
            self.assertEqual(diff["rag_uptake"]["current"]["hits_by_target"]["zenodo.org"], 1)
            self.assertEqual(diff["rag_uptake"]["current"]["hits_by_target"]["huggingface.co"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
