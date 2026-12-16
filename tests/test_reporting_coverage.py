import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import reporting_coverage as coverage

class CoverageTests(unittest.TestCase):
    def test_real_inventory(self):
        self.assertEqual(len(coverage.inspect(ROOT)),1)
    def test_bypass_rejected(self):
        for kind in ("new_spec","changed_history","missing_report","missing_execution"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp)
                for name in ("ops/assessments","ops/reporting","cases",".github/workflows"):
                    shutil.copytree(ROOT/name,root/name)
                policy=json.loads((root/coverage.POLICY).read_text())
                if kind=="new_spec":
                    (root/"ops/assessments/new.spec.json").write_text("{}")
                elif kind=="changed_history":
                    path=root/next(iter(policy["historical_replay_only"]))
                    path.write_text(path.read_text()+"\n")
                elif kind=="missing_report":
                    (root/policy["publication_paths"][0]["report"]).unlink()
                else:
                    path=root/coverage.WORKFLOW
                    path.write_text(path.read_text().replace("python3 toolkit/tools/autonomous_assurance_controller.py","python3 other.py",1))
                with self.assertRaises(ValueError):
                    coverage.inspect(root)
