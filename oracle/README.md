# solidity-diff-oracle

An **on-chain differential testing oracle** for Solidity compilers. It compiles
the same Solidity source with **solc** (EVM target) and **solang** (Polkadot /
pallet-contracts WASM target), deploys both artifacts on real local chain
nodes, replays an identical sequence of transactions against both, and reports
any divergence in observable behavior.

| Side | Compiler | Artifact | Chain |
|------|----------|----------|-------|
| A ("evm") | `solc` | EVM bytecode | `anvil` (Foundry) local EVM node |
| B ("polkadot") | `solang --target polkadot` | WASM (pallet-contracts) | `substrate-contracts-node` |

Everything executes **on-chain**: each `call` step is a real, committed
transaction on both nodes. Read-only `query` steps are dry-runs
(`eth_call` on EVM, `ContractsApi.call` runtime API on Polkadot).

## Layout

```
oracle/
├── pyproject.toml          # UV project (web3, substrate-interface)
├── src/oracle/
│   ├── cli.py              # `solidity-diff-oracle run <spec.json>`
│   ├── spec.py             # test-environment spec schema + validation
│   ├── schema.py           # block-state schema + outcome types
│   ├── compilers.py        # solc / solang drivers
│   ├── wasmutil.py         # strips solang's soroban_* exports (pallet-contracts compat)
│   ├── scalemini.py        # minimal SCALE codec for ContractsApi.call
│   ├── accounts.py         # well-known account labels ($deployer/$alice/...)
│   ├── chains/
│   │   ├── base.py         # ChainAdapter interface + node process management
│   │   ├── evm.py          # anvil adapter
│   │   └── polkadot.py     # substrate-contracts-node adapter
│   ├── runner.py           # orchestration: compile -> deploy -> steps
│   ├── compare.py          # oracle comparator + divergence classes
│   ├── signature.py        # divergence signatures (witness identity)
│   └── report.py           # JSON + Markdown reports
├── examples/               # ready-to-run test environments
└── tests/                  # pytest smoke tests (spawn both nodes)
```

## Quick start

All binaries are provided by the flake devshell at the repo root
(`solc`, `solang`, `anvil`, `substrate-contracts-node`, `uv`). Python
dependencies are managed by a UV workspace rooted at the repo root
(`oracle` is a workspace member; single `uv.lock` + `.venv` at the root):

```bash
nix develop                  # enter the devshell (repo root)
uv sync                      # install workspace python deps (UV)
uv run --package solidity-diff-oracle solidity-diff-oracle \
    run oracle/examples/counter.json --md report.md
```

Running from inside `oracle/` works too (`uv` walks up to the workspace root):
`cd oracle && uv run solidity-diff-oracle run examples/counter.json`.

Exit code is `0` when the two chains behave identically (verdict `PASS`),
`1` when a divergence is found.

Run the tests:

```bash
uv run --package solidity-diff-oracle pytest oracle/tests/   # or: cd oracle && uv run pytest tests/
```

## Test-environment spec

A test environment is a single JSON file:

```json
{
  "name": "counter-basic",
  "source_file": "counter.sol",            // or inline: "solidity": "contract C {...}"
  "contract": "counter",
  "constructor": { "args": [7] },          // "name" optional (default: solang "new")
  "solc":   { "optimizer": false, "optimizer_runs": 200, "evm_version": "..." },
  "solang": { "opt_level": "default" },    // none | less | default | aggressive
  "oracle": {
    "storage": "count",                    // count | exact | off
    "events": true,
    "revert_reasons": true,
    "gas": false
  },
  "profile": "legacy",
  "assessments": {
    "<divergence-signature>": {
      "reason": "documented_target_limitation",
      "note": "evidence for the human adjudication"
    }
  },
  "steps": [
    { "action": "query", "function": "count" },
    { "action": "call", "function": "inc", "args": [5], "sender": "alice", "value": 0 }
  ]
}
```

Step fields:

- `action`: `call` = committed transaction (state changes, events, storage are
  recorded; a dry run is also performed to capture the return value);
  `query` = read-only dry run, no block is produced.
- `function`: Solidity function name (overloads are disambiguated by arity).
- `args`: positional JSON arguments. `"$label"` resolves to a well-known
  account address (`$deployer`, `$alice`, `$bob`, `$charlie`, `$contract`).
  `0x..` strings become bytes for `bytes*` params.
- `sender`: account label (default `deployer`).
- `value`: native units sent along (wei on EVM, planck on Polkadot).

### Reference profile and candidate assessments

`profile` is `legacy` (the default, preserving existing specifications) or
`reference` (standard Solidity as implemented by solc/EVM, compared with
Solang/Polkadot). New campaign specifications should opt into `reference`;
old replay inputs remain `legacy`. Legacy comparison rules and signatures are
preserved. The reference profile uses the typed observations described below.

Optional `assessments` is keyed by divergence `signature` and records a
human-reviewed `reason` plus an optional `note`. Valid reasons are
`compiler_semantic_defect`, `documented_target_limitation`,
`undocumented_compatibility_gap`, `oracle_artifact`,
`invalid_or_unexercisable_probe`, and `execution_or_harness_error`.
Unassessed divergences are labeled `unclassified`; they are never silently
adjudicated from their kind. Reports retain all raw divergences and expose
`candidate_metrics`: broad candidates count compiler defects, documented
target limitations, and undocumented compatibility gaps; strict compiler
defects count only `compiler_semantic_defect`. These are divergence-instance
counts, not deduplicated root-cause clusters.

The reference is standard Solidity/solc-EVM behavior. Checked arithmetic,
ABI values, rollback, getters/state, events, raw storage, addresses, bytes,
environment values, reentrancy, and value transfers are compared using the
signals described below. Legacy raw storage uses the configured normalization
mode. Reference raw storage is diagnostic evidence.
Gas/weight is excluded by default because the models are incomparable, and
block metadata/balances are trace-only. A documented Polkadot limitation is
still a broad candidate but is excluded from the strict compiler-defect
metric. Artifacts, invalid probes, and harness errors remain visible but are
not broad candidates.

## Block-state schema

Each chain adapter fills in the same oracle-defined snapshot after every
committed transaction:

```json
{
  "chain": "evm",
  "block":    { "number": 3, "hash": "0x..", "timestamp": 1730000000 },
  "contract": { "address": "0x..", "balance": "1000000000000", "nonce": 0 },
  "storage":  { "0x<slot-or-key>": "0x<value>" }
}
```

Notes per chain:

- **EVM** — storage is the *cumulative* set of slots ever written by the
  contract (via `debug_traceTransaction` with `prestateTracer`/`diffMode`;
  anvil does not implement `debug_storageRangeAt`). Slot keys are 32-byte.
- **Polkadot** — storage is the *full* contract child-trie
  (`Contracts.ContractInfoOf.trie_id` -> `childstate_getKeys`/`getStorage`).
  Keys/values are raw bytes (SCALE-encoded values).

Block metadata (number/hash/timestamp) and balances are recorded for
traceability but are **never** part of the oracle comparison: chains differ in
units, fee models and block cadence by design.

## What the oracle compares

For every step, both sides are reduced to a comparable form and checked:

| Signal | Source | Compared |
|--------|--------|----------|
| compile success | solc / solang exit + diagnostics | always (`COMPILE_ASYMMETRY`) |
| deploy status | deploy tx receipt / instantiate extrinsic | always (`DEPLOY_MISMATCH`) |
| dry-run status | `eth_call` / `ContractsApi.call` | always (`STATUS_MISMATCH`); pallet dry-run module errors suppressed when the committed tx agrees with EVM |
| return value | ABI-decoded outputs / SCALE-decoded per metadata | on success (`RETURN_MISMATCH`); identical byte content in different serializations (hex vs `Vec<u8>` int list) is not a divergence |
| revert reason | `Error(string)`/`Panic(uint256)` / solang `0x08c379a0`+SCALE | on revert (`REASON_MISMATCH`, opt-out) |
| tx status | receipt.status / extrinsic success | always (`TX_STATUS_MISMATCH`); error-vs-revert (both rejected) is not a divergence |
| events | decoded logs / decoded `ContractEmitted` | opt-out (`EVENT_MISMATCH`) |
| storage | snapshot maps | `count`/`exact`/`off` (`STORAGE_MISMATCH`) |
| gas | receipt gasUsed / weight ref_time | opt-in only (`GAS_MISMATCH`) |

Values are normalized before comparison: bytes become `0x` hex, big integers
stay exact, and known addresses are reverse-mapped to their `$labels` so an
address returned on both chains compares equal regardless of the 20-byte
(EVM) vs 32-byte (AccountId32) representation.

### Storage comparison modes

- `count` (default): compare the sorted multiset of non-zero storage values,
  each canonicalized as a signed integer in the chain's native byte order
  (EVM words are 32-byte big-endian; pallet-contracts cells are SCALE
  little-endian). Entry counts are recorded in the divergence payload as
  context but never compared, so slot-packing layout differences that only
  change the count do not fire. Known limitations: a word holding several
  tightly packed fields compares as a single integer (still a divergence if
  the fields are separate cells on the other chain), and an unsigned value
  ≥ 2^(8n-1) in a narrow Polkadot cell reads as negative while the same
  value in a 32-byte EVM word reads positive.
- `exact`: raw key->value map equality (only meaningful for same-target setups).
- `off`: storage is recorded in the report but not compared.

### Reference-profile observations

Reference reports add `steps[i].observations` alongside the original outcomes.
The solc ABI supplies the declared return and event types. Typed values cover
integers, booleans, strings, bytes, addresses, arrays, and tuples/structs.
Explicit getter/query steps and function returns provide logical state evidence.
State coverage depends on the queries included in the specification.

Each observation retains its ABI types, encoding, logical value, and decoding
reason. Each signal comparison records an outcome and reason, including disabled
or unavailable signals. Markdown reports show these comparison labels. Original
decoded returns/events, raw return data, and raw storage stay in the JSON report.
Transactions also retain `raw_events`, including EVM topics/data and Polkadot
event records with byte-preserving `data_hex` when available.

The reference profile treats storage snapshots and their configured summaries
as diagnostics in every storage mode. Packing, signed-cell rendering, and stale
tracked slots can differ independently of getter values. Storage diagnostics
include both summaries, native encodings, and raw-map equality. They do not
produce reference-profile `STORAGE_MISMATCH` divergences.

Polkadot `decoded_observation` and `decoded_observations` retain byte-preserving
SCALE values and independently decoded event payloads. This handles empty byte
vectors rendered as `""` and UTF-8 byte content that starts with `0x`. Known
addresses map through the existing account labels, and zero addresses map to
`$zero`. Unknown native addresses retain their full encoding and width.

`substrate-interface` 1.8.1 shares mutable argument metadata among repeated
`ContractEvent` instances. Independently decoding retained payloads avoids
repeating the final event's arguments. The comparison reason
`independent_event_payload_decode` exposes this correction while retaining the
legacy decoded list. Genuine independently decoded payload differences still
produce `EVENT_MISMATCH`.

Dynamic indexed EVM event arguments are hashes. Polkadot decoded arguments
retain their target representation. These observations carry
`indexed_topic_representation`; differing representations remain divergences,
and uninterpretable equal representations are marked inconclusive. Invalid
typed returns remain visible as divergences.

## Divergence kinds

`COMPILE_ASYMMETRY`, `DEPLOY_MISMATCH`, `STATUS_MISMATCH`, `RETURN_MISMATCH`,
`REASON_MISMATCH`, `TX_STATUS_MISMATCH`, `EVENT_MISMATCH`, `STORAGE_MISMATCH`,
`GAS_MISMATCH` (opt-in).

### Divergence signatures

Every divergence carries a **signature** — a stable, value-free identity for
"same bug" (`oracle/src/oracle/signature.py`):

    signature = "<kind>|<point>|<function-or-empty>|<relation>"

`point` is `compile`, `deploy`, or the step index; `relation` is a per-kind
*structural* descriptor of the two normalized payloads (status pair, return
type-shape pair, reason-class pair, first structural event difference,
storage mode tag) — deliberately not the values themselves. The report's
`earliest_divergence` field (point + signature) identifies the causal head
of a witness; the agent's dedup and reduction are defined over it.

Reference return signatures use `typed(<ABI-output-types>)/<decoding-reasons>`
as their relation. Argument values and dynamic-array lengths can shrink while
this identity stays stable. Storage diagnostics cannot become the earliest
reference divergence. Other kinds reuse the existing structural signatures.

## Execution modes

The top-level spec field `"execution": "on-chain" | "dry-run-only"` (default
`on-chain`) selects whether call steps commit transactions. In
`dry-run-only` mode deployment still happens for real (nothing else is
callable), but every step executes as a dry-run against post-deploy state —
state never evolves and multi-step sequences degrade to "all steps see
identical initial state". This is the RQ4 baseline
(`agent/tools/offline_contrast.py`); the report records the mode.

## Multi-version solang

`flake.nix` exposes `packages.solang_0_3_0 … solang_0_3_5` (prebuilt upstream
binaries); the devShell keeps the latest as the default `solang`. Point the
oracle at another version with the `ORACLE_SOLANG_BIN` environment variable
(keeps the spec schema clean). solang ≤ 0.3.1 predates the `--target
polkadot` rename; the driver retries with `--target substrate` on that
specific CLI error. Per-version compatibility with the current
substrate-contracts-node is probed by `agent/tools/solang_compat.py` into
`agent/data/version_matrix.json`.

## Report

- JSON (always written; default `<workdir>/report.json`): full fidelity —
  per-step dry-run outcome, tx outcome, and chain state snapshot for both
  chains, plus the flat divergence list and the verdict.
- Markdown (`--md report.md`): summary tables for humans.

### Timing trace

Every report carries an elapsed-time trace (wall-clock milliseconds, plus a
UTC `started_at` timestamp):

- `timing.total_ms`, `timing.started_at`, `timing.started_epoch`,
  `timing.nodes.<chain>.{start_ms, stop_ms}`
- `compile.<solc|solang>.elapsed_ms`, `deploy.<chain>.elapsed_ms`
- per step: `steps[i].timing.<chain>.{dry_run_ms, tx_ms, snapshot_ms}` and
  `steps[i].timing.<chain>_total_ms`

Timing is recorded for traceability and cost analysis only; it is **never**
part of the oracle comparison (same rule as block metadata and balances).

## Known limitations / intentional quirks

- solang v0.3.5 emits `soroban_*` function exports even for the Polkadot
  target; pallet-contracts rejects those, so the oracle strips non-`deploy`/
  `call` function exports from the WASM before upload (see `wasmutil.py`).
- `scalecodec`'s `ContractCallFlags` registry is stale (no REVERT bit), so the
  Polkadot dry-run uses a hand-rolled SCALE codec for `ContractsApi.call`
  (see `scalemini.py`); revert = raw flag bit 0.
- Gas is never compared by default: the EVM gas model and the Substrate weight
  model are incomparable.
- `value` uses each chain's smallest native unit; there is no exchange-rate
  mapping (chains are independent dev networks).
