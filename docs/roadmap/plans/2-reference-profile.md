---
milestone: 2
topic: reference-profile
status: pending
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
