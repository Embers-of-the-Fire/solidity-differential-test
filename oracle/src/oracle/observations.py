"""Typed reference-profile evidence layered over the existing comparator."""

from __future__ import annotations

from dataclasses import replace
from typing import Any

from eth_utils.abi import collapse_if_tuple
from scalecodec.utils.ss58 import ss58_decode

from .accounts import LabelResolver
from .compare import _divergence, _storage_summary, compare_step
from .schema import StepChainResult, norm_value
from .signature import format_signature
from .spec import OracleConfig


def logical_value(value: Any, parameter: dict, labels: LabelResolver) -> Any:
    """Interpret decoded data only under its declared Solidity ABI type.

    Invalid or unknown representations stay visible, including unmapped native
    addresses. Recursive handling covers arrays and ABI tuples/structs.
    """
    kind = parameter["type"]
    if kind.endswith("]"):
        element, length = kind.rsplit("[", 1)
        if element == "uint8" and isinstance(value, str) and value.startswith("0x"):
            value = list(bytes.fromhex(value[2:]))
        if not isinstance(value, (list, tuple)):
            raise ValueError("array representation")
        if length != "]" and len(value) != int(length[:-1]):
            raise ValueError("array length")
        return [logical_value(v, {**parameter, "type": element}, labels) for v in value]
    if kind == "tuple":
        components = parameter["components"]
        if isinstance(value, dict):
            value = [value[c["name"]] for c in components]
        if not isinstance(value, (list, tuple)) or len(value) != len(components):
            raise ValueError("tuple representation")
        return [
            logical_value(v, c, labels) for v, c in zip(value, components, strict=True)
        ]
    if kind.startswith("bytes"):
        if isinstance(value, str) and value.startswith("0x"):
            raw = bytes.fromhex(value[2:])
        elif isinstance(value, (bytes, bytearray)) or (
            isinstance(value, list)
            and all(type(v) is int and 0 <= v <= 255 for v in value)
        ):
            raw = bytes(value)
        else:
            raise ValueError("bytes representation")
        if kind != "bytes" and len(raw) != int(kind[5:]):
            raise ValueError("bytes width")
        return "0x" + raw.hex()
    if kind == "address":
        relabeled = labels.relabel(value)
        if isinstance(relabeled, str) and relabeled.startswith("$"):
            return relabeled
        # SCALE AccountId may decode as SS58, hex, or a byte vector.
        if isinstance(value, list):
            value = logical_value(value, {"type": "bytes32"}, labels)
        if isinstance(value, str):
            if value.startswith("0x"):
                raw = bytes.fromhex(value[2:])
                if len(raw) not in (20, 32):
                    raise ValueError("address width")
                native = "0x" + raw.hex()
            else:
                native = "0x" + ss58_decode(value)
            for address, label in {
                **labels._ss58_to_label,
                **labels._contract_labels,
            }.items():
                if not address.startswith("0x") and ss58_decode(address) == native[2:]:
                    return label
            if not any(bytes.fromhex(native[2:])):
                return "$zero"
            return labels.relabel(native)
        raise ValueError("address representation")
    if kind.startswith(("uint", "int")):
        if type(value) is not int:
            raise ValueError("integer representation")
        signed = kind.startswith("int")
        width = int((kind[3:] if signed else kind[4:]) or "256")
        lower = -(2 ** (width - 1)) if signed else 0
        upper = 2 ** (width - int(signed))
        if not lower <= value < upper:
            raise ValueError("integer range")
    elif kind == "bool":
        if type(value) is not bool:
            raise ValueError("boolean representation")
    elif kind == "string":
        if not isinstance(value, str):
            raise ValueError("string representation")
    else:
        raise ValueError("unsupported ABI type")
    return value


def _returns(result: StepChainResult, outputs: list[dict], labels: LabelResolver):
    raw = (
        result.dry_run.decoded_observation["value"]
        if result.dry_run.decoded_observation is not None
        else result.dry_run.return_value
    )
    if result.dry_run.status != "success":
        return raw, "unavailable"
    try:
        if not outputs:
            if raw is not None:
                raise ValueError("unexpected return")
            return None, "typed"
        if len(outputs) == 1:
            return logical_value(raw, outputs[0], labels), "typed"
        if not isinstance(raw, (list, tuple)) or len(raw) != len(outputs):
            raise ValueError("return arity")
        return [
            logical_value(v, p, labels) for v, p in zip(raw, outputs, strict=True)
        ], "typed"
    except (ValueError, TypeError, KeyError):
        return raw, "invalid_representation"


def _events(events: list[dict], abi: list[dict], labels: LabelResolver):
    logical = []
    reason = "typed"
    for event in events:
        matches = [
            e
            for e in abi
            if e.get("type") == "event" and e["name"] == event.get("name")
        ]
        if len(matches) != 1:
            logical.append(event)
            reason = "unknown_event"
            continue
        parameters = matches[0]["inputs"]
        try:
            if len(event.get("args", [])) != len(parameters):
                raise ValueError("event arity")
            args = []
            for argument, parameter in zip(event["args"], parameters, strict=True):
                kind = parameter["type"]
                if parameter.get("indexed") and (
                    kind in ("bytes", "string", "tuple") or "[" in kind
                ):
                    # EVM supplies a hash while Polkadot supplies a decoded value.
                    # Keep both representations and expose the comparison limit.
                    value = argument["value"]
                    reason = "indexed_topic_representation"
                else:
                    value = logical_value(argument["value"], parameter, labels)
                args.append({**argument, "value": value})
            logical.append({**event, "args": args})
        except (ValueError, TypeError, KeyError):
            logical.append(event)
            reason = "invalid_representation"
    return logical, reason


def compare_reference_step(
    index: int,
    evm: StepChainResult,
    polkadot: StepChainResult,
    config: OracleConfig,
    function: str,
    nargs: int,
    abi: list[dict],
    labels: LabelResolver,
) -> tuple[list, dict]:
    """Reuse status/signature logic with typed values and diagnostic storage."""
    matches = [
        e
        for e in abi
        if e.get("type") == "function"
        and e["name"] == function
        and len(e.get("inputs", [])) == nargs
    ]
    outputs = matches[0].get("outputs", []) if len(matches) == 1 else None
    observations = []
    normalized = []
    for result in (evm, polkadot):
        value, reason = (
            _returns(result, outputs, labels)
            if outputs is not None
            else (result.dry_run.return_value, "ambiguous_abi")
        )
        raw_events = []
        if result.tx:
            raw_events = (
                result.tx.decoded_observations
                if result.tx.decoded_observations is not None
                else result.tx.events
            )
        events, event_reason = _events(raw_events, abi, labels)
        observations.append(
            {
                "chain": result.chain,
                "return": {
                    "types": outputs,
                    "value": norm_value(value),
                    "reason": reason,
                    "encoding": "evm-abi" if result.chain == "evm" else "scale",
                },
                "events": {
                    "value": norm_value(events),
                    "reason": event_reason,
                    "types": [e for e in abi if e.get("type") == "event"],
                    "encoding": "evm-topics-and-abi"
                    if result.chain == "evm"
                    else "scale",
                    "independent_decode_changed": bool(
                        result.tx and raw_events != result.tx.events
                    ),
                },
            }
        )
        normalized.append(
            replace(
                result,
                dry_run=replace(result.dry_run, return_value=value),
                tx=replace(result.tx, events=events) if result.tx else None,
            )
        )
    typed_evm, typed_dot = normalized
    divs = compare_step(
        index, typed_evm, typed_dot, replace(config, storage="off"), function
    )
    returns = [o["return"] for o in observations]
    if (
        evm.dry_run.status == polkadot.dry_run.status == "success"
        and (
            returns[0]["value"] != returns[1]["value"]
            or any(r["reason"] != "typed" for r in returns)
        )
        and not any(d.kind == "RETURN_MISMATCH" for d in divs)
    ):
        divs.insert(
            0,
            _divergence(
                "RETURN_MISMATCH",
                index,
                index,
                function,
                "typed return observation differs or cannot be interpreted",
                returns[0],
                returns[1],
            ),
        )
    for divergence in divs:
        if divergence.kind == "RETURN_MISMATCH":
            # ABI types stay fixed when arguments or dynamic arrays shrink.
            types = (
                ",".join(collapse_if_tuple(p) for p in outputs)
                if outputs is not None
                else "unknown"
            )
            divergence.signature = format_signature(
                divergence.kind,
                index,
                function,
                f"typed({types})/{returns[0]['reason']}≠{returns[1]['reason']}",
            )
    results = []
    kinds = {
        "status": "STATUS_MISMATCH",
        "return": "RETURN_MISMATCH",
        "revert_reason": "REASON_MISMATCH",
        "transaction_status": "TX_STATUS_MISMATCH",
        "events": "EVENT_MISMATCH",
        "gas": "GAS_MISMATCH",
    }
    for signal, kind in kinds.items():
        enabled = signal not in ("events", "gas", "transaction_status") or (
            evm.tx is not None and polkadot.tx is not None
        )
        if signal == "events":
            enabled = enabled and config.events
        if signal == "gas":
            enabled = enabled and config.gas
        if signal == "revert_reason":
            enabled = (
                config.revert_reasons
                and evm.dry_run.status == polkadot.dry_run.status == "revert"
            )
        if signal == "return":
            enabled = evm.dry_run.status == polkadot.dry_run.status == "success"
        reason = "logical_equal"
        outcome = "different" if any(d.kind == kind for d in divs) else "equal"
        if not enabled:
            outcome, reason = "unavailable", "disabled_or_unavailable"
        elif signal in ("return", "events"):
            reasons = [o[signal]["reason"] for o in observations]
            reason = next(
                (r for r in reasons if r != "typed"), "typed_value_comparison"
            )
            if reason != "typed_value_comparison" and outcome == "equal":
                outcome = "inconclusive"
            elif signal == "events" and any(
                o["events"]["independent_decode_changed"] for o in observations
            ):
                reason = "independent_event_payload_decode"
            elif signal == "return" and (
                returns[0]["value"] != norm_value(evm.dry_run.return_value)
                or returns[1]["value"] != norm_value(polkadot.dry_run.return_value)
            ):
                reason = "typed_representation_comparison"
        elif signal == "status" and evm.dry_run.status != polkadot.dry_run.status:
            reason = (
                "dry_run_dispatch_artifact"
                if outcome == "equal"
                else "status_difference"
            )
        elif signal == "transaction_status" and evm.tx.status != polkadot.tx.status:
            reason = (
                "rejection_equivalent" if outcome == "equal" else "status_difference"
            )
        elif outcome == "different":
            reason = "value_difference"
        results.append({"signal": signal, "outcome": outcome, "reason": reason})
    storage = [
        _storage_summary(r.state.storage if r.state else None, config.storage, order)
        for r, order in zip((evm, polkadot), ("big", "little"), strict=True)
    ]
    results.append(
        {
            "signal": "storage",
            "outcome": "diagnostic",
            "reason": "raw_storage_layout_not_logical_state",
            "mode": config.storage,
            "evm": storage[0],
            "polkadot": storage[1],
            "raw_equal": (
                evm.state.storage == polkadot.state.storage
                if evm.state
                and polkadot.state
                and evm.state.storage is not None
                and polkadot.state.storage is not None
                else None
            ),
            "encodings": {
                "evm": "big-endian-words",
                "polkadot": "scale-little-endian-cells",
            },
        }
    )
    return divs, {"values": observations, "comparisons": results}
