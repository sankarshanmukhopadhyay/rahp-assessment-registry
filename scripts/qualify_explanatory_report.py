#!/usr/bin/env python3
"""Registry reporting gate: delegate the portable contract to pinned Toolkit.
No publication, determination import or independent review is authorized.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

REPORTING_REVISION = "fcf5cbe16809318b6f3375609bc307fa0c04e611"

def check(case, spec, result, binding):
    ids = spec["assurance_contract"]["required_evidence"]
    residuals = [r["id"] for r in case["residuals"] if r["status"] == "open"]
    if not ids or len(ids) != len(set(ids)) or len(residuals) != len(set(residuals)) or set(ids) != set(residuals):
        raise ValueError("authoritative finding inventory differs from open residuals")
    if (spec["subject"]["id"] != case["case_id"] or
        spec["target"] != {"repository":case["source"]["repository"],"revision":case["source"]["revision"]} or
        result["subject"] != spec["subject"] or result["source_pins"] != [spec["target"]] or
        result["correlation_key"] != spec["run"]["lineage_prefix"]):
        raise ValueError("case, specification and result identity mismatch")
    if (binding["case_id"] != case["case_id"] or binding["registry_case_url"] != case["owners"]["current_active_issue"] or
        binding["toolkit_assessment_id"] != result["assessment_id"] or binding["source_pins"] != result["source_pins"] or
        binding["result_outcome"] != result["outcome"] or binding["case_determination_imported"] is not False):
        raise ValueError("execution binding mismatch")
    return ids

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("case","spec","result","binding","report","toolkit","out"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    if subprocess.check_output(["git","-C",str(a.toolkit),"rev-parse","HEAD"],text=True).strip() != REPORTING_REVISION:
        raise ValueError("reporting Toolkit revision mismatch")
    case,spec,result,binding,report = [json.loads(getattr(a,k).read_text()) for k in ("case","spec","result","binding","report")]
    ids = check(case,spec,result,binding)
    sys.path.insert(0,str(a.toolkit.resolve() / "tools"))
    import explanatory_report as er
    if binding["result_sha256"] != er.digest(result):
        raise ValueError("binding result digest mismatch")
    rendered = er.render(report,result,ids)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(rendered,encoding="utf-8")
    print("PASS reporting contract; no assurance or publication authorization")

if __name__ == "__main__":
    main()
