import copy
import json
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import bind_monitored_execution as b
import registry_intake as intake
from validate_cases import validate

def read(path):
    return json.loads((ROOT / path).read_text())

CASE = read("cases/dtg/ceremony-held-transition-2026-11.json")
SPEC = read("ops/assessments/dtg-ceremony-held-transition.spec.json")
LEDGER = read("ops/assessments/dtg-ceremony-held-transition.ledger.json")
MANIFEST = read(b.MANIFEST_PATH)
AUTH = read(b.monitored.AUTH_PATH)

def inputs():
    return copy.deepcopy([CASE, SPEC, LEDGER, {
        "schema": "rahp-assurance-run-state/v1",
        "assessment_id": "synthetic-test-only",
        "correlation_key": SPEC["run"]["lineage_prefix"],
        "subject": SPEC["subject"], "source_pins": [SPEC["target"]],
        "terminal": True, "outcome": "INDETERMINATE", "reason_code": "evidence-required",
        "state": "TERMINAL_INDETERMINATE_EVIDENCE_REQUIRED",
        "evidence": [], "residuals": [{"id": "missing"}],
        "lineage": {"clean_room": True, "historical_inputs_used": False, "run": SPEC["run"]}
    }, MANIFEST, AUTH, [{"number": 132, "state": "open",
        "html_url": CASE["owners"]["current_active_issue"],
        "body": intake.render_body(MANIFEST["event"])}]])

class MonitoredExecutionTests(unittest.TestCase):
    def test_exact_binding(self):
        self.assertEqual(validate(CASE), [])
        receipt = b.create_binding(*inputs(), toolkit_revision=b.TOOLKIT_REVISION)
        self.assertEqual(receipt["result_outcome"], "INDETERMINATE")
        self.assertFalse(receipt["case_determination_imported"])

    def test_false_success_and_identity(self):
        for label in ("pass", "foreign", "direct", "withdrawn", "duplicate", "missing", "digest", "ledger", "residual"):
            a = inputs()
            if label == "pass": a[3]["outcome"] = "PASS"
            elif label == "foreign": a[1]["target"]["revision"] = "a"*40
            elif label == "direct": a[0]["owners"]["admission"] = "direct"
            elif label == "withdrawn": a[5]["admissions"][0]["status"] = "withdrawn"
            elif label == "duplicate": a[6].append({**a[6][0], "number": 133})
            elif label == "missing": a[6].clear()
            elif label == "digest": a[0]["source"]["source_evidence_sha256"] = "a"*64
            elif label == "ledger": a[2]["requirements"] = [{"id": "DTG-0003-R1"}]
            else: a[0]["residuals"].pop()
            with self.subTest(label=label), self.assertRaises(ValueError):
                b.create_binding(*a, toolkit_revision=b.TOOLKIT_REVISION)
