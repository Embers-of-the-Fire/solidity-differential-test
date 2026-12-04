---
milestone: 5
topic: corpus-and-feedback
status: complete
depends_on:
  - 4-triage-and-preflight
expected_content:
  - valid, reachable probes for the Solc/Solang case study
  - useful stateful tests and reproducible minimized witnesses
  - archival separation for invalid probes and harness artifacts
exit_criteria:
  - known artifacts and invalid probes do not become normal parents
  - relevant stateful controls demonstrate that intended behavior is reached
  - invalid and harness-artifact probes do not become normal mutation parents
  - repeated or irrelevant tests do not dominate useful case generation
  - focused regressions and full non-slow agent checks pass
  - implementation evidence is recorded for milestone 6 evaluation
research_owner: researcher-and-advisor
implementation_owner: coding-agent
---
# Corpus and feedback

## Goal

Support the Solc/Solang cross-testing contribution by producing valid,
reachable, interpretable tests and preserving minimized, reproducible
witnesses. This milestone is engineering support, not a separate claim that
our search method outperforms alternatives.

## Work

Retain every probe and report in the archive, but give corpus entries an
explicit mutation-eligibility state. Keep known-semantic, target-limitation,
oracle-artifact, invalid, and execution-error cases available for analysis
with explicit reasons and dispositions. Exhausted target-limitation families
lose ordinary selection priority after sufficient evidence is collected.
Unresolved compatibility behavior remains eligible for useful investigation
under the broad-candidate policy in `../decisions.md`.

Evaluate novelty at the earliest divergence and reviewed semantic class before
downstream signature sets. Preserve the existing fingerprint for witness
identity and export.

Adjust parent energy and seed scheduling so terminal hypotheses and exhausted
families lose priority.

Gate LLM triage and reflection by novelty and decision relevance. Permit
batch-level reflection where it preserves the required hypothesis evidence.

## Exit evidence

Track implementation completion and empirical validation independently.
Milestone 5 remains partial until the work packages and regression checks below
are complete. Record its implementation checkpoint with exact commands and
outcomes. Milestone 6 evaluates whether those changes improve useful exploration
and reviewed yield under controlled budgets.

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
- The non-slow agent suite yielded **268 passed, 1 skipped, 6 deselected**.
  The skip was an empty seed-derived parameter set, and six slow tests were
  deselected. Formatting reported **64 files unchanged**. Linting reported
  **All checks passed**.
- The initial regression run exposed four tests depending on legacy reflection
  calls. The gate was narrowed to reference profile; the rerun passed. No
  campaign launched and no upstream contacted.

The recorded verification used the following commands.

```sh
uv run --package solidity-diff-agent pytest agent/tests/ -m 'not slow' -q -rs
uvx ruff format agent/src agent/tests
uvx ruff check oracle/src oracle/tests agent/src agent/tests
```

## Search-quality follow-up (2026-11-30)

The researcher reiterated the goal of fewer trivial or repetitive probes and
more useful test cases and results. The milestone status is partial because
the following code paths leave parts of its intended feedback behavior
unfinished.

- `agent/src/agent/corpus.py` classifies a divergent offspring whose class is
  already present as `divergent` and gives its parent another 1.0 energy.
  Novel offspring receive 2.0, and per-round decay multiplies energy by 0.95.
  Repeated divergences can therefore increase a parent's selection weight.
- Corpus novelty is checked within a seed using earliest signature or the
  broad assessment reason. Admission can fall back to a new combination of
  divergence kinds. These representations are heuristics for review grouping.
- `agent/src/agent/loop.py` triages each executed probe and reflects on
  reference-profile divergent candidates before the known-witness check that
  skips reduction. Existing gating therefore still spends feedback effort on
  repeated candidates.
- `agent/src/agent/generator.py` renders the last eight probes as names,
  seeds, verdicts, categories, and divergence kinds. The digest omits known
  family status, reason codes, and the diagnostic information still needed.
- Generation and mutation prompts require exactly one source contract. The
  contract-structure seed requests inheritance, interfaces, and libraries,
  and suggests same-arity overloads that conflict with arity-only dispatch.
  These prompt and seed inconsistencies require an audit against supported
  oracle entry points.

These are inspected code facts. Their contribution to campaign-level
repetition and useful-result yield remains a hypothesis for measurement.
For example, the full/0 crypto notebook contains both repeated digest
comparisons and a preimage-inspection follow-up that adds diagnostic evidence.
Each follow-up needs an evidence-based assessment of its information gain.

## Prior implementation sequence (retained for context)

Use the existing corpus, probe archive, notebooks, prompts, and review records.
The sequence below was authored on 2026-11-30. Its review-first execution
ordering is superseded by the 2026-12-04 priority correction above. Keep the
details as context; use the linked roadmap set for current work. Concrete
scheduling weights and the pilot budget need evidence from the corresponding
checks and measurements.

## Priority correction and execution roadmap (2026-12-04)

The researcher clarified that the immediate priority is producing more
meaningful probes, not extending analysis of already-produced outputs. The
earlier sequence remains useful for context, but its review-first ordering is
superseded for execution. Review only the evidence needed to formulate and test
generation changes; do not make exhaustive historical review a prerequisite.

The earlier optional sub-roadmap was deleted on 2026-12-04 after the researcher
decided it was unnecessary as a separate workstream. The required implementation
scope is listed below. Search-effectiveness claims are not part of this
milestone.

The required implementation scope is deliberately narrow:

1. Repair concrete prompt/seed contradictions and target-dispatch mismatches
   that cause invalid or misleading Solc/Solang probes.
2. Ensure stateful tests reach their intended entry points and include
   observable readback when state is part of the claim.
3. Preserve full original reports, versions, and minimized witness/replay
   provenance; do not let invalid probes or known harness artifacts enter the
   normal mutation corpus.
4. Add question-directed generation, semantic mutation, or repetition-aware
   scheduling only when a concrete failure mode blocks useful cross-testing.
   These are implementation techniques, not mandatory sub-contributions.
5. Run focused regressions and the normal agent/oracle checks. Record exact
   evidence and remaining limitations.

Do not implement an elaborate intent schema, model matrix, or scheduling
research solely to complete a roadmap checklist.

### 1. Establish useful and repetitive outcomes

Review representatives from the preliminary pilot with their original specs,
minimized specs, raw reports, and notebooks. Record which follow-ups establish
a distinct behavior, resolve an open question, or repeat established evidence.
Use the existing review records and stable references to the source probes.
Selective review of the historical campaign can supply controls.

A useful probe has a concrete semantic question, an expected solc/EVM
observation, and an execution or compile outcome that tests the question.
A useful diagnostic follow-up discriminates between plausible explanations
or establishes a previously untested boundary. Record the outcome and the
evidence supporting the interpretation.

Group families with supported behavior and review evidence. Earliest
signatures, broad reason labels, and changed function names can suggest
groupings. Retain uncertainty and inspect collisions where distinct mechanisms
share a signature or classification. Review a sample of down-prioritized cases
to check whether the grouping hides useful exploration.

### 2. Repair repetition rewards and scheduling

In `corpus.py`, give repeated offspring with exhausted questions a declining
selection contribution. Reward new behavior and verified diagnostic progress.
Revisit the kind-combination admission fallback and per-seed novelty scope
using the representative cases from step 1. In `seeds.py` and existing store
statistics, incorporate repeated-family outcomes alongside coverage and
hypothesis resolution. Retain an exploration path for unresolved cases.

Add focused regressions for repeated witnesses, diagnostic progress within
one family, cross-seed repetitions, and distinct defects sharing a broad
reason or signature. Verify selection behavior over a fixed sequence of
outcomes, including historical corpus entries lacking newer fields.

### 3. Make generation follow the evidence

Extend the existing prompt memory and notebook rendering with established
behavior, supported family/disposition references, unsuccessful attempts, and
the next unresolved question. For hypothesis-directed probes, record the
question, the observable that discriminates between explanations, and the
change from previous attempts. Keep exploratory probes available with an
explicit semantic question.

Audit seed hints and prompt constraints against the adapter's actual support.
Align inheritance, helper declarations, and distinct-arity overloads with one
selected deployment target and supported dispatch. Exercise state-dependent
scenarios such as storage-reference updates, array mutation followed by
readback, inherited dispatch over shared state, and rollback followed by a
getter. Include controls that demonstrate the intended dependency is reached.

### 4. Spend feedback on unresolved questions

Reuse established assessments when the current evidence supports their scope.
Decide whether a probe needs fresh triage or reflection using its intended
question, observed behavior, and family evidence. Reassess changed diagnostics
and unresolved mechanisms. Allow agreeing controls to resolve a hypothesis.
Batch sibling feedback when the evidence for each probe remains traceable.

Add regressions showing that exhausted repeats consume less feedback, changed
evidence still receives review, and relevant agreeing controls update the
notebook. A signature match alone supplies a lookup hint for this decision.

### 5. Record the implementation checkpoint

Retain enough per-probe information to reconstruct selection, novelty,
diagnostic progress, and feedback decisions through the existing archives and
usage counters. Define the measurement fields used by Milestone 6.

Run focused regression tests and the complete non-slow agent suite through UV.
Run affected on-chain controls through the flake devshell, including existing
legacy replay controls when their paths are affected. Run Ruff formatting and
lint checks and `git diff --check`. Record failed checks, skips, exact tool
versions, and pending runtime checks in `../session-status.md`.

## Implementation checkpoint (2026-12-04)

The narrowed implementation scope is complete. Empirical search quality remains
unmeasured. Exact commands, outcomes, tool versions, and limitations are recorded
in `../session-status.md` under the 2026-12-04 implementation checkpoint.

- Generation and mutation allow helper declarations around one concrete target,
  require callable name/arity entry points, and request semantic questions,
  expected EVM observations, setup controls, and state readback. Seed repairs
  cover overloads, inheritance, internal try/catch, legal casts, inaccessible
  fallback entry points, and logical storage observations.
- Getter preflight checks mapping/array index arity. Argument containers must be
  JSON arrays. Inheritance and rollback templates exercise an actual state
  change, with successful setup and explicit readback.
- Every outcome retains its original spec and full report. Invalid seeds and
  historical artifact/error entries lose selection eligibility. Reclassification
  also disables an existing parent. Original and minimized witness provenance
  continues through the existing finding and probe links.
- Repeated divergences decrease parent energy by 0.1. Novel classes retain the
  existing +2 contribution. Novelty uses earliest signature paired with
  assessment reason/code across seeds, and the downstream kind-combination
  fallback has been removed. Exact repeated evidence contributes to seed
  scheduling alongside coverage and terminal notebook state.
- Reference feedback reuse requires matching executable input and full report
  evidence apart from names and timing. Changed inputs, diagnostics, and versions
  receive fresh triage. Open hypotheses preserve reflection, including agreeing
  controls. Reviewed repeats without open questions skip reflection. Failed
  feedback remains retryable. Identical siblings use the same archived evidence
  lookup.
- Probe records retain feedback decisions and source-probe references, corpus
  disposition/eligibility, offspring classification, parent energy changes,
  feedback usage, and cumulative counters. Prompt memory includes assessment
  notes and archival references, and notebooks render recent evidence.
- Full verification yielded 311 agent tests passed with one empty-seed skip,
  and 79 oracle tests passed. The non-slow agent suite yielded 293 passed,
  one skipped, and 18 deselected. Twelve added on-chain cases verify storage
  references, array mutation, inheritance, rollback, and the changed templates.

Signature/reason/code pairs remain heuristic groupings and can collide or drift
between assessments. Exact feedback matching retains volatile runtime evidence,
so equivalent executions can still receive fresh feedback. These limits are
part of the Milestone 6 handoff. The existing selective pilot review supplies
the motivating digest-repeat, direct-preimage, and width-boundary cases in
`../sessions/pilot-probe-review-2026-12-04.md`.

## Evaluation handoff

Milestone 6 validates the tool and representative cross-toolchain findings
under the current contribution direction. A controlled before/after quality
pilot is optional; run it only if a search-improvement claim is retained.
Implementation completion and empirical search-quality claims remain separate.

A compact reproducer of a distinct defect or consequential compatibility gap
can be a strong result. Test usefulness depends on supported behavior,
diagnostic evidence, reproducibility, and upstream relevance. A change in
source length or step count alone establishes a change in test shape.
