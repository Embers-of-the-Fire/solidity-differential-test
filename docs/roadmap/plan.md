# Stabilization plan

## Scope and candidate primary contribution

The researcher currently targets the narrower cross-testing setting of Solc
and Solang, using solc/EVM and Solang/Polkadot as the case study. The proposed
contribution is the tool and its ability to expose, preserve, and minimize
behavioral differences across these toolchains. The exact novelty claim remains
to be established against prior compiler-testing work.

The current case study remains Solang's Polkadot target compared with
solc/EVM. Solana is a later generalization. Existing Polkadot campaigns remain
context and candidate evidence, not necessarily a search-method baseline.

Do not make search-method superiority the primary claim unless the researcher
later chooses to test it. The evaluation should focus on validating the
cross-testing tool, presenting representative well-supported differences,
showing minimization and replay, and explaining target limitations and
artifacts. Use baselines or ablations only to support a specific claim.

The primary profile uses standard Solidity and EVM/solc behavior as the
reference. Documented Polkadot target limitations remain reportable candidate
differences in the broad compatibility metric. Reports should retain a
separate reason label so the study distinguishes compiler defects, target
limitations, and oracle artifacts without removing target limitations from the
main candidate count.

## Historical baseline matrix (optional under current direction)

The prior plan listed the following configurations. They are not required by
the current research-scope decision unless a later claim depends on them.

- Full stabilized solution with generation, mutation, corpus admission,
  hypothesis reflection, triage, and verified reduction
- Generation-only search
- Programmatic mutation-only search
- LLM mutation-only search where the budget permits
- Full search without reflection
- Deterministic no-LLM search using the template generator, deterministic
  triage, and deterministic reduction

These arms are not default requirements. Select a baseline only when it
directly supports a claim the paper intends to make.

The former campaign plan proposed two or three model configurations. They are
optional unless model choice is part of a specific claim.

- DeepSeek-V4.1Flash as the low-cost open-weight solution
- Kimi-K3.1Pro as the open-weight flagship
- ChatGPT-6.2Sol as the closed-weight flagship

If a model-specific campaign is run, record model identity, endpoint class,
temperature, token limits, pricing, prompt version, and failures.

## Research and implementation rules

Preserve the current campaigns, legacy witness replay, and dataset export.
Introduce new behavior through explicit profiles or fresh campaign
directories. Keep every executed probe and report in the archive, while
separating mutation eligibility from archival retention.

Treat probes, minimized witnesses, root-cause clusters, and upstream reports as
different units. Do not retain the prior target of at least 15 upstream reports
as a current requirement. Report verified cases and submissions honestly.
A meaningful report should have a stable reproducer, clear expected EVM
behavior, a minimized witness, a distinct reportable issue or compatibility
gap, and recorded submission status. A fix is not required.

## Milestone sequence under the current direction

Implementation work is divided into the following milestones.

1. Establish a concise family-level baseline and related-work gap
2. Define the reference-behavior and target-reason profile
3. Stabilize oracle observations and artifact handling
4. Strengthen deterministic triage and preflight validation
5. Repair corpus admission and feedback scheduling
6. Validate the cross-testing tool and evaluate representative findings
7. Finalize reviewed witnesses, upstream records, and paper artifact

Each milestone has its own implementation note under `plans/`. Complete its
exit criteria before starting the next code-changing milestone.

## Validation sequence

Run unit tests after every code milestone. Replay relevant legacy witnesses
under the legacy profile. Use fresh directories for new controls and retain
versions, raw reports, and replay evidence. A broad pilot or full comparative
campaign is not an automatic prerequisite.

The full evaluation should report broad compatibility candidates and a strict
compiler-defect sensitivity analysis as separate metrics. The broad metric
counts documented target limitations according to the research decision. The
strict metric helps reviewers understand how much of the result comes from
target behavior.

## Immediate tool-quality work

The researcher emphasizes fewer trivial and repetitive probes and more useful
test cases and results. A 2026-11-30 code inspection found remaining gaps in
Milestone 5's repetition rewards, feedback gating, and generation memory.
Its admission and feedback infrastructure is implemented, with search-quality
follow-up and empirical validation pending.

Milestone 5 is limited to tool-quality work needed for valid, reachable,
interpretable Solc/Solang tests and reproducible witnesses.
`plans/5-corpus-and-feedback.md` gives the required scope. Do not create a
separate generation sub-milestone unless a demonstrated implementation blocker
requires one. The 2026-12-04
research-scope correction makes Milestone 6 a focused evaluation of tool
correctness and representative cross-toolchain findings. Broad search-quality
comparison is optional and claim-dependent.

The profile and budget corrections remain necessary for interpretable
cross-toolchain observations. A search-quality pilot and model matrix are not
automatic prerequisites. Milestones 5 and 6 have partial status, with
implementation checkpoints and empirical outcomes tracked independently.
Concrete scheduling weights follow focused regression evidence. Any paid
campaign requires a specific research question, scope, and authorization.

## Final completion criteria for the cross-testing contribution

The stabilization program is complete when:

1. Legacy witnesses replay with unchanged verdicts and signatures.
2. The reference-behavior profile is documented and tested.
3. Target limitations, compiler defects, and oracle artifacts have distinct
   reason labels.
4. The tool distinguishes behavioral differences from target limitations,
   invalid probes, and oracle/harness artifacts, retaining raw evidence.
5. Representative cross-toolchain findings have minimized witnesses,
   independent replay evidence, versions, and root-cause review.
6. Evaluation scope and measures directly support the stated contribution;
   comparisons are included only when needed for a claim.
7. Artifacts and provenance permit readers to verify the main evidence.
8. Paper claims point only to completed experiments and review decisions.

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
