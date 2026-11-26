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
    LEGACY = {  # the five 1.0.0 entries must stay in place, untouched in size
        "garden-ecosystem-five-level": 6,
        "frontier-breakthrough-evidence-tier": 9,
        "observer-method-gardener-six-dimension": 10,
        "garden-widgets-sha256-snapshot": 8,
        "pfe-eight-element-policy-block": 8,
    }
    LOW_FIDELITY = ("bloombloomgarden-law-package", "toe-sylva-proof-status")

    def setUp(self):
        self.validator = ec.SchemaValidator(os.path.join(REPO_ROOT, "schemas"))
        self.data = ec.load_json(os.path.join(REPO_ROOT, "mappings", "formats.json"))

    def _entry(self, data, format_id):
        return next(item for item in data["formats"] if item["id"] == format_id)

    def test_mapping_covers_all_known_formats(self):
        self.assertEqual(self.data["schemaVersion"], "2.0.0")
        self.assertEqual(ec.validate_mapping(self.data, self.validator), [])
        ids = sorted(item["id"] for item in self.data["formats"])
        self.assertEqual(ids, sorted(ec.FORMAT_IDS))
        self.assertEqual(len(ids), 7)

    def test_legacy_entries_unchanged(self):
        for format_id, rows in self.LEGACY.items():
            entry = self._entry(self.data, format_id)
            self.assertEqual(len(entry["mappings"]), rows, format_id)
            self.assertNotIn("hardBoundaries", entry)
            self.assertNotIn("unmapped", {m["target"]["kind"] for m in entry["mappings"]})

    def test_low_fidelity_formats_declare_boundaries(self):
        for format_id in self.LOW_FIDELITY:
            entry = self._entry(self.data, format_id)
            self.assertTrue(entry["hardBoundaries"], format_id)
            self.assertTrue(entry["metadataGaps"], format_id)
            unmapped = [m for m in entry["mappings"] if m["target"]["kind"] == "unmapped"]
            self.assertTrue(unmapped, format_id)
            self.assertTrue(all(m["fidelity"] == "orthogonal" for m in unmapped), format_id)
        self.assertTrue(all(len(entry["commit"]) == 40 for entry in self.data["formats"]))

    def _mutate(self, format_id, native_contains, **changes):
        bad = json.loads(json.dumps(self.data))
        hits = 0
        for mapping in self._entry(bad, format_id)["mappings"]:
            if native_contains in mapping["native"]:
                mapping["target"].update(changes.get("target", {}))
                if "fidelity" in changes:
                    mapping["fidelity"] = changes["fidelity"]
                hits += 1
        self.assertTrue(hits, "no row matched %r" % native_contains)
        return bad

    def test_forbidden_upgrade_rejected(self):
        bad = self._mutate("bloombloomgarden-law-package", "DOMAIN_VALIDATED",
                           target={"value": "externally_validated"})
        self.assertTrue(ec.validate_mapping(bad, self.validator))

    def test_clean_health_never_becomes_machine_checked(self):
        bad = self._mutate("toe-sylva-proof-status", "health: clean",
                           target={"kind": "evidence_level", "value": "machine_checked"}, fidelity="approximate")
        self.assertTrue(ec.validate_mapping(bad, self.validator))

    def test_exact_level_requires_identical_names(self):
        bad = self._mutate("toe-sylva-proof-status", "CONJECTURE", fidelity="exact")
        self.assertTrue(ec.validate_mapping(bad, self.validator))

    def test_unmapped_requires_orthogonal(self):
        bad = self._mutate("toe-sylva-proof-status", "C 理论兼容", fidelity="partial")
        self.assertTrue(ec.validate_mapping(bad, self.validator))

    def test_validation_level_never_maps_to_scale(self):
        bad = self._mutate("bloombloomgarden-law-package", "validations[].level",
                           target={"kind": "evidence_level", "value": "executed"}, fidelity="approximate")
        self.assertTrue(ec.validate_mapping(bad, self.validator))

    def test_missing_format_breaks_coverage(self):
        bad = json.loads(json.dumps(self.data))
        bad["formats"] = bad["formats"][1:]
        self.assertTrue(ec.validate_mapping(bad, self.validator))

    def test_schema_is_open_ended(self):
        schema, base = self.validator.load_schema("format-mapping.schema.json")
        one = json.loads(json.dumps(self.data))
        one["formats"] = one["formats"][:1]
        self.assertEqual(self.validator.validate(one, schema, base, schema), [])
        self.assertNotIn("enum", schema["properties"]["formats"]["items"]["properties"]["id"])
        self.assertNotIn("maxItems", schema["properties"]["formats"])
        self.assertNotIn("const", schema["properties"]["mappingId"])

    def test_schema_rejects_legacy_version(self):
        schema, base = self.validator.load_schema("format-mapping.schema.json")
        legacy = json.loads(json.dumps(self.data))
        legacy["schemaVersion"] = "1.0.0"
        self.assertTrue(self.validator.validate(legacy, schema, base, schema))


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, os.path.join(TOOL_DIR, "evidence_check.py"), *args],
            cwd=REPO_ROOT, capture_output=True, text=True,
        )

    def test_check_examples(self):
        result = self.run_cli("check", "examples/01-lean-machine-checked.evidence.json")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_map_lists_low_fidelity_formats(self):
        for needle, format_id in (("bloombloomgarden", "bloombloomgarden-law-package"),
                                  ("toe-sylva", "toe-sylva-proof-status")):
            result = self.run_cli("map", needle)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn(format_id, result.stdout)
            self.assertIn("hard boundary:", result.stdout)
            self.assertIn("metadata gap:", result.stdout)
            self.assertIn("unmapped", result.stdout)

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
