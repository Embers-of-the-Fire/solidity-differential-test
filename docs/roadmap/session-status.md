# Research session status

## Last checkpoint

Implementation checkpoint 2026-12-04 against `9bf1963`. The user requested
implementation of `plans/5-corpus-and-feedback.md`. Milestone 5's narrowed
tool-quality scope is complete. Milestone 6 retains empirical validation and
review of representative reproducible findings.

### Implemented behavior

- Generation and mutation now support helper contracts/interfaces/internal
  libraries with one concrete deployment target and distinct-arity dispatch.
  Seed corrections remove internal try/catch and missing-function fallback
  suggestions, use legal cast chains, and require logical storage readback.
  Argument containers must be arrays, and reference preflight checks public
  mapping/array getter arity.
- Prompts request a semantic question, expected EVM behavior, and a
  discriminating observable in source comments. Stateful guidance covers
  setup, mutation, inherited dispatch, and rollback readback. Inheritance
  templates now change the initial value. Revert templates establish nonzero
  state, attempt a different write before reverting, and read the state again.
- Every probe retains its original full spec and report, including agreement
  and execution errors. Existing original-probe links, versions, minimized
  specs/reports, and minimality evidence remain available for replay.
  Invalid seed entries and historical artifact/error entries cannot become
  normal parents. New disqualifying evidence disables an existing parent.
- Repeated divergences contribute −0.1 parent energy, matching the existing
  invalid/duplicate decrement. Novel classes retain +2, floor 0.1 and
  per-round decay 0.95. Earliest signature and assessment reason/code form a
  campaign-wide novelty pair. Downstream kind combinations no longer supply
  an independent admission path. Seed scheduling counts exact repeated
  evidence alongside probe counts and existing terminal-hypothesis weighting.
- Reference triage reuses a successful assessment only when executable input,
  versions, diagnostics, and full report evidence match apart from names and
  timing. Changed evidence receives fresh review. Reviewed repeats with no
  open hypothesis skip reflection. Agreeing generated and mutated controls can
  resolve open hypotheses, and failed feedback remains retryable. Sibling
  processing archives each assessment before the next sibling's lookup.
- New probe fields `feedback_key`, `feedback`, and `corpus_decision` retain
  assessment-reuse references, reflection decisions, corpus identity and
  eligibility, offspring classification, and parent energy changes. Generated
  probe usage includes feedback. Mutation probes retain feedback usage deltas
  and cumulative counters, and round summaries retain total usage. Seed stats
  add `repeated_evidence`. These fields support Milestone 6 accounting.
- Generation memory includes assessment codes/notes and archive/disposition
  references. Notebook rendering includes recent evidence and unresolved
  next-probe instructions.

### Evidence and limitations

The selective historical review in
`sessions/pilot-probe-review-2026-12-04.md` supplies the motivating examples.
This implementation also inspected the original specs/reports for full/0
probes `bf8a35b9f1504165a3fba7a1760dbe75`,
`3e95a8682412418980fede9f978b093f`,
`739cd7f9902e4e08b83d3c4f72965669`, and
`617a58af202646869d78dccda68b1626`, their crypto notebook, and minimized
finding `b78e8fd3eb0a3505`. Paths resolve under
`findings/gpt-pilot-2026-11-29/full/0/`.

The initial finding and p0 repeat the digest discrepancy, with p0 adding
input/repeat confirmation. The minimized finding preserves a single event
discrepancy while its original probe retains getter corroboration.
The preimage follow-up exposes new byte-level evidence despite sharing the
earliest event signature. The uint16 probe changes packed-encoding behavior
and leaves an additional preimage question in its historical notebook.
The existing December 4 control review subsequently localizes the tested
uint16 behavior to documented target encoding. These cases motivate preserving
changed diagnostic evidence and using signatures only as grouping hints.

Novelty pairs remain heuristics. Distinct mechanisms can share a signature
and assessment code, and equivalent mechanisms can receive different codes.
The tests preserve distinctions when either component changes. Automatic
grouping does not establish reviewed root causes. Exact feedback reuse retains
volatile report evidence, including transaction and block data, so semantically
equivalent fresh executions can still receive review. Open hypotheses retain
feedback even for matching evidence. Scheduling constants have deterministic
regression coverage, and campaign-level usefulness remains unmeasured.
Historical probes without archived agreement/error reports cannot acquire
missing evidence retroactively.

The 12 new on-chain controls passed. Eight cover storage-reference updates,
array update/pop, inherited shared-state dispatch, and rollback under both
reference and legacy profiles. Four exercise the changed deterministic
inheritance and require/revert/assert templates. Each asserts committed-call
status and concrete getter results on both chains. The full agent suite also
runs the existing legacy smoke and reference reduction/replay controls.
Runtime checks for the changed scope are complete.

### Verification

The following commands ran from the repository root.

```sh
uv run --package solidity-diff-agent pytest agent/tests/ -m 'not slow' -q -rs
nix develop --command uv run --package solidity-diff-agent \
  pytest agent/tests/ -q -rs
nix develop --command uv run --package solidity-diff-oracle \
  pytest oracle/tests/ -q -rs
uvx ruff format agent/src agent/tests
uvx ruff format --check agent/src agent/tests
uvx ruff check oracle/src oracle/tests agent/src agent/tests
git diff --check
```

- Non-slow agent checks yielded **293 passed, 1 skipped, 18 deselected**.

- Full agent checks yielded **311 passed, 1 skipped**.

- Full oracle checks yielded **79 passed**.

- The skip is `agent/tests/test_seeds_derived.py:27`, an empty parameter set.
  The deselected tests are the 18 slow on-chain cases.

- Ruff formatting reported **66 files already formatted**. Lint and whitespace
  checks passed. All 10 seed JSON files parsed and matched two-space formatting
  with Unicode preserved.

- mdformat formatting and checks passed for the two roadmap files, agent
  README, and both changed prompt templates. YAML front matter was retained
  while formatting Markdown bodies. The command was
  `nix-shell -p mdformat --run 'python3 /tmp/opencode/m5-format-markdown.py'`.
  The temporary script invokes `mdformat --number` and `mdformat --check --number`
  on each body.

- Markdown lint passed with zero issues for both roadmap files under defaults.
  The README and prompt templates passed with scoped exclusions for MD013
  line lengths, MD041 first-line headings, and MD060 table-column style.
  These accommodate existing long code/tables and direct instruction templates.
  The exact commands were as follows.

  ```sh
  nix-shell -p markdownlint-cli2 --run \
    'markdownlint-cli2 \
      docs/roadmap/plans/5-corpus-and-feedback.md \
      docs/roadmap/session-status.md'
  nix-shell -p markdownlint-cli2 --run \
    'markdownlint-cli2 --config /tmp/opencode/m5-markdownlint.json \
      agent/README.md \
      agent/src/agent/prompts/generate.md \
      agent/src/agent/prompts/mutate.md'
  ```

- Initial focused regressions yielded 109 passed and three failures involving
  pass classification, cross-seed unsigned fallback, and notebook fixture
  persistence. Those failures were fixed. An intermediate full agent run
  yielded 298 passed, one skipped, and one failure in the old pre-reflection
  counter expectation. That regression now verifies post-feedback counters.
  Initial Ruff lint found an extra blank line in the new control imports,
  which was corrected. Initial default Markdown lint reported 32 issues across
  four files. Prompt code examples were fenced to preserve their syntax during
  formatting, long roadmap commands were wrapped, and README/template lint
  received the scoped exclusions above. The initial JSON-format comparison
  expected ASCII escapes and failed on existing Unicode seed text. The final
  check preserves Unicode and passes.

- Pytest emitted the existing `websockets.legacy` deprecation warning. Nix
  warned about the dirty working tree. Concurrent initial devshell evaluations
  reported an ignored SQLite evaluation-cache busy error, then both entered
  the shell and executed their suites.

- Verified versions are UV 0.12.5, Ruff 0.17.6, pytest 9.1.1,
  eth-utils 5.3.1, web3 7.16.0, substrate-interface 1.8.1,
  solc 0.8.33+commit.64118f21.Linux.g++, Solang 0.3.5,
  anvil 1.7.1-dev, and substrate-contracts-node 0.42.0-f209befc88c.
  Temporary Markdown tooling uses Nix-provided mdformat 1.0.0 and
  markdownlint-cli2 0.24.2 with markdownlint 0.42.2.

The next implementation-dependent work is Milestone 6's oracle validation and
representative reviewed findings. The roadmap's related-work review remains
pending. This checkpoint records implementation and regression evidence.
Search-effectiveness claims await empirical evaluation.

## Historical alignment checkpoint

Roadmap alignment checkpoint 2026-12-04T07:15Z against `721b755`. The
researcher confirmed the primary direction is cross-testing Solc and Solang in
the current EVM/Polkadot case study. The roadmap no longer requires search
method comparisons, a model matrix, a quality pilot, or a minimum report count.
Milestone 5 now covers only concrete tool-quality needs; elaborate
probe-intent and scheduling designs are optional/deferred. Milestone 6 focuses
on oracle validation and representative, reviewed, minimized, replayable
findings. Milestone 7 focuses on the reproducible evidence set and paper.

**Next executable step:** conduct a focused related-work review of Solidity
compiler testing and cross-backend Solc/Solang testing to establish the precise
novelty gap. Then implement only the tool changes needed to make selected
cross-toolchain cases valid, interpretable, and reproducible. The literature
search to date is preliminary and is not sufficient to claim novelty.

The researcher directed deletion of the optional meaningful-probe-generation
sub-roadmap. Its deferred proposals are not active work; the minimum required
tool-quality scope remains in `plans/5-corpus-and-feedback.md`.

The roadmap revision modified `decisions.md`, `plan.md`, Milestones 5–7, and
this handoff. After deletion, the affected Markdown was formatted and linted;
lint reported zero issues, and `git diff --check` passed. No code or campaign
was changed in this revision.

Historical roadmap checkpoint 2026-12-04T04:35Z against `721b755`. The researcher
requested a probe review and authorized further evidence gathering. A
selective report is in `sessions/pilot-probe-review-2026-12-04.md`, with
fresh controls in `findings/review-controls-20261204/`. Crypto preimage and
uint16 controls establish documented target encoding differences. A two-step
shift replay reproduces the mismatch and exposes the step-index restriction in
strict reduction. Blockhash compile controls reproduce the target rejection with
both uint64 and uint256 arguments. An overload replay passes with current
dispatch and a former-encoding control reproduces the archived mismatch.
The dispatch suite passed 15 tests with the existing websockets warning.
These are agent reviews, not human-reviewed cluster counts or submissions.
The researcher clarified that the project priority is producing meaningful
outputs, not extended post-hoc analysis. A temporary optional sub-roadmap was
created and then deleted at the researcher's direction. Its still-relevant
minimum tool-quality scope is now in `plans/5-corpus-and-feedback.md`.
Review-control outputs remain under `findings/review-controls-20261204/`.

Historical research-direction checkpoint 2026-12-04T07:11Z against `721b755`. The
researcher confirmed the intended contribution is the narrower Solc/Solang
cross-testing setting. Search-method superiority, broad model/baseline
comparisons, and a 15-report minimum are not requirements. The roadmap now
defines focused oracle validation and representative, reviewed, minimized,
replayable findings as the evaluation. Milestone 5 is narrowed to concrete
tool-quality blockers; the elaborate probe-intent and scheduling packages are
optional/deferred. A focused related-work review is still needed before making
a novelty claim. Working-tree edits cover `decisions.md`, `plan.md`, and
Milestones 5–7. The earlier probe review and controls remain preserved at their
listed paths. Formatting/lint checks
for that revision passed; the current alignment checkpoint further narrows
Milestone 5 and replaces stale Milestone 6 and 7 requirements.

## Historical handoff and pilot evidence

The following entries preserve earlier notes for provenance. Their
next-action recommendations and project-direction statements are superseded
by the latest checkpoint above.

Status review at 2026-12-04T04:02:12Z against revision `721b755` found a
clean working tree. That revision committed the dispatch changes and test
described as working-tree changes below. Their runtime verification remains
unconfirmed. The archived pilot's `runs.csv` still records nine completed runs
and budget overruns. No new implementation or experiment was undertaken in
this status review. The next executable step remains Milestone 5 representative
pilot review.

Updated at 2026-11-30T05:22:45Z against repository revision `860affb`.
The researcher authorized milestone and handoff edits to put the project back
on track toward fewer repetitive, low-value probes and more useful results.
The roadmap now resumes Milestone 5 search-quality implementation, followed by
Milestone 6's controlled quality pilot and evidence-based campaign planning.
The active plan is recorded below with executable steps and completion evidence.

Working-tree changes include `decisions.md`, `plan.md`, Milestone 5–7 notes,
and this handoff. Existing code changes are
`oracle/src/oracle/chains/polkadot.py` and untracked
`oracle/tests/test_polkadot_dispatch.py`. Their dispatch fix has been inspected.
Runtime verification remains pending.

## Current objective

Continue the Solidity differential-testing project toward the ISSTA 2027
submission, using the roadmap files here as the shared plan and handoff.
Prioritize evidence that the search produces fewer repetitive or trivial
probes and more diagnostically useful, reproducible, reportable results.
The current request authorizes documentation updates. The next implementation
task is defined below. Paid-run settings and numerical experimental targets
remain open operational choices.

## Project decisions and plan

- Read `decisions.md` for the researcher's answers and current target policy.
- Read `plan.md` for the overall stabilization direction.
- Read `plans/1-baseline-and-review.md` through
  `plans/7-campaigns-and-artifact.md` for proposed milestones.
- The current backend is Polkadot. Standard Solidity and solc/EVM provide the
  comparison reference.
- The proposed models are user preferences whose actual identifiers and
  availability require verification before campaigns.

## Evidence at the preceding review

The review examined `findings/20261110-main-full-r1/`. It found 506 probe
records, 30 finding records, 15 findings retained by automated screening, and
one promoted rejected probe. Human-reviewed root-cause decisions were pending
at that review. Recheck the repository before repeating these counts as the
current state.

## Completed work

- Research direction and stabilization milestone plans exist under
  `docs/roadmap/`.
- The project-local primary research agent is `.opencode/agents/research.md`.
- On 2026-11-29, the researcher directed that the roadmap and handoff be moved
  from `docs/agents/stablize/` to `docs/roadmap/`, and that the agent prompt be
  updated to use the new location.
- The researcher reports prior inspection found most campaign candidates
  unpromising (packing/unpacking or arithmetic), with
  `f1b5ee465b0f5583` potentially distinctive. A dossier confirms that its
  minimized case is a simple `this.f(x)` external self-call, not an overload
  or inheritance case. This remains a candidate, not a confirmed defect.
- A read-only independent audit found approximately four strict compiler-defect
  clusters (signed division/modulo overflow, shift semantics, ABI encoding,
  and compile-time override/overload resolution), one likely event-payload
  clobber defect cluster that screening rejected, two target-limitation
  clusters, two oracle-artifact clusters, and one invalid workload. The audit
  also decoded the self-call failures as pallet-contracts
  `ReentranceDenied`; this makes `f1b5ee465b0f5583` a compatibility/target-
  limitation witness rather than a confirmed Solang dispatch defect.
- The previous handoff stated that `opencode debug agents` discovered the
  research agent; behavioral verification in a fresh session remains pending.

## Active milestone and next action

Milestones 2–4 are complete with committed evidence (`fd09eea`, `c5f0317`,
`fe659e8`). Milestone 5 is partial, with committed infrastructure (`50a3940`)
and reopened search-quality work. Milestone 6 is partial, with committed
evaluation support (`16be4af`), preliminary pilot evidence, and pending
accounting/profile corrections and quality evaluation. Milestone 1 still needs
its concise family-level baseline summary. Milestone 7 remains pending.

The preceding handoff was stale about pilot execution. Commit `860affb` contains
`agent/eval/gpt_pilot.json` and completed results under
`findings/gpt-pilot-2026-11-29/`. Direct inspection of `runs.csv`, per-run records,
the generator, and the evaluation loop establishes the following.

- All nine runs completed with status `ok`. The arms are full search,
  no-reflection, and deterministic templates, each with three repeats.
- Each run configured 50 oracle executions and 100 LLM calls. Actual oracle
  use was 51–88 executions. All stopped with `oracle_budget`, with overruns
  of 1–38 executions. `HuntLoop.hunt` checks the policy between rounds, after
  a round may have executed a batch and reduced several witnesses.
- The archive contains 28 finding records across the nine runs. Every row has
  zero reviewed clusters. There are no pilot `review/decisions.jsonl` or
  `review/screening.jsonl` files. Human-reviewed yield remains unmeasured.
- `template_generator.py` omits the spec profile, which defaults to `legacy`.
  All 11 retained template finding specs omit it, and their reports record
  `legacy`. All nine full-search and eight no-reflection finding specs record
  `reference`. This confounds the template comparison with oracle semantics
  and requires explicit profile alignment in a new controlled pilot.
- Saved model metadata records `gpt-6.2-sol` for main and light stages through
  a relay, temperature 1.0, 4096 maximum tokens, and configured input/cached/
  output prices of USD 2.0/0.1/10.0 per million tokens. Availability, model
  identity, and billed pricing have not been independently verified here.
- Pilot metadata freezes seed hashes and records solc 0.8.33, Solang 0.3.5,
  anvil 1.7.1-dev, and substrate-contracts-node 0.42.0. Generation-only and
  both mutation-only baselines have not been exercised in this pilot.

### Next executable step

Begin Milestone 5 step 1 with representative original/minimized pilot specs,
raw reports, and notebook evidence. Record useful diagnostic progress and
exhausted repetitions using existing review records. The crypto preimage
follow-ups in `full/0/hypotheses/crypto-builtins.json` provide one starting
case. Pair them with repeated digest witnesses and an uncertain case requiring
more evidence.

Use these cases to drive focused regressions and repair repetition rewards
and scheduling in `corpus.py`, `seeds.py`, and existing store statistics.
Then extend prompt memory, hypothesis-directed generation, and feedback
gating through the normal hunt paths. See
`plans/5-corpus-and-feedback.md` for the ordered work packages.

The inspected code gives repeated divergent offspring positive parent energy,
performs feedback before its known-witness reduction check, and renders only
eight recent probe headlines for generation. Prompt and seed constraints also
conflict over inheritance and arity-only dispatch. Their campaign-level effect
on repetition and useful-result yield remains to be measured.

Family grouping needs supported behavioral evidence. Signatures and broad
reason labels can collide across distinct mechanisms. Preserve useful
diagnostic follow-ups, including agreeing controls, while giving exhausted
repeats declining priority. Compact minimized witnesses can be strong results.

### Implementation and evaluation checkpoints

1. Complete Milestone 5's search changes and regressions. Record exact UV/Nix
   commands, Ruff checks, runtime controls, and legacy-path verification where
   affected. Track implementation completion independently of empirical gains.
2. Complete Milestone 6's shared comparison corrections. Make campaign profiles
   explicit, enforce effective oracle budgets through batches and reduction,
   validate dispatch, and support broad/strict reviewed cluster metrics.
3. Freeze a one-model quality-pilot protocol comparing the pre-follow-up and
   revised search policies with identical shared harness corrections. Record
   corpus hashes, versions, changed prompts, budgets, repeats, cost ceiling,
   review rubric, and stop conditions before launch.
4. Evaluate reviewed cluster yield, repeated-family rate, diagnostic progress,
   candidate precision, invalid/artifact rates, and actual cost. Inspect a
   sample of down-prioritized cases. Use the evidence to choose further search
   work or full-campaign scope.

Milestone 5 implementation and Milestone 6 accounting/review corrections can
proceed concurrently where file ownership and technical dependencies permit.
Representative review, the historical family summary, and report preparation
can proceed alongside them.

Implementation inspection also found that `review_analysis.py` counts only
`confirmed_solang_bug` as confirmed, and `evaluate.py` exposes that count as
`reviewed_clusters`. Check that the review output supports both the agreed
broad compatibility-cluster outcome and strict compiler-defect outcome when
review records are added.

Exact scheduling weights will follow focused regression evidence. Pilot
budgets, repeats, numerical improvement targets, and a total USD ceiling remain
to be agreed before a paid run. Existing model metadata provides a starting
configuration for verification. Campaign and upstream-submission authorization
must be recovered from the current conversation when execution is requested.

### Milestone 5 implementation evidence (2026-11-29)

- Reused existing probe/report archives, earliest-signature identity,
  reference triage assessments, notebook feedback, and usage/cost counters.
  `corpus.jsonl` now distinguishes archival records from mutation-eligible
  parents, stores earliest signature and semantic class, and excludes known
  findings, non-candidates, invalid probes, and execution errors from ordinary
  parent selection. Seed bootstrap entries and legacy corpus entries lacking
  the new field remain eligible.
- Earliest-signature/semantic-class novelty drives admission and offspring
  energy classification, with divergence-kind fallback for unsigned legacy
  reports. Reference-profile reflection is gated to divergent bug candidates;
  legacy reflection and triage behavior remain unchanged. Probe records retain
  existing per-probe LLM usage counters.
- Checks from repository root:
  - The focused suite yielded **42 passed**.

    ```sh
    uv run --package solidity-diff-agent pytest \
      agent/tests/test_corpus.py agent/tests/test_loop.py \
      agent/tests/test_reflect.py agent/tests/test_triage.py -q
    ```

  - `uv run --package solidity-diff-agent pytest agent/tests/ -m 'not slow' -q -rs`
    -> **268 passed, 1 skipped, 6 deselected**. Skip:
    `agent/tests/test_seeds_derived.py:27` (empty parameter set); six slow tests
    were deselected.

  - `uvx ruff format agent/src agent/tests` -> **64 files unchanged**.

  - `uvx ruff check oracle/src oracle/tests agent/src agent/tests` ->
    **All checks passed**.
- Pytest emitted the existing `websockets.legacy` deprecation warning. No
  campaign launched, paid model calls, or upstream contacts.

### Milestone 4 implementation evidence (2026-11-29)

- The requested plan exists as `plans/4-triage-and-preflight.md`. Reused the
  existing triage entry point and rule table, structural validation, solc AST
  parser, execution paths, retained probe artifacts, and category-driven
  reduction. Oracle source and comparison logic retain their existing behavior.
- Reference-profile triage adds per-divergence reason labels, stable codes,
  and evidence notes. Rules cover direct-return environment values,
  gas/weight models, typed address/bytes representations, verified indexed
  bytes/string topic hashes, diagnostic storage layouts, explicit
  `ReentranceDenied`, native existential-deposit diagnostics, and explicit
  unsupported-Polkadot compiler diagnostics. Unrelated source markers and
  genuine event argument differences remain unresolved for review.
- Supplied assessments take precedence. Remaining cases reach the LLM with
  the full spec/report, raw and typed observations, compiler/node versions,
  diagnostics, and partial deterministic assessments. Rules-only mode and
  LLM failures preserve unclassified candidates. Reasons and automated
  divergence-instance metrics persist under `report.triage` and in probe
  records. The oracle's original candidate metrics retain the human-assessment
  view. Broad triage counts include target limitations and compatibility gaps.
  Strict triage counts include compiler semantic defects.
- Reference preflight detects non-deployable targets, constructor argument
  mismatches, inaccessible entry points, and same-arity overload ambiguity.
  Inheritance, overrides, parameter data locations, public getters, and
  distinct-arity overloads have regressions. Solc failures continue to the
  oracle for compile-asymmetry evidence. Generated and batched invalid probes
  retain full artifacts and explicit reasons before chain execution.
  Integration tests verify zero executions for a rejected generated probe and
  exactly one execution for a mixed valid/invalid two-mutant batch.
- Shared policy reaches generation, mutation, triage, reflection, and
  reduction prompts. Reference LLM mutations preserve their parent's profile
  when the proposed mutant omits or changes it. Legacy execution and triage
  retain their existing path. `agent/README.md` documents the new fields.
- Offline pilot
  `agent/tests/test_reference_triage.py::test_offline_fixture_pilot_reduces_triage_calls`
  compares four fixed cases covering reentrancy, native balance restrictions,
  unsupported target constructs, and event topic rendering. Scripted triage
  calls are **4 through legacy and 0 through reference**. This measures the
  fixture routing behavior. Campaign-scale noise rates and report yield await
  the campaign milestone.
- Two real on-chain regressions in
  `agent/tests/test_e2e_smoke.py::test_reference_reasons_with_real_oracle`
  classify `gasleft()` as an environment limitation and verify indexed string
  topic hashes as a representation artifact. Both require zero LLM calls,
  preserve original divergences, and assert broad/strict/unclassified counts.
- Final exact checks from the repository root
  - `uv run --package solidity-diff-agent pytest agent/tests/ -q -rs`
    yielded **274 passed, 1 skipped**. All six slow cases ran. The skip is
    `agent/tests/test_seeds_derived.py:27`, an empty `(path)` parameter set.
  - `uv run --package solidity-diff-oracle pytest oracle/tests/ -q`
    yielded **64 passed**.
  - `uvx ruff format agent/src agent/tests` yielded
    **64 files left unchanged** on the final formatting run.
  - `uvx ruff format --check agent/src agent/tests` yielded
    **64 files already formatted**.
  - `uvx ruff check oracle/src oracle/tests agent/src agent/tests` yielded
    **All checks passed!**
  - `git diff --check` passed.
- Both full pytest commands emitted the existing third-party
  `websockets.legacy` deprecation warning. Verified versions were UV 0.12.5,
  Ruff 0.17.6, pytest 9.1.1, eth-utils 5.3.1, web3 7.16.0,
  substrate-interface 1.8.1, solc 0.8.33+commit.64118f21,
  solang 0.3.5, anvil 1.7.1-dev, and
  substrate-contracts-node 0.42.0-f209befc88c.

### Milestone 3 implementation evidence (2026-11-29)

- Reused the existing comparator, account resolver, storage summaries,
  signatures, executor, and reducer. Added reference-profile typed
  observations in `oracle/src/oracle/observations.py`, selected by `runner.py`.
  Legacy comparison rules and signatures retain their existing path.
- Reference observations use declared solc ABI types for explicit returns and
  getter queries. They support bytes, addresses, primitive values, arrays,
  tuples/structs, and multiple outputs. State coverage follows the explicit
  queries in the specification. Raw storage is diagnostic for this profile
  in all configured storage modes.
- JSON reports retain original decoded values and raw return data/storage,
  add raw transaction events and lossless SCALE observations, and record
  comparison outcomes/reasons. Markdown renders the comparison labels.
  Indexed dynamic topic representations remain visible as divergences or
  inconclusive observations. Invalid typed returns remain divergences.
- `oracle/tests/test_observations.py` adds 14 cases. Regressions cover packing,
  signed-cell rendering, stale tracked slots, empty bytes, byte content
  beginning with `0x`, indexed topics, address encodings, nested values,
  genuine event differences, raw evidence retention, and stable typed-return
  signatures as values and array lengths shrink. An on-chain reference case
  checks getters, multiple outputs, arrays, structs, bytes, addresses, and
  events, then exercises the legacy path with the same specification.
- `agent/tests/test_minimize.py::test_reference_witness_reduces_and_replays_on_chain`
  runs the existing executor/reducer on signed `int8` division overflow.
  The reducer removes a trailing query and a helper function. The reduced
  specification preserves its reference profile and replays with earliest
  signature `STATUS_MISMATCH|0|f|revert≠success`.
- Exact checks from the repository root
  - `uv run --package solidity-diff-oracle pytest oracle/tests/ -q`
    yielded **64 passed**.
  - `uv run --package solidity-diff-agent pytest agent/tests/test_minimize.py -q`
    yielded **11 passed**, including the real on-chain reduction/replay test.
  - `uv run --package solidity-diff-agent pytest agent/tests/ -m 'not slow' -q -rs`
    yielded **224 passed, 1 skipped, 4 deselected**. The skip is
    `agent/tests/test_seeds_derived.py:27`, an empty `(path)` parameter set.
    The marker filter deselects four slow tests.
  - `uvx ruff format oracle/src oracle/tests agent/tests/test_minimize.py`
    yielded **27 files left unchanged** on the final run.
  - `uvx ruff check oracle/src oracle/tests agent/src agent/tests`
    yielded **All checks passed!**
  - `git diff --check` passed.
- Each pytest command emitted the existing third-party
  `websockets.legacy` deprecation warning. Verified tooling was UV 0.12.5,
  Ruff 0.17.6, pytest 9.1.1, web3 7.16.0, substrate-interface 1.8.1,
  solc 0.8.33, solang 0.3.5, anvil 1.7.1-dev, and
  substrate-contracts-node 0.42.0-f209befc88c.
- No campaign launched, paid model invoked, or upstream contacted.

#### Correction to the earlier repeated-event interpretation

The historical notes below inferred compiler-side event-payload overwrite from
the legacy decoded `A(3),A(3),A(3)` list. The new on-chain regression retains
the actual Polkadot payload bytes and independently decodes them as
`A(1),A(2),A(3)`. Local inspection of installed substrate-interface 1.8.1
shows `ContractEvent.process` mutating argument dictionaries shared through
contract metadata. Its already-decoded event instances therefore all expose
the final arguments. The reference report retains both decoded views and
labels the independent decoding.

This evidence establishes a decoder artifact for the new repeated-event
control. Historical stored reports have not been rewritten or individually
re-adjudicated. The earlier decoded list alone cannot establish compiler-side
overwrite or an exact match to issue #1399.

### Milestone 2 implementation evidence (2026-11-29)

- Added spec `profile` values `legacy` (default) and `reference`; no existing
  spec changes behavior unless it opts in.
- Added optional per-signature human assessments with validated labels:
  `compiler_semantic_defect`, `documented_target_limitation`,
  `undocumented_compatibility_gap`, `oracle_artifact`,
  `invalid_or_unexercisable_probe`, and `execution_or_harness_error`.
- Reports retain divergence data and signatures, add assessment or
  `unclassified`, and report divergence-instance counts for broad candidates
  (first three candidate labels) and strict compiler defects (compiler semantic
  defect only). No automatic categorization from divergence kind.
- `oracle/README.md` documents profile coexistence, assessment schema, metrics,
  and reference comparison boundaries. The milestone plan records files and
  validation evidence.
- Exact checks: `uv run --package solidity-diff-oracle pytest oracle/tests/`
  -> **50 passed** (one third-party `websockets.legacy` deprecation warning);
  `uvx ruff format oracle/src oracle/tests` -> **24 files unchanged** on the
  final run; `uvx ruff check oracle/src/oracle oracle/tests` -> **All checks
  passed!**
- No campaign launched; no upstream contacted.

The researcher ran one self-call control, `findings/manual-controls-20261129T061047Z/self-call.json`,
using solc 0.8.33, solang 0.3.5, anvil 1.7.1-dev, and
substrate-contracts-node 0.42.0. It reproduced the divergence: EVM `g(0)`
returned 200 and committed `hits=1,result=200`; Polkadot reverted with decoded
`ReentranceDenied` and retained zero state. Queries therefore returned 1/200
versus 0/0. Full report:
`findings/manual-controls-20261129T061047Z/self-call-report.json`.
This confirms the target runtime's non-reentrant self-call restriction for this
case, but is one execution and does not yet test the event cluster or other
call-boundary controls. No source implementation changes or paid calls.

The researcher also ran the repeated-event control
`findings/manual-controls-events-20261129T062705Z/events.json`. On EVM the
committed `emitMany()` transaction recorded `A(1), A(2), A(3)`; on Polkadot
the three decoded records were `A(3), A(3), A(3)`. Both compilers and
deployments succeeded, and the transaction succeeded on both chains. This is
strong direct evidence for target-side event-payload clobber in this
reproducer, consistent with a Solang code-generation defect; confirmation by
replay/control and an upstream-history check remain outstanding. Full report:
`findings/manual-controls-events-20261129T062705Z/report.json`.

Follow-up controls were run in fresh directory
`findings/manual-controls-events-followup-20261129T063136Z/` (three oracle
runs, same compiler/node versions):

- Repeated same-signature event in one transaction reproduced:
  EVM `A(1),A(2),A(3)` vs Polkadot `A(3),A(3),A(3)`.
- Distinct signatures in one transaction reproduced selective overwrite:
  EVM `A(1),B(9),A(2)` vs Polkadot `A(2),B(9),A(2)`.
- The same event emitted in three separate transactions passed on both sides
  with values 1, 2, 3.

This strengthens the hypothesis that multiple event emissions within one
contract call overwrite earlier payloads, rather than a general event decoder
or signature issue. The same-call reports are direct runtime evidence, but
upstream history and replay of the mismatch still need checking before treating
this as a report-ready compiler defect. Total manually run controls so far:
five (one self-call, one initial repeated-event, three follow-up).

An upstream-history lookup on 2026-11-29 found Solang issue #1399,
“Scratch buffer data leakages” (opened 2023-06-26; still open when accessed):
<https://github.com/hyperledger-solang/solang/issues/1399>. It describes
Polkadot-target scratch-buffer reuse in event emission as a potential source
of stale/bogus payload data. This is a close known-upstream match to the
observed repeated-event overwrite, so the campaign witness may be evidence
supporting an existing report rather than a new distinct report. Do not count
it as a new upstream issue without checking whether the exact defect is covered
or still present in current Solang.

Per researcher authorization, the authenticated GitHub CLI was used read-only
on 2026-11-29 with the following command.

```sh
gh issue view 1399 --repo hyperledger-solang/solang \
  --json number,title,state,createdAt,updatedAt,url,labels,body,comments
```

It returned OPEN, labels `bug` and `polkadot`, created 2023-06-26 and last
updated 2023-07-07. The body discusses scratch-buffer reuse and stale/bogus
data during `emit`.
The issue has no comments. A separate read-only PR search for `1399` returned
only unrelated PR #1390, so it did not establish a fix. This confirms a
strongly related open report, but does not establish whether the current
reproducer is already covered or whether current upstream code fixed it.

The researcher prefers to treat the repeated-event behavior as already
identified under issue #1399 and does not consider exhaustive additional
digging through similar historical findings useful. The roadmap now records
that matches to existing upstream reports are not new-report yield and changes
Milestone 1 to a family-level baseline summary with selective witness checks,
not exhaustive per-finding review.

The earlier next-phase recommendation was made before Milestones 2–4 were
implemented. Follow the active milestone section above for current work.
For this event control, use the independent payload-decoding correction above
when interpreting the historical report and its suggested issue #1399 match.

## Experiment and submission authorization

The archived 2026-11-29 pilot is complete. A scoped process check on
2026-11-30 found no running agent/oracle CLI or chain-node process. This
session establishes no new paid-run budget or authorized upstream submission.
Check the current conversation and actual processes before launching or
resuming work.

The researcher supplied the search-quality objective and authorized the
milestone/handoff revision. The agent used the existing milestone sequence,
made Milestones 5 and 6 partial, and added ordered implementation, evaluation,
and review evidence requirements. Milestone 7 now uses the quality-pilot
outcome to plan full-campaign scope.

This turn edits the overall plan, Milestone 5–7 notes, and this handoff.
The earlier decision-file objective remains the recorded researcher direction.
Documentation checks passed for all six currently changed roadmap documents.
The formatter check uses mdformat 1.0.0 with `--number` on Markdown bodies,
retaining YAML front matter. `markdownlint-cli2` 0.24.2 reported zero issues,
and `git diff --check` passed. Temporary Markdown tooling came through
`nix-shell -p mdformat` and `nix-shell -p markdownlint-cli2`. Runtime and Python
regression verification remain pending for the implementation work.

## Persistence

The roadmap and this handoff are intended to be committed under `docs/roadmap/`.
Update this file at meaningful checkpoints and session end. Keep secrets and
unnecessary raw responses out of tracked documentation.
