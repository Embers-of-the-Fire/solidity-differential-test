---
milestone: 7
topic: campaigns-and-artifact
status: pending
depends_on:
  - 1-baseline-and-review
  - 6-evaluation-and-models
expected_content:
  - controlled campaign outputs
  - upstream report records
  - reviewed witness dataset
  - reduction and determinism results
  - paper and artifact updates
exit_criteria:
  - campaign results are reproducible
  - meaningful upstream reports are filed
  - final witnesses have review and provenance data
  - paper claims match completed evidence
research_owner: researcher-and-advisor
implementation_owner: coding-agent
---

# Campaigns and artifact

## Goal

Produce the final evidence package for the ISSTA submission.

## Work

Use Milestone 6's reviewed quality-pilot results to select the full baseline
and model campaign scope and budgets. Run those campaigns in fresh findings
directories with frozen metadata. Continue preparing report dossiers and
reviewing independent candidates while the quality pilot is pending.

Review all reportable clusters and file upstream reports. Count at least 15
meaningful reports as the planning target when the budget supports it. Record
submission URLs, issue text, versions, replay evidence, and current upstream
status. A fix is outside the required completion condition.

Re-run reduction, one-minimality, replay, and signature stability on final
witnesses. Export reviewed witnesses with cluster, profile, model, campaign,
compiler, node, and upstream-report provenance.

Update claims, evaluation, threats, and related work to point only to completed
artifacts. Include broad candidate results and strict compiler-defect
sensitivity results.

## Exit evidence

The project has a reproducible dataset, a complete campaign ledger, at least
the achieved number of meaningful upstream reports, and a paper whose claims
match the evidence.
