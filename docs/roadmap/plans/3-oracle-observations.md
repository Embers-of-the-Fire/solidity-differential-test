---
milestone: 3
topic: oracle-observations
status: pending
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
