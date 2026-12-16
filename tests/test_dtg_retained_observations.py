"""Regression checks for retained observation accounting, not assurance execution."""
import copy
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = json.loads((ROOT / "ops/assessments/dtg-retained-observations-2026-12-16.json").read_text())
EXPECTED = ['35df95b7a575eb86f8e9','8f76ebd849eb091980d9','5e2675f941ffe51447d9','22588c0d19804af41ff1','10a3f0ceccc9dc37a738','535c621f10d3d2d711f6','3a5af28a84925f85ad65','07e9c849e7aa0b4435c0','c509167f6d45e4f16431','9f4f32eb42c417d8cda5','edfa97ca9c7699f5c57b']

def check(record):
    if record["assurance_determination"] != "not_assessed" or record["independent_review"] is not False or record["admission_authorized"] is not False:
        raise ValueError("unsupported assurance or admission")
    seen = []
    for epoch in record["epochs"]:
        ids = [row["event_id"] for row in epoch["observations"]]
        if ids != epoch["expected_event_ids"]:
            raise ValueError("epoch conservation failure")
        for row in epoch["observations"]:
            if row["case_admitted"] is not False or row["runtime_reproduced"] is not False or not row["classification_owner"] or not row["falsifier"]:
                raise ValueError("unsupported disposition")
        seen.extend(ids)
    if len(seen) != len(set(seen)) or set(seen) != set(EXPECTED):
        raise ValueError("missing or duplicate observation")

class RetainedObservationTests(unittest.TestCase):
    def test_exact_event_conservation(self):
        check(RECORD)

    def test_omission_duplication_and_false_success_rejected(self):
        for mutation in ("omit", "duplicate", "pass", "admit", "runtime", "owner"):
            record = copy.deepcopy(RECORD)
            rows = record["epochs"][0]["observations"]
            if mutation == "omit":
                rows.pop()
            elif mutation == "duplicate":
                rows.append(rows[0])
            elif mutation == "pass":
                record["assurance_determination"] = "PASS"
            elif mutation == "admit":
                rows[0]["case_admitted"] = True
            elif mutation == "runtime":
                rows[0]["runtime_reproduced"] = True
            else:
                rows[0]["classification_owner"] = ""
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                check(record)

    def test_active_lineage_is_not_admitted(self):
        rows = [row for epoch in RECORD["epochs"] for row in epoch["observations"]]
        row = next(row for row in rows if row["event_id"] == "c509167f6d45e4f16431")
        self.assertEqual(row["disposition"], "blocked_active_lineage")
        self.assertTrue(row["classification_owner"].endswith("/rahp-toolkit/issues/1239"))
        self.assertFalse(row["case_admitted"])
