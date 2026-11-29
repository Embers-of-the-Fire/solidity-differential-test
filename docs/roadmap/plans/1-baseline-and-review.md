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

Review the 30 findings and the rejected-probe sample. Track probe ID, finding
ID, cluster, earliest signature, replay stability, minimality, expected EVM
behavior, Solang behavior, target reason, upstream match, report status, and
dataset status.

File upstream reports for meaningful clusters. Group sibling witnesses from one
root cause unless upstream evidence supports separate issues.

Add only the review and provenance support needed by existing tools. Preserve
all raw probes and reports.

## Exit evidence

The review table gives a defensible count of meaningful clusters. Every legacy
witness replays with its recorded verdict and signature.
