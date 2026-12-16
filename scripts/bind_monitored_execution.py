"""Bound execution of the admitted ceremony pilot, not new publication authority."""
import argparse
import json
import os
import re
from pathlib import Path
from bind_registry_execution import digest
from bind_direct_execution import REGISTRY, TOOLKIT_REVISION, SHA, ISSUE
import registry_outbox as outbox
import registry_monitored_intake as monitored
import registry_intake as intake

SCHEMA = "rahp-registry-monitored-execution-binding/v1"
MANIFEST_PATH = "outbox/pending/dtg-ceremony-held-transition-2026-11-25.json"

class MonitoredBindingError(ValueError):
    pass

def create_binding(case, spec, ledger, result, manifest, authority, issues, *, toolkit_revision):
    if not all(isinstance(x, dict) for x in (case, spec, ledger, result)):
        raise MonitoredBindingError("case, spec, ledger and result must be objects")
    if toolkit_revision != TOOLKIT_REVISION:
        raise MonitoredBindingError("canonical Toolkit execution pin differs")
    case_id = case.get("case_id")
    source = case.get("source") or {}
    owners = case.get("owners") or {}
    if not isinstance(case_id, str) or not case_id or not isinstance(source, dict) or not isinstance(owners, dict):
        raise MonitoredBindingError("case identity or source missing")
    if owners.get("admission") != "monitored" or owners.get("handoff") != "not_applicable" or owners.get("historical_source_issue") is not None:
        raise MonitoredBindingError("monitored admission must not impersonate direct intake or transfer")
    event = outbox.require_event(manifest)
    if case_id != event["case_id"] or case.get("proposition") != event["proposition"]:
        raise MonitoredBindingError("case differs from approved proposition")
    for local, approved in (("repository", "source_repository"), ("revision", "source_revision"),
                            ("finding_id", "finding_id"), ("source_evidence_sha256", "source_evidence_sha256"),
                            ("toolkit_observation_revision", "toolkit_observation_revision")):
        if source.get(local) != event.get(approved):
            raise MonitoredBindingError("case source differs from approved monitored event")
    if owners.get("upstream") != event["responsible_owner"]:
        raise MonitoredBindingError("external owner mismatch")
    exact = {key: event[key] for key in (
        "assessment_key", "case_id", "source_repository", "source_revision",
        "toolkit_observation_revision", "finding_id", "source_evidence_sha256",
        "source_routing_key", "historical_lineage")}
    exact.update(status="approved", manifest_path=MANIFEST_PATH,
                 manifest_sha256=monitored.canonical_digest(manifest))
    if authority != {"schema": "rahp-registry-monitored-intake-authority/v1", "admissions": [exact]}:
        raise MonitoredBindingError("exact approved pilot authority required")
    decision = outbox.owner_for(event, issues)
    if decision["action"] != "existing-owner" or decision.get("url") != owners.get("current_active_issue"):
        raise MonitoredBindingError("authoritative Registry owner differs")
    owner_url = owners.get("current_active_issue")
    if not isinstance(owner_url, str) or not ISSUE.fullmatch(owner_url):
        raise MonitoredBindingError("Registry administrative owner URL absent or foreign")
    if (owners.get("registry") != REGISTRY or
            owners.get("execution") != "sankarshanmukhopadhyay/rahp-toolkit"):
        raise MonitoredBindingError("case owner and engine authority conflict")
    pin = {"repository": source.get("repository"), "revision": source.get("revision")}
    if not isinstance(pin["repository"], str) or not isinstance(pin["revision"], str) or not SHA.fullmatch(pin["revision"]):
        raise MonitoredBindingError("case source pin missing")
    if spec.get("target") != pin or (spec.get("subject") or {}).get("id") != case_id:
        raise MonitoredBindingError("canonical execution target/subject differs from Registry case")
    open_ids = {x.get("id") for x in case.get("residuals", []) if isinstance(x, dict) and x.get("status") == "open"}
    required = (spec.get("assurance_contract") or {}).get("required_evidence")
    if not isinstance(required, list) or len(required) != len(set(required)) or set(required) != open_ids or not required:
        raise MonitoredBindingError("open residuals and required evidence do not match")
    if ledger != {"requirements": []}:
        raise MonitoredBindingError("no independently verified target-native evidence has been admitted")
    if case.get("assessment", {}).get("determination") != "not_assessed" or case.get("referrals"):
        raise MonitoredBindingError("unverified case cannot import determination or specialist referral")
    if (result.get("schema") != "rahp-assurance-run-state/v1"
            or result.get("subject") != spec["subject"]
            or result.get("source_pins") != [pin]
            or result.get("correlation_key") != (spec.get("run") or {}).get("lineage_prefix")):
        raise MonitoredBindingError("canonical result source/subject/execution correlation mismatch")
    if (result.get("terminal") is not True or result.get("outcome") != "INDETERMINATE"
            or result.get("reason_code") != "evidence-required"
            or result.get("state") != "TERMINAL_INDETERMINATE_EVIDENCE_REQUIRED"
            or result.get("evidence") or not result.get("residuals")):
        raise MonitoredBindingError("unsupported assurance elevation or contradictory result")
    lineage = result.get("lineage") or {}
    if not isinstance(lineage, dict) or lineage.get("clean_room") is not True or (
            lineage.get("historical_inputs_used") is not False or lineage.get("run") != spec.get("run")):
        raise MonitoredBindingError("canonical clean-room run lineage absent")
    aid = result.get("assessment_id")
    if not isinstance(aid, str) or not aid:
        raise MonitoredBindingError("canonical assessment identity absent")
    scope = {
        "case_id": case_id, "registry_case_url": owner_url,
        "source_finding_id": source["finding_id"], "source_pins": [pin],
        "toolkit_revision": toolkit_revision,
        "toolkit_assessment_id": aid, "toolkit_correlation_key": result["correlation_key"],
        "historical_toolkit_issue_number": None,
        "monitored_manifest_sha256": exact["manifest_sha256"],
        "source_evidence_sha256": event["source_evidence_sha256"],
        "toolkit_observation_revision": event["toolkit_observation_revision"],
    }
    return {
        "schema": SCHEMA, "binding_key": "rahp-execution:" + digest(scope)[:32], **scope,
        "result_sha256": digest(result), "result_outcome": "INDETERMINATE",
        "result_reason_code": "evidence-required",
        "case_determination_imported": False,
        "external_specialist_authenticated": False,
        "delivery_acknowledged": False,
        "controller_cutover_qualified": False,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("case", "spec", "ledger", "result", "out"):
        ap.add_argument("--" + name, type=Path, required=True)
    ap.add_argument("--toolkit-revision", required=True)
    args = ap.parse_args()
    data = [json.loads(getattr(args, name).read_text()) for name in ("case", "spec", "ledger", "result")]
    manifest = json.loads(Path(MANIFEST_PATH).read_text())
    authority = json.loads(Path(monitored.AUTH_PATH).read_text())
    token = os.environ["REGISTRY_READ_TOKEN"]
    issues = intake.read_all(token)
    receipt = create_binding(*data, manifest, authority, issues, toolkit_revision=args.toolkit_revision)
    args.out.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print("Bound", receipt["binding_key"], "INDETERMINATE / evidence-required; no assurance import")

if __name__ == "__main__":
    main()
