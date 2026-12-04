# Preliminary pilot-probe review

Reviewed 2026-12-04. This is a selective evidence review of the completed
2026-11-29 quality pilot. This is not a human review of every probe or a full upstream
novelty search. Probe executions, minimized witnesses, root-cause clusters,
and upstream reports are kept distinct.

## Scope and evidence

Reviewed representative records from `findings/gpt-pilot-2026-11-29/`,
including full-search repeat 0 probe logs, findings, minimized specs, raw
reports and notebooks; a cross-run review of repeated blockhash, arithmetic,
encoding, and overload cases; and one fresh local replay of the minimized
wide-shift witness. A fresh uint16 packed-encoding control was run by a
parallel reviewer and its full report is retained under
`findings/review-controls-20261204/uint16-packed/`. Historical
shift comparison used
`findings/20261110-main-full-r1/review/dossiers/finding-d1a10aca790b0b30/dossier.md`.
The original campaign records were not edited.

## Findings by family

### Crypto encoding: one established mechanism, one open width question

The initial `mixed-packed-keccak-boundaries` finding is a single-step,
one-minimal witness, but it only observes target-specific hash outputs:
`findings/gpt-pilot-2026-11-29/full/0/reports/b78e8fd3eb0a3505.json`.
The packed hashes agree and ordinary `abi.encode` hashes differ; events and
getter readback corroborate the same computed value. Those repeated projections
do not constitute separate causes.

The `p0`/`p1` probes change inputs and confirm the mismatch, but do not reveal
the encoding preimage. The invalid `p2` mutant tests nothing about encoding: its
query has no externally callable entry point. The
`preimage-inspection` follow-up is genuine diagnostic progress. Its notebook
records directly returned bytes `0x07086162086364` for Polkadot
`abi.encode(7,"ab",0x6364)`, versus standard 224-byte EVM ABI encoding, while
both return packed bytes `0x0761626364`. The later shared-preimage probe
provides a common-input keccak control. Evidence is recorded in
`full/0/hypotheses/crypto-builtins.json` (h1–h3) and the retained probe specs
under `full/0/artifacts/probes/`.

The `uint16-edge` probe changes the question: packed hashes diverge, but its
notebook had no direct preimage. A fresh local control for values 256, 255, and
4660 returned big-endian integer bytes on EVM and little-endian bytes on
Polkadot, with the dynamic fields unchanged. Direct shared-input keccak
queries agreed and reproduced each target's digest. This localizes these
tested cases to documented target encoding behavior, rather than a keccak or
observation artifact. It does not generalize to other widths. Solang's
builtins documentation explicitly documents SCALE on Polkadot and the
endianness difference for `abi.encodePacked(uint16(...))`:
<https://solang.readthedocs.io/en/latest/language/builtins.html#abi-encoding-and-decoding>
(accessed 2026-12-04). Under `decisions.md`, this is a broad compatibility
candidate and not a strict compiler defect. The question is already documented,
and no upstream report has been submitted for this review.

### Wide shifts: reproducible semantic mismatch, related historical witness

The pilot finding is
`full/0/reports/d780d399cf735bdf.json`; its reduced spec is stored in
`full/0/findings.jsonl`. The minimized witness is recorded one-minimal under
the existing exact-earliest-signature predicate. It retains two initial
agreeing call/query pairs before the count-256 case. A fresh run removing those
prefix pairs still diverged on the final query: EVM returned `[0,0,0,0]`,
Polkadot `[1,1,1,1]`, with signature
`RETURN_MISMATCH|1|snapshot|typed(int64,uint64,int64,uint64)/typed≠typed`.
Thus the behavior is not dependent on the earlier agreeing steps. Its original
signature has point 5, so strict signature equality prevents the reducer from
removing those steps while retaining that identity. The local replay used
solc 0.8.33, Solang 0.3.5, anvil 1.7.1-dev, and substrate-contracts-node
0.42.0; report and spec are in
`findings/review-controls-20261204/wide-shift/`.

The pilot report and notebook supply contrasting counts 1 and 8 and an
operand-sign control. The reduced witness changed the original negative operand
to 1, however; the observed mismatch still supports a wide-count semantic
difference, but its reduced case does not alone demonstrate signed
sign-extension. The historical dossier has a related int256 right-shift by
256 witness with event and state corroboration. This is a rediscovery of
related behavior; common root cause and current upstream novelty are
unconfirmed. The historical dossier itself calls for current upstream review.
Keep this as one candidate family, not a new independent defect by signature.

### Blockhash: repeated compile-time compatibility evidence

Pilot cases across full and hybrid runs share
`COMPILE_ASYMMETRY|compile||solang-rejects`. Solang reports an unknown
`blockhash` function. They do not reach deployment, so they do not establish
runtime block-hash values or availability. Current Solang documentation
describes `blockhash(uint64)` and explicitly notes that it is unavailable on
Solana, but does not say it is unavailable on Polkadot:
<https://solang.readthedocs.io/en/latest/language/builtins.html#blockhash-uint64-block-returns-bytes32>
(accessed 2026-12-04). Treat the Polkadot restriction as an unresolved
compatibility/documentation discrepancy, not a confirmed defect or documented
limitation. Fresh compile-only controls remove `block.number` and use both a
`uint64` argument, as in the documentation, and a `uint256` argument. Solc
accepts both while Solang 0.3.5 reports an unknown `blockhash` function in
both. The specs and compiler output are in
`findings/review-controls-20261204/blockhash/`. No runtime behavior follows
from these controls. This family is not multiple independent findings.

### Other inspected candidate families

- Checked-overflow reports recur across runs and integer widths. They are
  related observations but need exact witness/control review before deciding
  whether they share a root cause.
- `inherited-overload-virtual-dispatch` in `full/1` is a harness-artifact
  candidate. With the committed dispatch fix, both original and minimized
  witnesses pass. For the original, both targets now return 27 and the getter
  returns 13. A local control using the former name-only encoding reproduces
  the archived Polkadot return 19 and getter 12 by selecting the one-argument
  selector. The historical report did not retain submitted calldata, so the
  exact original bytes are unavailable. Control source, metadata, and reports
  are in `findings/review-controls-20261204/overload-dispatch/`.
- The probe log contains invalid cases (including reserved identifier `apply`)
  and oracle-artifact cases (including Polkadot dry-run response handling).
  They must remain out of candidate yield even when the raw verdict is
  `DIVERGENCE`.

## Interpretation and implementation implications

**Observation:** full-search repeat 0 used 44 LLM calls, 88 oracle executions,
and 1.26 million ms elapsed against configured limits of 100 calls and 50
executions. Its recorded LLM cost was USD 2.5865, of which reflection and
triage accounted for about USD 1.99. The nine-run pilot as a whole has no human
review decisions and exceeded the configured oracle limit in every run.

**Interpretation:** the evidence supports preserving a distinction between
repeat confirmation, new boundary coverage, and a probe that resolves an
explicit mechanism question. It does not establish the revised search policy's
causal effect on useful yield: pilot evidence is unreviewed, budgets overran,
and profiles differed between template and other arms.

The current corpus code (`agent/src/agent/corpus.py`) treats an already-seen
semantic class as non-novel but returns `divergent`; `record_offspring` then
adds positive energy to that parent's selection weight. This pilot shows why
digest-only repetition should lose priority while preimage and shared-hash
controls remain eligible. It also shows the limit of class-only novelty:
`abi.encode` and `abi.encodePacked(uint16,...)` deserve separate unresolved
questions despite sharing a broad encoding label. Use evidence/question
progress, not signatures or names alone, to recognize useful follow-ups.

The exact signature contains the step point. That preserves strict witness
identity, but it couples reduction to the original sequence index. Do not
silently weaken this identity rule. Consider an explicit reduction predicate
that permits point renumbering only when kind, function, relation, and
observable mechanism remain the same, with replay and regression evidence;
otherwise report this as a constraint on strict-signature one-minimality.

## Control commands and checks

- Packed bytes and shared-input hash control used the command below. The saved
  run log records the complete command output and actual versions. Nix emitted
  bootstrap and download failures before entering the devshell; the oracle
  completed with exit 1, its divergence status.

  ```sh
  nix develop --offline --command bash -c \
    'solc --version; solang --version; anvil --version;
     substrate-contracts-node --version; uv --version;
     uv run --offline --locked --package solidity-diff-oracle \
       solidity-diff-oracle run \
       /tmp/opencode/uint16-control-20261204/spec.json \
       --workdir /tmp/opencode/uint16-control-20261204/work \
       --json /tmp/opencode/uint16-control-20261204/report.json \
       --md /tmp/opencode/uint16-control-20261204/report.md' \
    > /tmp/opencode/uint16-control-20261204/run.log 2>&1
  ```

- The two-step shift control returned exit 1 for its divergence.

  ```sh
  uv run --package solidity-diff-oracle solidity-diff-oracle run \
    /tmp/opencode/shift-review-20261204/spec.json \
    --json /tmp/opencode/shift-review-20261204/report.json \
    --workdir /tmp/opencode/shift-review-20261204/work --quiet
  ```

- Blockhash controls ran `solc --bin` and `solang compile --target polkadot`
  on each retained Solidity file. Exact argument lists, return codes and
  diagnostics are in `blockhash/compile-results.json`.

- Overload original and minimized specs were replayed through the oracle CLI.
  The current and former encoding paths were also exercised with the retained
  `overload-dispatch/control.py`. The current adapter passed, and the former
  encoding control produced the archived mismatch.

- The dispatch suite passed all 15 tests. It emitted the existing third-party
  `websockets.legacy` deprecation warning.

  ```sh
  nix develop -c uv run --package solidity-diff-oracle \
    pytest oracle/tests/test_polkadot_dispatch.py -q
  ```

## Remaining review and verification

- Add reviewed root-cause and diagnostic-progress decisions through the existing
  review schema; this note is not a substitute for structured per-case review.
- Independently confirm the documentation/version scope of the blockhash
  discrepancy and check whether the shift behavior has an exact upstream
  match before any report is submitted.
- Use the evidence to define focused regressions for family exhaustion,
  question progress, and signature-aware reduction. Empirical quality claims
  require a fresh, profile-aligned pilot with effective common budgets and
  human-reviewed outcomes.

No paid requests or upstream communications were made. The original pilot is
unchanged.
