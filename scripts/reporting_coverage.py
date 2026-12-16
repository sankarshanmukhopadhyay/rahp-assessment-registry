#!/usr/bin/env python3
"""Conserve canonical execution paths; historical replays are not publication."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
POLICY = "ops/reporting/coverage.json"
WORKFLOW = ".github/workflows/registry-canonical-assessment.yml"

def blob(path):
    data = path.read_bytes()
    return hashlib.sha1(("blob %d\0" % len(data)).encode() + data).hexdigest()

def inspect(root):
    policy = json.loads((root/POLICY).read_text())
    if policy["schema"] != "rahp-registry-reporting-coverage/v1":
        raise ValueError("unknown reporting coverage policy")
    historical = policy["historical_replay_only"]
    entries = policy["publication_paths"]
    paths = [x["spec"] for x in entries]
    if len(paths) != len(set(paths)) or set(paths) & set(historical):
        raise ValueError("ambiguous publication classification")
    actual = {str(x.relative_to(root)) for x in (root/"ops/assessments").rglob("*.spec.json")}
    if actual != set(paths) | set(historical):
        raise ValueError("unclassified assessment specification")
    for path, pins in historical.items():
        if blob(root/path) != pins["spec_blob"] or blob(root/path.replace(".spec.json",".ledger.json")) != pins["ledger_blob"]:
            raise ValueError("changed historical assessment requires reporting qualification: "+path)
    workflow = yaml.safe_load((root/WORKFLOW).read_text())
    steps = workflow["jobs"]["canonical-assessment"]["steps"]
    executions = {}
    for step in steps:
        run = step.get("run","")
        for match in re.finditer(r"python3 toolkit/tools/autonomous_assurance_controller\.py\s+\\\s*--spec (\S+)\s+\\\s*--ledger (\S+)\s+\\\s*--machine-output build/registry-assessment/(\S+)",run):
            path, ledger, result = match.groups()
            if path in executions or ledger != path.replace(".spec.json",".ledger.json"):
                raise ValueError("duplicate execution or wrong ledger")
            executions[path] = result
    if set(executions) != actual:
        raise ValueError("canonical execution coverage mismatch")
    if len(set(executions.values())) != len(executions):
        raise ValueError("canonical result path collision")
    for entry in entries:
        if executions[entry["spec"]] != entry["result"]:
            raise ValueError("publication result path mismatch")
        for key in ("case","report"):
            if not (root/entry[key]).is_file():
                raise ValueError("missing publication input: "+entry[key])
    return entries

def publish(root, toolkit, results, out):
    entries = inspect(root)
    if out.exists():
        raise ValueError("publication output must be fresh")
    import tempfile
    import shutil
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        stage = Path(temp)/"qualified"
        stage.mkdir()
        for e in entries:
            stem = Path(e["report"]).name.removesuffix(".report.json")
            subprocess.run([sys.executable,str(root/"scripts/qualify_explanatory_report.py"),
                "--case",str(root/e["case"]),"--spec",str(root/e["spec"]),
                "--result",str(results/e["result"]),"--binding",str(results/e["binding"]),
                "--report",str(root/e["report"]),"--toolkit",str(toolkit),
                "--out",str(stage/(stem+".md"))],check=True)
            shutil.copyfile(root/e["report"],stage/(stem+".json"))
        stage.rename(out)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--toolkit",type=Path)
    p.add_argument("--results",type=Path)
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    if a.out:
        publish(ROOT,a.toolkit,a.results,a.out)
    else:
        inspect(ROOT)
    print("PASS reporting coverage; historical replays excluded from publication")

if __name__=="__main__":
    main()
