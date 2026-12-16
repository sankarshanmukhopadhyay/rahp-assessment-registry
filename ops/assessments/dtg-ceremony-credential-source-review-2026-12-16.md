# Ceremony and credential authority containment — source examination

Date: 2026-12-16. AI-assisted source review; maintainer acceptance of records is not independent runtime assurance.

## Registry #132 — held-transition authority

Source: [Trust Tasks Specification](https://github.com/trustoverip/dtgwg-trust-tasks-spec/blob/26597aabe1406b9ed8035ff264cc6eadef6149f8/spec/body.md), normative Verdicts and the Replies That Carry Them, rules 2–6. Seven-stage model is informative outside that normative subsection. Source-level classification: strengthened; assessment: not_assessed.

| Rule | Observed obligation | Counterexample to exercise |
|---|---|---|
| 2 | Verified approver decision is evidence, not verdict; policy evaluates again | Valid approval from wrong referral or named party; policy denies after approval; no effect |
| 3 | Bind held exchange and verified issuer; thread ID alone is insufficient | Two producers share threadId; wrong issuer or nested parent; evidence must not satisfy other hold |
| 4 | Unknown required supporting fact without absence rule yields indeterminate/unavailable, not deny | External dependency unavailable versus own store failure; explicit absence policy remains permissible |
| 5 | Hold outlives acceptance expiry; policy lifetime separate; abandoned document remains duplicate | Evidence after expiresAt but within policy hold; abandoned hold cannot restart on duplicate |
| 6 | Non-allow at pre-effect recheck stops task; report landed effects when cancelled | Authority revoked after first effect; second effect denied; partial effect list remains accurate |

Runtime evidence must identify an actual consumer, implementation revision, policy configuration and observed effects; the specification alone establishes none of these. Registry #132 owns this bounded proposition. Related historical Toolkit #690/#691/#826/#837 remain separate. No claim of globally atomic enactment.

## DTG Credentials — event c509167f6d45e4f16431

Source: [exact comparison](https://github.com/OpenVTC/dtg-credentials/compare/e7ce7975ad3a6214aa12a3aff128999644ca108a...027de44e3f9e3e3f3d6954deb93a8946a475910e). Reviewed src/authority.rs, src/delegation.rs, src/create.rs, src/lib.rs, src/statement.rs and tests/grant_bounds.rs at final revision. Source-level classification: strengthened for the named controls, not an aggregate release verdict.

| Control | Source change | Residual |
|---|---|---|
| Exact attenuation | Parent action/scope sets replace repeated list lookup; no wildcard interpretation | Verify wrong action and scope through receiver, including mutable models |
| Grant count | 256 entries at parse/validate and relevant constructors | 256/257, duplicate entries and cumulative chain cost |
| Entry length | 2048 bytes | 2048/2049 UTF-8 bytes, not character count |
| Credential bound | 1 MiB serialized credential, depth 64; check before selected clone/digest paths | At/over-limit proof-bearing, wide and nested values; transport allocation before parse |
| Authority freshness | No inference from size or subset validation | Actual consumer must verify signature, status and effective authority at action time |

Upstream tests are source evidence only, not independently executed. The new limits may reject previously accepted oversized credentials; assess migration and denial-of-service trade-offs. Toolkit #1239 is an open earlier dependency-classification record, not evidence of this proposition's runtime protection. Retain its ownership; Registry #77 must resolve scope/lineage before new case admission. No direct-intake bypass, no new specialist referral.

Reassessment triggers: relevant normative or implementation delta, new consumer evidence, or reviewed ownership decision. Both examinations preserve not_assessed and runtime_reproduced=false.
