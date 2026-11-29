---
milestone: 6
topic: evaluation-and-models
status: code-support-complete
depends_on:
  - 5-corpus-and-feedback
expected_content:
  - baseline configuration matrix
  - two- or three-model campaign matrix
  - cluster-level metrics
  - budget and failure accounting
  - pilot and full-run procedures
exit_criteria:
  - pilot runs complete with extractable metrics
  - model and baseline metadata are complete
  - full matrix uses common budgets and repeated runs
research_owner: researcher-and-advisor
implementation_owner: coding-agent
---

# Evaluation and model matrix

## Goal

Measure the proposed solution against controlled baselines and model
configurations.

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

Start with two or three repeats as a pilot. Run the five-repeat matrix after
the pilot is stable. Keep the historical-bug rediscovery matrix separate from
the latest-version search.

## Exit evidence

The evaluation answers whether the proposed solution improves meaningful
upstream-report discovery and cost under a common budget.

Code-support is complete: reviewed cluster metrics and run-level budget/stop
accounting are wired into evaluation output, and baseline/pilot scaffolds are
available under `agent/eval/`. Pilot and full-matrix exit evidence remain
pending researcher confirmation of endpoint, cost ceiling, corpus, arms, and
run budgets; no campaign has been launched.
