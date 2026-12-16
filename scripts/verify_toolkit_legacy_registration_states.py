#!/usr/bin/env python3
"""Independently verify live Toolkit workflow registration retirement.

Read-only registration evidence. This is not a test of all GitHub Issues
credentials, old-ref dispatch attempts, or universal Registry case ownership.
"""
from __future__ import annotations

import argparse
import json
import urllib.error
import urllib.request
from pathlib import Path

TOOLKIT = "sankarshanmukhopadhyay/rahp-toolkit"
API = "https://api.github.com/repos/" + TOOLKIT + "/actions/workflows"
from registry_monitored_intake import (
    CURRENT_WRITER_WORKFLOWS, RETIRED_WRITER_WORKFLOWS,
    MonitoredAdmissionError, verify_registration_exclusion,
)

REPLACEMENTS = (
    ".github/workflows/registry-observe-materiality.yml",
    ".github/workflows/registry-observe-instance.yml",
    ".github/workflows/dtg-assurance-reconcile.yml",
    ".github/workflows/dpip-lifecycle.yml",
    ".github/workflows/review-workers.yml",
)


class RegistrationError(ValueError):
    pass


def verify(fetch_inventory):
    """Verify observers and excluded writers against one complete inventory."""
    observed = []
    def capture(url):
        response = fetch_inventory(url)
        if isinstance(response, dict) and isinstance(response.get("workflows"), list):
            observed.extend(response["workflows"])
        return response
    try:
        retired = verify_registration_exclusion(capture)
    except MonitoredAdmissionError as exc:
        raise RegistrationError(str(exc)) from exc
    ids = [row.get("id") for row in observed if isinstance(row, dict)]
    if (len(ids) != len(observed) or any(type(i) is not int or i < 1 for i in ids)
            or len(set(ids)) != len(ids)):
        raise RegistrationError("invalid or repeated workflow registration identity")
    replacements = []
    for path in REPLACEMENTS:
        matches = [row for row in observed if row.get("path") == path]
        if len(matches) != 1 or matches[0].get("state") != "active":
            raise RegistrationError("observer/consumer missing, ambiguous or not active: " + path)
        replacements.append({"id": matches[0]["id"], "path": path, "state": "active"})
    return {
        "schema": "rahp-registry-independent-toolkit-registration-check/v1",
        "toolkit": TOOLKIT,
        "replacement_registrations": replacements,
        "retired_legacy_registrations": [row for row in retired if row["path"] in RETIRED_WRITER_WORKFLOWS],
        "absent_legacy_registrations": sorted(RETIRED_WRITER_WORKFLOWS - {row["path"] for row in retired}),
        "disabled_external_writer_registrations": [row for row in retired if row["path"] in CURRENT_WRITER_WORKFLOWS],
        "legacy_registration_retirement_verified": True,
        "historical_dispatch_denial_observed": False,
        "toolkit_external_case_publication_exclusive": False,
        "registry_cutover_authorized": False,
    }


def fetch(url, token=""):
    headers = {"Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28",
               "User-Agent": "rahp-registry-independent-workflow-retirement/1.0"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        raise RegistrationError("GitHub registration read failed with HTTP " + str(exc.code)) from None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    # GitHub's public workflow listing supports unauthenticated reads for
    # public Toolkit; a Registry-scoped token does not confer Toolkit rights.
    report = verify(fetch)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print("PASS verified disabled external writers, retired predecessors and active observers/consumers")
    print("No dispatch-denial or general case-owner cutover claim")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
