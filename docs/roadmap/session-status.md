# Research session status

## Last checkpoint

Updated at 2026-11-29T05:21:50Z against repository revision `dbb99b1`.
The research roadmap was moved from `docs/agents/stablize/` to
`docs/roadmap/` and is now intended to be version-controlled. The project-local
OpenCode research agent is tracked at `.opencode/agents/research.md`.

## Current objective

Continue the Solidity differential-testing project toward the ISSTA 2027
submission, using the roadmap files here as the shared plan and handoff.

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
- The previous handoff stated that `opencode debug agents` discovered the
  research agent; behavioral verification in a fresh session remains pending.

## Active milestone and next action

Milestone 1, baseline and review, remains marked pending in
`plans/1-baseline-and-review.md`. The next research task is to review campaign
`findings/20261110-main-full-r1/`, assign review status/root-cause clusters to
the candidates, and check legacy witness replay against recorded verdicts and
signatures. The campaign’s existing probe and finding counts are prior-review
observations and must be rechecked before being reported as current.

## Experiment and submission authorization

This handoff records no running campaign, paid-run budget, or specific
authorized upstream submission. Check the current conversation and actual
processes before launching or resuming work.

## Persistence

The roadmap and this handoff are intended to be committed under `docs/roadmap/`.
Update this file at meaningful checkpoints and session end. Keep secrets and
unnecessary raw responses out of tracked documentation.
