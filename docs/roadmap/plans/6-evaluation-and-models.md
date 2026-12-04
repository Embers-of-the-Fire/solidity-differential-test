---
milestone: 6
topic: cross-testing-evaluation
status: partial
depends_on:
  - 5-corpus-and-feedback
expected_content:
  - oracle and observation validation
  - representative Solc/Solang behavioral differences
  - minimized witness and replay evidence
  - reasoned classification and limitations
  - reproducible artifact provenance
exit_criteria:
  - comparison semantics and versions are explicit
  - representative cases replay with raw evidence retained
  - compiler defects, documented target limitations, and artifacts are distinguished
  - each reported cluster has a reviewed reproducer and disposition
  - evaluation and artifact scope directly support the paper's contribution claim
research_owner: researcher-and-advisor
implementation_owner: coding-agent
---
# Cross-testing evaluation

## Goal

Evaluate the current Solc/Solang cross-testing setting: solc compiled for EVM
and executed on anvil versus Solang compiled for Polkadot and executed on
substrate-contracts-node. Establish that the oracle produces interpretable,
reproducible evidence and report what behavioral differences this setting
exposes.

This milestone does **not** require showing that the search method outperforms
generation-only, mutation-only, no-reflection, template, or competing tools.
Add comparisons only when a specific contribution claim needs them.

## Work

### 1. Establish novelty and contribution scope

Complete a focused related-work review of compiler differential testing,
Solidity compiler testing, and multi-backend Solidity behavior. Identify what
prior work tests, which compiler/backend pairs it compares, what observations it
uses, whether execution is stateful, and what evidence or reports it provides.
Use this review to state the precise technical gap. The preliminary search in
`../decisions.md` is orientation only, not sufficient novelty evidence.

Do not describe cross-testing Solc and Solang as pioneering until the literature
review supports that claim. If the setting itself is not novel, narrow the
contribution to a technically distinct oracle capability, stateful method, or
verified findings.

### 2. Validate oracle semantics

- Freeze compiler and node versions and explicit comparison profile for each
  new run.
- Verify representative comparisons for compile results, typed returns,
  transaction status, events, and queried state.
- Preserve raw reports and observations so typed-decoding and target-encoding
  artifacts can be checked.
- Replay affected legacy witnesses where comparison or dispatch code changed.
- Count oracle artifacts, invalid tests, and harness failures separately from
  behavioral candidates.

### 3. Build a focused evidence set

Select a manageable set of distinct, reproducible cross-toolchain cases. For
each case retain:

- original probe and minimized spec;
- expected solc/EVM behavior and its basis;
- observed Solang/Polkadot behavior;
- compiler and runtime versions;
- raw report and independent replay;
- reviewed root-cause or compatibility classification;
- related upstream reports, submission status, and disposition when applicable.

Group sibling witnesses only when evidence supports a common mechanism.
Distinguish probes, minimized witnesses, reviewed clusters, and upstream
reports. Report the achieved case count; do not preserve the historical
15-report target as a requirement.

### 4. Present limitations and scope

State that Polkadot target limitations may be relevant portability differences
without presenting them as compiler defects. Keep broad compatibility
observations separate from strict compiler-semantic defects. Document
unresolved mechanisms as hypotheses and identify cases excluded as invalid or
artifacts.

## Measures

Use measures that make the case-study evidence auditable: number of probes and
retained witnesses, number of reviewed root-cause clusters, classifications,
successful replay rate, reduction status, and upstream disposition. These are
descriptive evidence counts, not a claim of relative search effectiveness.
Include cost or runtime where useful for understanding feasibility, not as a
benchmark contest.

## Optional comparison studies

The former plan proposed a before/after search-quality pilot, several search
baselines, and up to three model configurations. These are optional. If a
paper claim is later made about hypothesis guidance, corpus feedback, model
choice, or search efficiency, define the minimum controlled comparison needed
to support that claim and obtain the required authorization before running
paid or long campaigns.

## Historical pilot record

The preliminary pilot remains archived under
`findings/gpt-pilot-2026-11-29/`. It has nine completed runs across full,
no-reflection, and deterministic-template arms, but the template arm used the
legacy profile while the others used the reference profile, all runs exceeded
the configured oracle budget, and there are no human review decisions. It
cannot support a fair search-quality comparison and is not required to be
repeated under the current contribution direction. Retain it as historical
engineering evidence only.

## Exit evidence

Milestone 6 is complete when the contribution claim is bounded by a focused
related-work review and the paper's selected cross-testing cases have explicit
versions, raw evidence, classification, minimization, replay, and provenance.
No broad baseline/model matrix or minimum upstream-report count is implied.
