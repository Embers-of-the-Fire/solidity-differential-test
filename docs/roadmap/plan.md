# Stabilization plan

## Scope and primary contribution

The ISSTA project will propose a new semantic, stateful differential-testing
solution for Solidity compilers. The evaluation will compare that solution
against generation-only, mutation-only, no-reflection, and deterministic
baselines under a common oracle budget.

The current case study remains Solang's Polkadot target compared with
solc/EVM. Solana is a later generalization. Existing Polkadot campaigns remain
the baseline evidence for the stabilization work.

The main research question is whether hypothesis-guided search, corpus
feedback, and verified reduction produce more meaningful upstream reports per
oracle budget than the baselines while preserving reproducibility and
diagnostic quality.

The primary profile uses standard Solidity and EVM/solc behavior as the
reference. Documented Polkadot target limitations remain reportable candidate
differences in the broad compatibility metric. Reports should retain a
separate reason label so the study distinguishes compiler defects, target
limitations, and oracle artifacts without removing target limitations from the
main candidate count.

## Baseline to include in the working plan

Every controlled campaign should include the following configurations.

- Full stabilized solution with generation, mutation, corpus admission,
  hypothesis reflection, triage, and verified reduction
- Generation-only search
- Programmatic mutation-only search
- LLM mutation-only search where the budget permits
- Full search without reflection
- Deterministic no-LLM search using the template generator, deterministic
  triage, and deterministic reduction

The existing template baseline is the required lower-bound baseline. If the
budget permits, add a grammar or boundary-value generator as a stronger
external-style baseline.

The real campaign should run two or three model configurations with identical
prompt contracts, seed corpora, compiler versions, and budget rules.

- DeepSeek-V4.1Flash as the low-cost open-weight solution
- Kimi-K3.1Pro as the open-weight flagship
- ChatGPT-6.2Sol as the closed-weight flagship

The campaign metadata must record model identity, endpoint class, temperature,
token limits, pricing, prompt version, and any failed or unavailable model
configuration.

## Research and implementation rules

Preserve the current campaigns, legacy witness replay, and dataset export.
Introduce new behavior through explicit profiles or fresh campaign
directories. Keep every executed probe and report in the archive, while
separating mutation eligibility from archival retention.

Treat probes, minimized witnesses, root-cause clusters, and upstream reports as
different units. The primary yield target is at least 15 meaningful upstream
reports. A meaningful report must have a stable reproducer, a clear expected
EVM behavior, a minimized witness, a distinct reportable issue or compatibility
gap, and a recorded upstream submission. A fix is not required for the target.

## Long-term milestone sequence

Implementation work is divided into the following milestones.

1. Freeze the baseline and review current findings
2. Define the reference-behavior and target-reason profile
3. Stabilize oracle observations and artifact handling
4. Strengthen deterministic triage and preflight validation
5. Repair corpus admission and feedback scheduling
6. Extend metrics and run the model-aware evaluation harness
7. Run campaigns, file upstream reports, and prepare the paper artifact

Each milestone has its own implementation note under `plans/`. Complete its
exit criteria before starting the next code-changing milestone.

## Validation sequence

Run unit tests after every code milestone. Replay the exported legacy witnesses
under the legacy profile. Run an evaluation pilot with fresh output
directories. Start the full campaign only after the pilot has stable metrics,
complete provenance, and diagnosable failures.

The full evaluation should report broad compatibility candidates and a strict
compiler-defect sensitivity analysis as separate metrics. The broad metric
counts documented target limitations according to the research decision. The
strict metric helps reviewers understand how much of the result comes from
target behavior.

## Immediate search-quality work

The researcher emphasizes fewer trivial and repetitive probes and more useful
test cases and results. A 2026-11-30 code inspection found remaining gaps in
Milestone 5's repetition rewards, feedback gating, and generation memory.
Its admission and feedback infrastructure is implemented, with search-quality
follow-up and empirical validation pending.

The active plan resumes Milestone 5 with representative pilot review,
repetition-aware scheduling, hypothesis-directed generation, and
evidence-directed feedback. Ordered work packages and implementation exit
criteria are in `plans/5-corpus-and-feedback.md`. Milestone 6 then evaluates
reviewed reportable clusters per common oracle budget, repeated-family rate,
and diagnostic progress on unresolved mechanisms. Review also assesses
whether stateful scenarios exercise their intended behavior. Source length
and step count are supporting descriptions of the tests.

The profile and budget corrections in Milestone 6 make that quality comparison
interpretable. The search-quality pilot should inform full-campaign planning
and model-matrix expansion. Milestones 5 and 6 have partial status, with
implementation checkpoints and empirical outcomes tracked independently.
Concrete scheduling weights follow regression evidence. Paid-run settings,
cost ceilings, and numerical pilot targets require agreement before launch.

## Final completion criteria

The stabilization program is complete when:

1. Legacy witnesses replay with unchanged verdicts and signatures.
2. The reference-behavior profile is documented and tested.
3. Target limitations, compiler defects, and oracle artifacts have distinct
   reason labels.
4. The mutation corpus excludes known artifacts and invalid probes while the
   archive retains them.
5. LLM calls concentrate on novel or decision-relevant probes.
6. Metrics distinguish probes, witnesses, clusters, and upstream reports.
7. The model matrix and baselines run under common budgets.
8. At least 15 meaningful upstream reports are produced when the available
   budget supports that target.
9. Paper claims point only to completed experiments and review decisions.

## Future-work order

After the first paper, pursue future work in this order:

1. Typed semantic observations and stronger event and storage normalization
2. Longitudinal testing across compiler versions
3. A second compiler or backend pair, including Solana if the target remains
   available and experimentally justified
4. Cost-aware active hypothesis selection
5. Open-weight model reproducibility and prompt-response release
6. Cross-contract calls, callbacks, and reentrancy
7. A public benchmark and upstream bug-lifecycle dataset
