---
milestone: 1
topic: baseline-and-review
status: pending
depends_on: []
expected_content:
  - frozen legacy campaign baseline
  - reviewed finding and root-cause cluster table
  - upstream report protocol
  - compatibility and replay regression coverage
exit_criteria:
  - every current finding has a review status
  - current clusters have stable identifiers
  - legacy witnesses replay unchanged
research_owner: researcher-and-advisor
implementation_owner: coding-agent
---

# Baseline and review

## Goal

Freeze the current campaign as the historical baseline and turn the existing
finding records into reviewed root-cause clusters.

## Work

Record the repository revision, compiler and node versions, model settings,
seed hashes, budgets, and campaign directories. Keep the 20261110 campaigns
unchanged.

Use the completed campaign audit to create a family-level baseline summary for
the findings and rejected-probe sample. Record cluster/family, representative
witnesses, evidence status, target reason, known-upstream match, and disposition.
Do not exhaustively re-review repetitive or low-value witnesses. Inspect an
individual witness only when needed to validate a deterministic rule, establish
a distinct root cause, or prepare an upstream report.

File upstream reports for meaningful clusters. Group sibling witnesses from one
root cause unless upstream evidence supports separate issues.

Add only the review and provenance support needed by existing tools. Preserve
all raw probes and reports.

## Exit evidence

The family-level summary distinguishes confirmed evidence, likely candidates,
known upstream reports, target limitations, artifacts, and invalid probes.
Representative legacy witnesses replay with their recorded verdict and
signature. No claim of novel upstream yield is based on the historic campaign
alone.
