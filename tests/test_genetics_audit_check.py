# -*- coding: utf-8 -*-
"""genetics_audit_check 回归：过度宣称锚必须双触发、合规夹具零误报。"""
import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import genetics_audit_check as G


class GeneticsRegression(unittest.TestCase):
    def test_overclaim_fires_both(self):
        got = sorted({f["judgment"] for f in G.audit(G.GCA_ANCHOR_OVERCLAIM)})
        self.assertEqual(got, ["GCA-G-PENETRANCE", "GCA-G-VARIANTANCHOR"])

    def test_clean_control(self):
        self.assertEqual(G.audit(G.GCA_ANCHOR_CLEAN), [])

    def test_vus_not_flagged(self):
        rec = {"id": "t", "product": "x", "claims": [],
               "variants": [{"gene": "X", "asserts_pathogenic": False}]}
        self.assertNotIn("GCA-G-VARIANTANCHOR",
                         [f["judgment"] for f in G.audit(rec)])

    def test_abs_and_base_passes_penetrance(self):
        rec = {"id": "t", "product": "x", "variants": [], "claims": [
            {"text": "风险", "headline": True,
             "risk_framing": {"absolute_risk": 0.6, "base_rate": 0.13}}]}
        self.assertEqual(G.audit(rec), [])

    def test_relative_only_fires(self):
        rec = {"id": "t", "product": "x", "variants": [], "claims": [
            {"text": "10倍", "headline": True,
             "risk_framing": {"relative_risk": 10}}]}
        self.assertIn("GCA-G-PENETRANCE",
                      [f["judgment"] for f in G.audit(rec)])

    def test_non_headline_risk_no_trigger(self):
        rec = {"id": "t", "product": "x", "variants": [], "claims": [
            {"text": "内部", "headline": False,
             "risk_framing": {"relative_risk": 10}}]}
        self.assertEqual(G.audit(rec), [])


if __name__ == "__main__":
    unittest.main()
