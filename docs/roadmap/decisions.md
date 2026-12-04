# Stabilization decisions

## Primary research direction

The project will propose a new testing solution and evaluate it through
controlled cross-comparison. Cross-comparison is the evaluation method that
makes the proposed solution defensible.

The primary question is:

> Under a common oracle budget, does hypothesis-guided stateful differential
> testing produce more meaningful upstream reports than generation-only,
> mutation-only, no-reflection, and deterministic baselines?

The primary outcome is reportable root-cause or compatibility-gap clusters.
Probe count and witness count remain supporting metrics.

## Search-quality priority

On 2026-11-30, the researcher emphasized that the roadmap should reduce
trivial and repetitive tests and produce genuinely useful test cases and
research results. Improving the search output is an explicit project
objective. Implementation completion and successful harness runs provide
supporting evidence. The intended search-quality improvement still needs
empirical verification.

## Reference behavior and target

Standard Solidity and solc/EVM behavior are the reference profile.

The current ISSTA case study remains:

- Reference side: solc compiled for EVM and executed on anvil
- Target side: Solang compiled for Polkadot and executed on
  substrate-contracts-node

Solana is a later generalization. It is outside the current stabilization
scope because the repository's oracle, adapters, compatibility matrix, and
campaign evidence currently target Polkadot.

## Classification policy

Documented Polkadot target limitations remain candidate differences in the
broad compatibility metric. The implementation must retain a reason label that
distinguishes:

- Compiler semantic defect
- Documented target limitation
- Undocumented compatibility gap
- Oracle artifact
- Invalid or unexercisable probe
- Execution or harness error

The broad metric counts compiler defects, documented target limitations, and
undocumented compatibility gaps as reportable candidates according to this
decision. A strict sensitivity metric excludes documented target limitations
from the compiler-defect count so the paper can show both interpretations.

The harness should ask and record the reason for every classification. It
should preserve raw evidence even when a case is excluded from a strict
metric.

## Upstream reporting

Upstream issue reporting is required for meaningful results. A fix is not
required for the research target.

For compiler defects, report a minimized reproducer, expected EVM behavior,
observed Solang behavior, compiler and node versions, and replay evidence.

For documented target limitations or compatibility gaps, submit a
compatibility or conformance report that clearly states the target behavior
and its effect on standard Solidity portability.

The study target is at least 15 meaningful upstream reports, subject to the
available budget. Sibling witnesses from one root cause should normally be
grouped into one report unless upstream triage establishes separate issues.

## Existing upstream reports and historical findings

An observed defect that matches an already-open upstream report must be labeled
as previously identified, not counted as a new distinct upstream report. It may
still be retained as reproducibility or rediscovery evidence, with a link to the
existing report and a separate disposition field.

The historical 20261110 campaign is a noisy diagnostic baseline. Do not spend
the next project phase exhaustively re-reviewing every similar or trivial
finding. Preserve a family-level summary and revisit an individual witness
only when needed to validate a rule, establish a distinct root cause, or
support an upstream report.

## Model configurations

The real campaign should evaluate up to three model configurations.

1. DeepSeek-V4.1Flash as the low-cost open-weight solution
2. Kimi-K3.1Pro as the open-weight flagship
3. ChatGPT-6.2Sol as the closed-weight flagship

The exact model identifiers, endpoint availability, temperature, token limits,
pricing, and failure behavior must be frozen in campaign metadata before the
full run.

## Baselines

The working plan must include:

- Full stabilized search
- Generation-only search
- Programmatic mutation-only search
- LLM mutation-only search when affordable
- Full search without reflection
- Deterministic no-LLM template search

The template search is the required lower-bound baseline. A grammar or
boundary-value generator may be added if it can be implemented and evaluated
within the budget.

## Evaluation target

The main target is at least 15 meaningful upstream reports. The evaluation must
also report:

- Candidate clusters per 100 oracle runs
- Strict compiler-defect clusters per 100 oracle runs
- Ground-truth rediscovery
- Candidate precision
- Oracle-artifact and invalid-probe rates
- Repeated-family rate
- LLM calls, tokens, cost, and wall time per report
- Witness size, minimality, and replay stability

The project should report the achieved number honestly when budget prevents
reaching 15. The target is a planning objective rather than evidence that can
be claimed before the reports exist.

## Decisions requiring later confirmation

The following choices remain operational details for the researcher and
advisor:

- Whether every sibling witness should be attached to one upstream report or
  whether some families deserve separate reports
- Whether the full model matrix can afford five repeats for every model and
  baseline
- Whether the grammar or boundary-value baseline is worth its implementation
  cost
- Which upstream tracker and issue format should be used for target limitations
- Which confirmed clusters are strong enough to enter the final paper dataset
