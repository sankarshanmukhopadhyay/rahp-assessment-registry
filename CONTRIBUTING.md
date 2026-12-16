# Contributing

Before proposing a case, check whether an existing case already owns the *same proposition, subject, source context and intended decision*. A new upstream commit or release is not by itself a new case.

Use a branch and pull request for changes to `cases/`, validation code, or governance. Include:
- exact source and assessment-context references;
- evidence class, freshness and unresolved limitations;
- proposed administrative disposition and distinct assurance outcome, if any;
- reason a new case is necessary, rather than updating an existing one;
- residual owner and reassessment trigger.

Run:

```sh
python3 scripts/validate_cases.py
python3 -m unittest discover -s tests -v
```

Do not alter upstream issue states, invent reviewer acceptance, or suppress unknown evidence to obtain a passing validator. Keep credentials and sensitive case data out of commits. Respect any active DCO, required review and protection controls. DCO sign-offs certify actual contributions; no contributor may certify another person's authorship without authorization.

## Substantive analysis publication

All new substantive findings, including source-only analysis, MUST explain finding/evidence status, practical meaning, risk and harm, mitigation, verification and accountable ownership/reassessment. Explicitly distinguish hypothetical from observed harm, and existing controls from proposed or verified mitigation. Source-only reviews must state that no controller result exists; never fabricate one. Review the substance before posting, including AI-assisted comments. For canonical runs, register the assessment in `ops/reporting/coverage.json`, use the pinned Toolkit contract and publish only the qualified JSON/Markdown pair. Historical replay exemptions are exact spec/ledger blob pins, not authority to republish analysis. Changes to exemptions require explicit review. Manual comments and source-only reviews remain human-governed; CI cannot prevent arbitrary GitHub writes.
