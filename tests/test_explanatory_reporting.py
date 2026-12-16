import copy
import json
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from qualify_explanatory_report import check

def read(path):
    return json.loads((ROOT/path).read_text())
CASE = read("cases/dtg/ceremony-held-transition-2026-11.json")
SPEC = read("ops/assessments/dtg-ceremony-held-transition.spec.json")
REPORT = read("ops/assessments/dtg-ceremony-held-transition.report.json")

class ReportingGateTests(unittest.TestCase):
    def inputs(self):
        case,spec=copy.deepcopy([CASE,SPEC])
        result=dict(subject=spec["subject"],source_pins=[spec["target"]],correlation_key=spec["run"]["lineage_prefix"],assessment_id=REPORT["assessment_id"],outcome=REPORT["outcome"])
        binding=dict(case_id=case["case_id"],registry_case_url=case["owners"]["current_active_issue"],toolkit_assessment_id=result["assessment_id"],source_pins=result["source_pins"],result_outcome=result["outcome"],case_determination_imported=False)
        return case,spec,result,binding
    def test_scope_and_coverage(self):
        self.assertEqual(check(*self.inputs()),[row["id"] for row in REPORT["findings"]])
    def test_scope_substitution_and_omission(self):
        for kind in ("omit","duplicate","foreign_case","foreign_result","owner","import"):
            c,s,r,b=self.inputs()
            if kind=="omit": s["assurance_contract"]["required_evidence"].pop()
            elif kind=="duplicate": c["residuals"].append(c["residuals"][0])
            elif kind=="foreign_case": c["case_id"]="foreign"
            elif kind=="foreign_result": r["correlation_key"]="foreign"
            elif kind=="owner": b["registry_case_url"]="foreign"
            else: b["case_determination_imported"]=True
            with self.subTest(kind=kind),self.assertRaises(ValueError):
                check(c,s,r,b)
