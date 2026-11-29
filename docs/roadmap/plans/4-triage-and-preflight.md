---
milestone: 4
topic: triage-and-preflight
status: pending
depends_on:
  - 2-reference-profile
  - 3-oracle-observations
expected_content:
  - deterministic reason classification
  - invalid-probe preflight checks
  - prompt alignment with the reference profile
  - candidate and strict-metric mapping
exit_criteria:
  - repeated invalid constructs are filtered before expensive exploration
  - known target behavior receives a stable reason label
  - unresolved cases reach LLM triage with complete context
research_owner: researcher-and-advisor
implementation_owner: coding-agent
---

# Triage and preflight

## Goal

Move repeatable classification out of expensive LLM calls and make every
remaining classification explainable.

## Work

Expand deterministic rules for environment values, gas and weight, address
representation, event topics, storage layouts, bytes rendering, reentrancy,
value transfers, and unsupported target constructs.

Add preflight validation for source forms that cannot exercise their intended
runtime behavior. Archive these probes with explicit reasons.

Pass the reference profile, target-reason labels, and relevant exclusions into
generation, mutation, triage, reflection, and reduction prompts.

Map target limitations into the broad reportable-candidate metric while
retaining the strict compiler-defect sensitivity metric.

## Exit evidence

A pilot demonstrates lower deterministic noise and fewer LLM calls spent on
already-understood differences.
