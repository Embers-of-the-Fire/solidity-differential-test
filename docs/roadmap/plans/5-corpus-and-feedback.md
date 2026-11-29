---
milestone: 5
topic: corpus-and-feedback
status: pending
depends_on:
  - 4-triage-and-preflight
expected_content:
  - archival versus mutation eligibility
  - earliest-class novelty
  - root-cause-aware parent energy
  - reflection and triage gating
  - feedback cost counters
exit_criteria:
  - known artifacts and invalid probes do not become normal parents
  - repeated families lose selection priority
  - feedback calls focus on novel or decision-relevant probes
research_owner: researcher-and-advisor
implementation_owner: coding-agent
---

# Corpus and feedback

## Goal

Increase useful exploration per oracle and LLM budget.

## Work

Retain every probe and report in the archive, but give corpus entries an
explicit mutation-eligibility state. Keep known-semantic, target-limitation,
oracle-artifact, invalid, and execution-error cases available for analysis
without using them as ordinary parents.

Evaluate novelty at the earliest divergence and reviewed semantic class before
downstream signature sets. Preserve the existing fingerprint for witness
identity and export.

Adjust parent energy and seed scheduling so terminal hypotheses and exhausted
families lose priority.

Gate LLM triage and reflection by novelty and decision relevance. Permit
batch-level reflection where it preserves the required hypothesis evidence.

## Exit evidence

The stabilized loop uses more of its oracle budget for exploration and
produces fewer repeated witnesses per model call.
