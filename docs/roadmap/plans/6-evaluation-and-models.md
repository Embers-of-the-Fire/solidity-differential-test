---
milestone: 6
topic: evaluation-and-models
status: partial
depends_on:
  - 5-corpus-and-feedback
expected_content:
  - controlled before-and-after search-quality pilot
  - baseline configuration matrix
  - two- or three-model campaign matrix
  - cluster-level metrics
  - budget and failure accounting
  - pilot and full-run procedures
exit_criteria:
  - implementation accounting and comparison-profile corrections are verified
  - quality pilot has extractable metrics and reviewed representative evidence
  - repetition and diagnostic progress are evaluated under common budgets
  - model and baseline metadata are complete
  - full matrix uses common budgets and repeated runs
research_owner: researcher-and-advisor
implementation_owner: coding-agent
---

# Evaluation and model matrix

## Goal

Establish whether the search-quality work reduces repetitive exploration and
improves useful evidence and reviewed reportable yield under a common budget.
Use the results to plan controlled baseline and model comparisons.

## Work

Extend the evaluation harness to count probes, witnesses, clusters, broad
reportable candidates, strict compiler defects, target limitations, artifacts,
invalid probes, and errors separately.

Include full stabilized search, generation-only, programmatic mutation-only,
LLM mutation-only when affordable, no-reflection, and deterministic no-LLM
search.

Run up to three model configurations:

- DeepSeek-V4.1Flash
- Kimi-K3.1Pro
- ChatGPT-6.2Sol

Use identical seed corpora, prompts, compiler versions, node versions, oracle
budgets, and review protocols within comparable runs. Record endpoint class,
pricing, token use, failure behavior, and temperature.

Start with the quality pilot described below. Use its measurements to select
affordable budgets and repeats for the full baseline and model matrix.
Five repeats remain the planning target, subject to the researcher's budget.
Keep the historical-bug rediscovery matrix separate from latest-version search.

## Next evaluation sequence

### 1. Correct the common evaluation paths

Make new campaign profiles explicit across LLM and template generation and
mutation. Verify the oracle budget through batches, reduction, replay, and
failure paths. Record search, reduction, and review costs with actual stop
reasons. Validate the pending Polkadot dispatch fix before comparing
dispatch-sensitive probes.

Extend the existing review analysis where necessary to extract broad reviewed
compatibility clusters and strict compiler-defect clusters with their reason
and upstream disposition. Check how absent review evidence is represented.
Record reviewed denominators for precision and repetition estimates.

### 2. Freeze a quality-pilot protocol

Compare the pre-follow-up search policy with Milestone 5's revised search
policy on one verified model configuration. Apply common profile, dispatch,
and accounting corrections to both arms. Record exact revisions, any shared
patches, seed hashes, model routing, prices, versions, and prompt differences.
Use fresh output directories for every arm and repeat.

Define the question, included seed corpus, review sample, oracle budget,
repeat policy, LLM and USD ceilings, and stop conditions before launch.
Two or three repeats are the proposed pilot scale. Exact settings and paid-run
authorization remain pending. Review outcomes across both arms using the same
rubric and supported family groupings.

Measure the following outcomes.

- Distinct human-reviewed broad reportable clusters per 100 oracle executions
- Strict compiler-defect clusters per 100 oracle executions
- Repeated-family probe fraction, with its reviewed scope and denominator
- Follow-ups that resolve an explicit question, with evidence-linked outcomes
- Candidate precision and artifact, invalid-probe, and execution-error rates
- Actual oracle, reduction, review, LLM, token, USD, and wall-time costs
- Replay stability and whether stateful probes reach their intended dependency

Report automated novelty estimates and reviewed outcomes with their evidence
levels. Distinguish retained witnesses, reviewed clusters, and upstream
submissions in every summary.

### 3. Review the result and size the full campaign

Record all pilot repeats, including failures and early stops. Compare
repetition, diagnostic progress, and reviewed yield at common oracle budgets.
Inspect cases whose scheduling priority changed and a sample of rejected
probes. Report when the sample leaves a research question unresolved.

Use the measured result to choose the next action. Continue focused search
work when repetitive exploration persists or useful cases are suppressed.
Plan the full baseline and model matrix when the pilot supports its cost and
research value. Numerical improvement targets remain to be selected and
recorded before the authorized pilot.

## Exit evidence

The evaluation answers whether the proposed solution improves meaningful
upstream-report discovery and cost under a common budget.

Code-support is committed in `16be4af`. Reviewed compiler-defect cluster counts
and run-level budget/stop accounting are wired into evaluation output, and
baseline/pilot scaffolds are available under `agent/eval/`.

Commit `860affb` retains the preliminary pilot under
`findings/gpt-pilot-2026-11-29/`. All nine runs completed across full search,
no-reflection, and deterministic templates, with three repeats each. The
archive has 28 finding records, with human cluster review pending.

The 2026-11-30 inspection found actual oracle use of 51–88 executions against
50 configured per run. Template findings used the legacy profile, while
full-search and no-reflection findings used the reference profile. The next
controlled pilot needs aligned comparison profiles and effective common-budget
accounting. Review output also needs verification against both the agreed broad
compatibility and strict compiler-defect cluster outcomes.

The full model/baseline matrix remains pending. A new paid campaign requires
an agreed endpoint configuration, cost ceiling, corpus, arms, and run budgets.
See `../session-status.md` for the current evidence and next executable step.
