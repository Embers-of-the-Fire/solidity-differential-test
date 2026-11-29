---
milestone: 2
topic: reference-profile
status: complete
depends_on:
  - 1-baseline-and-review
expected_content:
  - named reference-behavior profile
  - explicit broad and strict candidate metrics
  - target-reason labels
  - profile schema and report documentation
exit_criteria:
  - profile decisions are documented
  - legacy and new profiles can coexist
  - profile behavior has regression tests
research_owner: researcher-and-advisor
implementation_owner: coding-agent
---

# Reference behavior profile

## Goal

Make standard Solidity and solc/EVM behavior the explicit reference for the
current Polkadot case study.

## Work

Introduce a named profile in the oracle specification or campaign
configuration. Propagate it through validation, execution, comparison,
signatures, reports, and campaign metadata.

Keep the legacy profile for existing witness replay. Use the reference profile
for new campaigns.

Represent documented target limitations as reportable candidate differences in
the broad metric. Attach a reason label so the strict compiler-defect metric
can exclude them during sensitivity analysis.

Document the behavior of checked arithmetic, ABI values, rollback, getter
state, events, raw storage, addresses, bytes, environment values, gas and
weight, reentrancy, and value transfers.

## Exit evidence

A reviewer can inspect a divergence and determine why it is a broad candidate,
a strict compiler defect, a target limitation, an artifact, or an invalid
probe.

## Implementation evidence

- `oracle/src/oracle/spec.py`: profile defaults to `legacy`; `reference` is an
  explicit opt-in. Assessment reasons are validated against the six labels in
  `docs/roadmap/decisions.md`.
- `oracle/src/oracle/runner.py`: reports preserve the original divergence
  payload/signature and attach a human assessment (or `unclassified`).
  `candidate_metrics` count divergence instances: broad =
  compiler-semantic-defect + documented-target-limitation +
  undocumented-compatibility-gap; strict = compiler-semantic-defect only.
- `oracle/README.md`: documents coexistence, interpretation and behavior
  boundaries. Assessment notes are retained verbatim.
- Regression tests: `oracle/tests/test_spec.py` checks legacy default, opt-in,
  validation and assessment preservation; `oracle/tests/test_profile.py`
  checks broad/strict counts and unclassified evidence.
- Validation: `uv run --package solidity-diff-oracle pytest oracle/tests/`
  passed (50 tests); `uvx ruff format oracle/src oracle/tests` completed;
  `uvx ruff check oracle/src/oracle oracle/tests` passed. The pytest run
  emitted only the third-party `websockets.legacy` deprecation warning.
- No campaign launched and no upstream contact made. Comparison outcomes and
  signatures remain unchanged; the profile provides evidence metadata only.
