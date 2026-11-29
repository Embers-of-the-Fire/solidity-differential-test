---
milestone: 3
topic: oracle-observations
status: complete
depends_on:
  - 2-reference-profile
expected_content:
  - typed logical observations for new campaigns
  - raw observation retention
  - event, bytes, address, and storage artifact regressions
  - stable signatures for profile-specific reports
exit_criteria:
  - semantic observations support the primary profile
  - known representation artifacts are diagnosable
  - legacy reports remain replayable
research_owner: researcher-and-advisor
implementation_owner: coding-agent
---

# Oracle observations and artifact handling

## Goal

Improve the evidence used to compare Solang with standard EVM behavior while
retaining raw data for investigation.

## Work

Use typed getter and return observations as the primary state evidence for new
campaigns. Keep raw storage snapshots and raw events in reports for diagnosis.

Make address, bytes, event, and storage representations explicit in reports.
Do not silently turn a representation difference into agreement. Give every
comparison result a reason label and preserve the underlying values.

Build a regression suite for known storage packing, signed-cell rendering,
empty-bytes rendering, indexed topic behavior, address encoding, and stale-slot
patterns.

Ensure signatures identify the earliest profile-relevant divergence and remain
stable during reduction.

## Exit evidence

The oracle can explain an artifact without losing the raw evidence. New
profile-specific witnesses reduce and replay with stable signatures.

## Implementation evidence (2026-11-29)

- `oracle/src/oracle/observations.py` layers typed ABI observations over the
  existing comparator, account resolver, storage summaries, and signatures.
  `runner.py` selects this path for the reference profile. Legacy specifications
  retain their comparison and signature path.
- Reference state evidence comes from explicit getter/query steps and returns.
  Raw storage remains diagnostic in every mode. Reports preserve decoded
  outcomes, raw returns/storage/events, typed values, native encodings, and
  per-signal outcomes with reason labels. `report.py` renders the labels.
- The adapters retain raw event payloads. Polkadot observations preserve SCALE
  byte vectors before UTF-8 rendering and independently decode retained event
  payloads. EVM decoding supports ABI tuple components.
- `oracle/tests/test_observations.py` has 14 regression cases covering packing,
  unsigned values rendered as signed cells, stale tracked slots, empty and
  hex-looking UTF-8 bytes, indexed topics, addresses, nested values, repeated
  events, and value/array-length-independent return signatures. The on-chain
  case checks getters, multiple outputs, arrays, structs, and raw evidence,
  then checks the same specification through the legacy profile.
- The repeated-event regression identifies a decoder artifact in
  `substrate-interface` 1.8.1. Retained Polkadot payloads independently decode
  to `1,2,3`; the legacy shared-metadata decoder renders `3,3,3`. Both views
  remain in the report with `independent_event_payload_decode`. This corrects
  the earlier inference that this rendering alone established compiler-side
  payload overwrite.
- `agent/tests/test_minimize.py::test_reference_witness_reduces_and_replays_on_chain`
  uses the existing reducer and executor on a signed-division-overflow witness.
  It removes an irrelevant query and helper function, preserves `reference`,
  and replays with earliest signature
  `STATUS_MISMATCH|0|f|revert≠success`.
- Exact validation commands, results, tool versions, and the remaining test
  skip are recorded in `../session-status.md`. No campaign or upstream contact
  occurred.
