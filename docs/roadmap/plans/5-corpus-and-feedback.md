---
milestone: 5
topic: corpus-and-feedback
status: complete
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

## Implementation evidence (2026-11-29)

- Reused the append-only probe/artifact archive, content fingerprint, earliest
  divergence helper, triage assessments, hypothesis notebooks, and existing
  per-probe usage counters. No parallel archive or cost-tracking machinery was
  added.
- Corpus admission now records mutation eligibility and earliest signature /
  semantic class. Known findings and non-candidate, invalid, and execution-error
  outcomes do not become normal parents. Seed bootstrap entries remain eligible;
  pre-existing entries with no eligibility field remain selectable.
- Admission novelty prioritizes earliest signature and semantic class, retaining
  kind-combination fallback for unsigned legacy reports. Parent energy feedback
  uses this novelty test rather than kinds alone.
- Reference-profile reflection is gated to divergent bug candidates. Legacy
  reflection and legacy triage behavior remain unchanged. Existing probe usage
  counters continue to record feedback call/cost deltas.
- Checks: `uv run --package solidity-diff-agent pytest agent/tests/ -m 'not
  slow' -q -rs` -> **268 passed, 1 skipped, 6 deselected** (empty seed-derived
  parameter set; six slow tests deselected); `uvx ruff format agent/src
  agent/tests` -> **64 files unchanged**; `uvx ruff check oracle/src
  oracle/tests agent/src agent/tests` -> **All checks passed**.
- The initial regression run exposed four tests depending on legacy reflection
  calls. The gate was narrowed to reference profile; the rerun passed. No
  campaign launched and no upstream contacted.
