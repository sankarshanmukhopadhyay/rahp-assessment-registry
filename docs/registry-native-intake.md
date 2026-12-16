# Manual registry-native intake pilot

The [Registry intake pilot](../.github/workflows/registry-intake-pilot.yml) executes the normal `registry_intake.py` consumer from the **registry repository**, using GitHub's native repository-scoped Actions token with Issues-write permission. It does not need a Toolkit-to-registry PAT.

The workflow also performs a **no-write dry-run automatically on main when its workflow, intake script or pinned manifest changes**. Only a manual dispatch with `apply=true` can request write mode. Its initial manifest is intentionally restricted to one already reviewed, transferred finding: [the RAHP #1203 → registry #4 pilot](../intake/manifests/network-answer-pilot.json). Both dry-run and explicit apply must return `existing-owner` for issue #4; a create action fails the workflow. It cannot mint a second assurance result or mutate Toolkit issues.

1. Open Actions → **Registry intake pilot (manual)** → Run workflow.
2. Leave `apply=false` for the first dry-run. Inspect the job summary and receipt artifact.
3. If desired, run `apply=true` to test authenticated write-mode reconciliation **without an expected write**. It must still detect registry #4 and return `existing-owner`.
4. If either run fails, inspect the source/ownership error and do not enable wider intake.

The workflow does **not** monitor external repositories on a schedule; it does not create DPIP or Interop Lab examinations and does not implement the RAHP controller. Future broader manifests require reviewed conversion and acceptance criteria; the demonstrated pilot does not justify forwarding arbitrary Toolkit events or updating the current DPIP return-token destination.

All source pins and assessment claims remain bounded to existing registry case evidence; a GitHub workflow success is not RAHP assurance PASS.

### Transient Actions inventory drift

The Toolkit writer-quiescence reader attempts at most three complete inventory scans when pagination totals change or a page is incomplete. Each retry starts from the first status and page; no partial rows are reused. Malformed data, an observed writer in a discarded scan, or exhausted retries remain blocking. A complete scan with active writers also blocks admission. The observation does not establish a cross-repository lock, and all existing source, registration, owner and immediate pre-publication checks remain required.

The controlled outbox workflow names both the qualification receipt and publication acknowledgment by GitHub run attempt. The publish job downloads only the preflight for its own attempt, never the identically named receipt of an earlier failed attempt. If qualification did not execute in that attempt, publication fails without downloading a prior receipt. Re-run all jobs (or dispatch a new run) to obtain a fresh qualification; do not retry the publication job alone. Live source and writer-exclusion checks remain mandatory before a new case is created.
