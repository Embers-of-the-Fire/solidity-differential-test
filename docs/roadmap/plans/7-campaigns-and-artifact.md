---
milestone: 7
topic: campaigns-and-artifact
status: pending
depends_on:
  - 1-baseline-and-review
  - 6-evaluation-and-models
expected_content:
  - focused Solc/Solang cross-testing evidence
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

Use Milestone 6's focused cross-testing evaluation to select the final set of
cases and artifact scope. Any new campaign should answer a concrete question
about Solc/Solang behavior, use fresh findings directories, and freeze compiler,
node, oracle-profile, and execution metadata. A broad model or search-baseline
campaign is not required.

Review selected reportable clusters and prepare or file upstream reports when
the evidence warrants it and submission is authorized. There is no minimum
report count. Record submitted text, URLs, versions, replay evidence, and
disposition. A fix is outside the completion condition.

Re-run reduction and replay checks on final witnesses. Export reviewed
witnesses with cluster, profile, tool versions, campaign, and upstream-report
provenance. Model metadata is required only if a model-specific claim is made.

Update claims, evaluation, threats, and related work to point only to completed
artifacts. Include broad candidate results and strict compiler-defect
sensitivity results.

## Exit evidence

The project has a reproducible Solc/Solang evidence set, reviewed witnesses
with provenance, upstream dispositions where applicable, and a paper whose
claims match the evidence. Report the number of meaningful reports actually
achieved without a preset minimum.

## Historical campaign requirements

The former requirement for a full model/baseline matrix and a minimum of 15
upstream reports is superseded by the 2026-12-04 research-scope decision.
Retain the archived campaigns and report any achieved results, but do not make
these targets prerequisites for the current contribution.
