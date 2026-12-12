# -*- coding: utf-8 -*-
"""model_claims_check 回归：锚点必须触发、正面控制必须零误报（判据即资产）。"""
import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import model_claims_check as M


class AnchorRegression(unittest.TestCase):
    def test_sage_med_fires_all_three(self):
        got = sorted({f["judgment"] for f in M.audit(M.ANCHOR_SAGE_MED)})
        self.assertEqual(got, ["RIA-J-BENCHLEAK", "RIA-J-HEADLINE",
                               "RIA-J-LICENSE"])

    def test_radar_clean(self):
        self.assertEqual(M.audit(M.ANCHOR_RADAR), [])

    def test_vcc_decomposition_not_flagged(self):
        self.assertEqual(M.audit(M.ANCHOR_VCC), [])

    def test_non_headline_no_trigger(self):
        rec = {"id": "t", "product": "x", "release": {"claims_open": False},
               "claims": [{"text": "内部", "headline": False,
                           "public_benchmark_avg": {"n_benchmarks": 1,
                                                    "score": 1}}]}
        self.assertEqual(M.audit(rec), [])

    def test_license_only_fires_license(self):
        rec = {"id": "t2", "product": "y",
               "release": {"claims_open": True,
                           "weights_url": "http://x", "license": None},
               "evaluation": {"leakage_screening": {"declared": True}},
               "claims": [{"text": "开源", "headline": False}]}
        got = [f["judgment"] for f in M.audit(rec)]
        self.assertEqual(got, ["RIA-J-LICENSE"])

    def test_headline_threshold_boundary(self):
        # 衰减 50%（=阈值，非超过）不触发；51% 触发
        base = {"id": "t3", "product": "z",
                "release": {"claims_open": False},
                "evaluation": {"leakage_screening": {"declared": True}},
                "claims": [{"text": "均值领先", "headline": True,
                            "margin_ablation": {
                                "avg_margin": 4.0,
                                "ablations": [{"remove": "taskA",
                                               "margin": 4.0 * 0.5}],
                                "decomposition_declared_in_headline": False}}]}
        self.assertEqual([f["judgment"] for f in M.audit(base)], [])
        c = base["claims"][0]["margin_ablation"]["ablations"][0]["margin"]
        base["claims"][0]["margin_ablation"]["ablations"][0]["margin"] = c - 0.01
        self.assertIn("RIA-J-HEADLINE",
                      [f["judgment"] for f in M.audit(base)])


if __name__ == "__main__":
    unittest.main()
