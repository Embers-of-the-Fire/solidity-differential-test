# Stabilization decisions

## Research-scope correction (2026-12-04)

The researcher clarified that the intended contribution is the narrower
cross-testing setting: **Solc and Solang**, specifically the current
solc/EVM-versus-Solang/Polkadot case study. The project is not primarily
claiming that hypothesis-guided search outperforms a broad matrix of search
baselines. Cross-testing the two toolchains is the testing technique and
setting; comparing our search algorithm against multiple alternative search
systems is a separate, optional evaluation question.

The earlier primary question below, the 15-report planning target, and the
model/baseline matrix are historical planning choices, not current
requirements. They are superseded to the extent they require a large
comparative campaign. The evaluation should be the smallest sound package that
supports a precise contribution claim: tool/oracle validation, well-evidenced
cross-toolchain cases, useful minimized and replayable witnesses, and an
honest account of limitations. Ablations or baselines are included only when
needed to support a specific claim, not as an end in themselves.

The project must still establish novelty against prior compiler-testing and
Solidity-testing work before claiming this setting is new. A targeted search on
2026-12-04 found relevant prior work including DeepSmith (ISSTA 2018),
DeSCDT (2024), Erwin (ICSE 2026), and the 2026 SolSmith arXiv preprint. This
search is preliminary, not a systematic review. Sources:

- DeepSmith: <https://doi.org/10.1145/3213846.3213848>
- DeSCDT: <https://doi.org/10.1007/s11219-024-09673-5>
- Erwin: <https://doi.org/10.1145/3744916.3773237>
- SolSmith preprint: <https://arxiv.org/abs/2607.07217>
- ISSTA 2027 research-paper call: <https://conf.researchr.org/track/issta-2027/issta-2027-research-papers>

## Primary research direction

The current claim is the narrower cross-testing setting: testing Solang against
solc, using the current EVM/Polkadot backend pair. The research question is how
to detect, investigate, and validate behavioral differences across these
compiler/backend toolchains, and what kinds of meaningful differences this
setting exposes.

The contribution is not that this search strategy beats a broad matrix of
alternative search strategies. The project should establish what is technically
new about cross-testing solc and Solang, then evaluate the tool with credible,
reproducible evidence appropriate to that claim. Report distinct
root-cause/compatibility clusters and their evidence. Probe and witness counts
are supporting measures, not the main claim.

## Search-quality priority

On 2026-11-30, the researcher emphasized reducing trivial and repetitive tests
and producing useful cases. Search quality remains an implementation objective
and a concern for sound evidence. It is not, by itself, a claim that the
approach outperforms other search methods.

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

An earlier plan set a target of at least 15 meaningful upstream reports. This
is not a current completion criterion. Report the actual number and status
honestly. Sibling witnesses from one root cause should normally be grouped into
one report unless upstream triage establishes separate issues.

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

## Optional model configurations

The earlier plan proposed up to three model configurations. This is not a
current requirement; verify a model only if model choice is central to a
specific claim. The names below are historical preferences, not authorization
to run a campaign.

1. DeepSeek-V4.1Flash as the low-cost open-weight solution
2. Kimi-K3.1Pro as the open-weight flagship
3. ChatGPT-6.2Sol as the closed-weight flagship

The exact model identifiers, endpoint availability, temperature, token limits,
pricing, and failure behavior must be frozen in campaign metadata before the
full run.

## Historical baseline plan (not currently required)

The earlier working plan included:

- Full stabilized search
- Generation-only search
- Programmatic mutation-only search
- LLM mutation-only search when affordable
- Full search without reflection
- Deterministic no-LLM template search

The template search was the required lower-bound baseline under the historical
comparison plan. It is not required by the current research direction.

## Historical evaluation target (not currently required)

The earlier evaluation target was at least 15 meaningful upstream reports,
with the following supporting measures. This matrix is optional unless needed
to support the final claim:

- Candidate clusters per 100 oracle runs
- Strict compiler-defect clusters per 100 oracle runs
- Ground-truth rediscovery
- Candidate precision
- Oracle-artifact and invalid-probe rates
- Repeated-family rate
- LLM calls, tokens, cost, and wall time per report
- Witness size, minimality, and replay stability

Report actual outcomes honestly; do not present this historical target as a
current requirement.

## Decisions requiring later confirmation

The following choices remain operational details for the researcher and
advisor:

- Whether every sibling witness should be attached to one upstream report or
  whether some families deserve separate reports
- Which upstream tracker and issue format should be used for target limitations
- Which confirmed clusters are strong enough to enter the final paper dataset
- The precise technical novelty claim after systematic related-work review
