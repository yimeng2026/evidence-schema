#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Standard-library test suite for tools/evidence_check.py."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, ".."))
TOOL_DIR = os.path.join(REPO_ROOT, "tools")
sys.path.insert(0, TOOL_DIR)

import evidence_check as ec  # noqa: E402


class CanonicalJsonTests(unittest.TestCase):
    def test_key_order_and_whitespace(self):
        self.assertEqual(ec.canonical_json({"b": 1, "a": [1, 2]}), '{"a":[1,2],"b":1}')

    def test_numbers(self):
        self.assertEqual(ec.canonical_json(1.0), "1")
        self.assertEqual(ec.canonical_json(0.1), "0.1")
        self.assertEqual(ec.canonical_json(1e21), "1e+21")
        self.assertEqual(ec.canonical_json(1e-7), "1e-7")

    def test_non_finite_rejected(self):
        with self.assertRaises(ec.EvidenceError):
            ec.canonical_json(float("nan"))


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.validator = ec.SchemaValidator(os.path.join(REPO_ROOT, "schemas"))

    def test_selftest_passes(self):
        self.assertEqual(ec.selftest(self.validator), 0)

    def test_examples_valid(self):
        example_dir = os.path.join(REPO_ROOT, "examples")
        for name in sorted(os.listdir(example_dir)):
            if not name.endswith(".evidence.json"):
                continue
            data = ec.load_json(os.path.join(example_dir, name))
            self.assertEqual(
                ec.validate_evidence_record(data, self.validator, example_dir), [],
                "example %s should validate" % name,
            )

    def test_level_gate_rejects_missing_receipt(self):
        record = ec._base_record("machine_checked")
        record["attestation"]["kind"] = "none"
        self.assertTrue(ec.validate_evidence_record(record, self.validator, "."))

    def test_external_requires_independence(self):
        record = ec._base_record("externally_validated")
        record["attestation"]["kind"] = "external_attestation"
        record["externalValidation"] = {
            "id": "EV-1", "independent": False, "kind": "peer_review", "party": "Self",
            "reference": "https://example.org", "at": "2026-01-02T00:00:00Z",
            "scopeNote": "covers", "independenceNote": "none",
        }
        self.assertTrue(ec.validate_evidence_record(record, self.validator, "."))

    def test_mock_cannot_claim_machine_checked(self):
        record = ec._base_record("machine_checked")
        record["synthetic"] = True
        record["attestation"]["kind"] = "external_attestation"
        errors = ec.validate_evidence_record(record, self.validator, ".")
        self.assertTrue(errors)


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.validator = ec.SchemaValidator(os.path.join(REPO_ROOT, "schemas"))

    def _snapshot(self):
        payload = {"answer": 42}
        return {
            "$schema": "https://github.com/yimeng2026/evidence-schema/blob/main/schemas/evidence-snapshot.schema.json",
            "schemaVersion": ec.SCHEMA_VERSION,
            "snapshotType": "evidence_snapshot",
            "id": "ST-SNAP-1",
            "source": "test",
            "generatedAt": "2026-01-01T00:00:00Z",
            "payloadSha256": ec.sha256_hex(ec.canonical_json(payload).encode()),
            "canonicalization": "JCS",
            "note": "unit test snapshot",
            "records": [{
                "id": "R-1", "path": "a.txt", "sha256": ec.sha256_hex(b"a"),
                "bytes": 1, "mediaType": "text/plain",
            }],
            "payload": payload,
        }

    def test_valid_snapshot(self):
        snapshot = self._snapshot()
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "a.txt"), "wb") as handle:
                handle.write(b"a")
            self.assertEqual(ec.validate_snapshot(snapshot, self.validator, tmp), [])

    def test_tampered_payload(self):
        snapshot = self._snapshot()
        snapshot["payload"]["answer"] = 43
        errors = ec.validate_snapshot(snapshot, self.validator, ".", verify_files=False)
        self.assertTrue(any(item["keyword"] == "sha256" for item in errors))


class UpstreamTests(unittest.TestCase):
    def test_valid_table(self):
        text = "\n".join([
            "| 项目 | 许可证 | 固定提交 | 实际读取 | 采用方式与边界 |",
            "|---|---|---|---|---|",
            "| [demo](https://github.com/example/demo) | MIT | 0123456789abcdef | README | 只采用格式定义，不复制实现。 |",
        ])
        self.assertEqual(ec.validate_upstream_markdown(text), [])

    def test_bad_license_and_commit(self):
        text = "\n".join([
            "| 项目 | 许可证 | 固定提交 | 实际读取 | 采用方式与边界 |",
            "|---|---|---|---|---|",
            "| demo | Proprietary | latest | README | 只采用格式定义，不复制实现。 |",
        ])
        errors = ec.validate_upstream_markdown(text)
        self.assertTrue(any(item["keyword"] == "spdx" for item in errors))
        self.assertTrue(any(item["keyword"] == "commit" for item in errors))


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.validator = ec.SchemaValidator(os.path.join(REPO_ROOT, "schemas"))

    def _text(self):
        return "\n".join([
            "-- ╔══════════════════════════════════════════════════════════════╗",
            "-- ║ 千界花园策略块 — example_theorem",
            "-- ║ 问题：prove one plus one equals two",
            "-- ║ 策略：use norm_num after unfolding",
            "-- ║ 引理需求：Nat.add_comm",
            "-- ║ 策略需求：norm_num, simp",
            "-- ║ 置信度：★★★★☆ (0.8)",
            "-- ║ 数值验证：decide true",
            "-- ║ 已知结果：Peano arithmetic",
            "-- ║ PFE PIPELINE：unit-check",
            "-- ╚══════════════════════════════════════════════════════════════╝",
        ])

    def test_valid_block(self):
        self.assertEqual(ec.validate_policy_text(self._text(), self.validator, "Example.lean"), [])

    def test_missing_element(self):
        broken = self._text().replace("-- ║ 数值验证：decide true\n", "")
        self.assertTrue(ec.validate_policy_text(broken, self.validator, "Broken.lean"))


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.validator = ec.SchemaValidator(os.path.join(REPO_ROOT, "schemas"))

    def _review(self):
        return {
            "$schema": "https://github.com/yimeng2026/evidence-schema/blob/main/schemas/six-dimension-review.schema.json",
            "schemaVersion": ec.SCHEMA_VERSION,
            "reviewId": "RV-1",
            "subject": "fixture",
            "reviewer": "test",
            "at": "2026-01-01T00:00:00Z",
            "dimensions": {
                name: {
                    "score": 3,
                    "strengths": ["traceable fragment"],
                    "gaps": ["not reproduced"],
                    "evidenceRefs": ["SRC-1"],
                }
                for name in ec.DIMENSIONS
            },
            "overall": {"verdict": "minor_revision", "summary": "fixture review with evidence"},
        }

    def test_valid(self):
        self.assertEqual(ec.validate_review(self._review(), self.validator), [])

    def test_accept_requires_scores(self):
        review = self._review()
        review["overall"]["verdict"] = "accept"
        review["dimensions"]["mathematics"]["score"] = 2
        self.assertTrue(ec.validate_review(review, self.validator))


class MappingTests(unittest.TestCase):
    def test_mapping_covers_five_formats(self):
        validator = ec.SchemaValidator(os.path.join(REPO_ROOT, "schemas"))
        data = ec.load_json(os.path.join(REPO_ROOT, "mappings", "formats.json"))
        self.assertEqual(ec.validate_mapping(data, validator), [])


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, os.path.join(TOOL_DIR, "evidence_check.py"), *args],
            cwd=REPO_ROOT, capture_output=True, text=True,
        )

    def test_check_examples(self):
        result = self.run_cli("check", "examples/01-lean-machine-checked.evidence.json")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_selftest_exit_code(self):
        result = self.run_cli("selftest")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_json_output(self):
        result = self.run_cli("--json", "check", "examples/02-roszman1-erratum.evidence.json")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["passed"], 1)


if __name__ == "__main__":
    unittest.main()
