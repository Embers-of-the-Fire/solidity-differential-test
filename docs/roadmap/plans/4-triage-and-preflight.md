---
milestone: 4
topic: triage-and-preflight
status: complete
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

## Implementation evidence (2026-11-29)

- Extended `agent/src/agent/triage.py` and the existing known-difference table.
  Reference triage records per-divergence reason labels, stable codes, and
  evidence notes. It uses typed observations, verifies dynamic indexed
  bytes/string topic hashes, scopes environment rules to direct-return entry
  points, and requires explicit runtime/compiler diagnostics for reentrancy,
  existential-deposit restrictions, and unsupported target constructs.
- Supplied assessments retain priority. Unresolved cases receive one LLM
  triage request with the complete specification, report, observations,
  versions, diagnostics, and partial rule results. Rules-only mode and LLM
  failures retain unresolved cases for offline review.
- Reference preflight reuses the existing solc AST machinery and hunt
  execution paths. It detects non-deployable targets, constructor argument
  mismatches, internal/private entry points, and same-arity overloads while
  resolving inheritance and overrides. Invalid probes reuse the existing
  probe artifact store with explicit reasons and zero oracle executions.
  Compiler failures continue through the oracle for asymmetry investigation.
- Shared reference policy reaches generation, mutation, triage, reflection,
  and reduction prompts. Reference mutations retain the parent profile.
  Broad metrics include target limitations and compatibility gaps. Strict
  metrics count compiler semantic defects. Automated counts are retained in
  `triage.candidate_metrics` alongside the oracle's human-assessment metrics.
- A four-case offline fixture pilot covers reentrancy, native balance
  restrictions, unsupported target constructs, and event topic rendering.
  Scripted LLM triage calls fall from four through the legacy path to zero
  through the reference path. Real on-chain tests confirm deterministic
  environment-value classification and event topic hash verification.
- Exact checks, versions, and the existing empty-seed test skip are recorded
  in `../session-status.md`. Validation establishes local regression behavior.
  Campaign-scale noise rates and report yield await the campaign milestone.
  Campaign launches, paid model calls, and upstream contacts totaled zero.
