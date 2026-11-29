"""Reference evidence regressions, with legacy behavior checked alongside."""

import json
from dataclasses import replace

import pytest

from oracle.accounts import LabelResolver, default_accounts
from oracle.compare import compare_step
from oracle.observations import compare_reference_step, logical_value
from oracle.report import render_markdown
from oracle.runner import DifferentialRunner, _earliest
from oracle.schema import ChainStateSnapshot, DryRunOutcome, StepChainResult, TxOutcome
from oracle.spec import ConstructorSpec, OracleConfig, StepSpec
from oracle.spec import TestSpec as Spec


def result(chain, value=None, storage=None, events=None):
    return StepChainResult(
        chain,
        DryRunOutcome("success", return_value=value, return_data_raw="0x"),
        TxOutcome("success", events=events or [], raw_events=[{"data": "0x1234"}]),
        ChainStateSnapshot(chain, storage=storage),
    )


def compare(evm, dot, kind="uint256", events=None, config=None):
    abi = [
        {
            "type": "function",
            "name": "get",
            "inputs": [],
            "outputs": [{"type": kind}],
        },
        *(events or []),
    ]
    return compare_reference_step(
        0,
        evm,
        dot,
        config or OracleConfig(),
        "get",
        0,
        abi,
        LabelResolver(default_accounts()),
    )


@pytest.mark.parametrize(
    ("evm_storage", "dot_storage"),
    [
        ({"0x00": "0x0102"}, {"0x01": "0x02", "0x02": "0x01"}),  # packing
        ({"0x00": "0x" + (128).to_bytes(32, "big").hex()}, {"0x01": "0x80"}),
        ({"0x00": "0x01"}, {}),  # stale tracked EVM slot
    ],
)
def test_storage_artifacts_are_diagnostic_and_raw_is_retained(evm_storage, dot_storage):
    evm = result("evm", 128, evm_storage)
    dot = result("polkadot", 128, dot_storage)
    assert [d.kind for d in compare_step(0, evm, dot, OracleConfig())] == [
        "STORAGE_MISMATCH"
    ]
    divergences, evidence = compare(evm, dot)
    assert divergences == []
    diagnostic = evidence["comparisons"][-1]
    assert diagnostic["outcome"] == "diagnostic"
    assert diagnostic["raw_equal"] is False
    assert diagnostic["encodings"]["polkadot"] == "scale-little-endian-cells"
    assert evm.to_dict()["state"]["storage"] == evm_storage
    assert dot.to_dict()["state"]["storage"] == dot_storage


@pytest.mark.parametrize(("a", "b"), [("0x", []), ("0x0102", [1, 2])])
def test_typed_bytes_representation_is_explained(a, b):
    evm, dot = result("evm", a), result("polkadot", b)
    divergences, evidence = compare(evm, dot, "bytes")
    assert divergences == []
    assert (
        evidence["values"][0]["return"]["value"]
        == evidence["values"][1]["return"]["value"]
    )
    assert evidence["comparisons"][1]["reason"] == "typed_representation_comparison"
    assert evm.dry_run.return_value == a
    assert dot.dry_run.return_value == b


def test_hex_and_integer_array_are_not_bytes_without_declared_bytes_type():
    evm, dot = result("evm", "0x0102"), result("polkadot", [1, 2])
    assert compare_step(0, evm, dot, OracleConfig()) == []  # historical heuristic
    divergences, evidence = compare(evm, dot, "uint16[]")
    assert divergences[0].kind == "RETURN_MISMATCH"
    assert evidence["comparisons"][1]["reason"] == "invalid_representation"


def test_invalid_equal_decodings_are_visible():
    divergences, evidence = compare(result("evm"), result("polkadot"), "bytes")
    assert divergences[0].kind == "RETURN_MISMATCH"
    assert evidence["comparisons"][1]["outcome"] == "different"


def test_nested_typed_arrays_and_structs():
    parameter = {"type": "tuple[]", "components": [{"name": "data", "type": "bytes"}]}
    labels = LabelResolver(default_accounts())
    assert logical_value([{"data": []}], parameter, labels) == [["0x"]]
    assert logical_value([["0x"]], parameter, labels) == [["0x"]]
    with pytest.raises(ValueError):
        logical_value([True], {"type": "bytes"}, labels)


def test_address_labels_and_unknown_addresses_preserve_encoding():
    from substrateinterface import Keypair

    labels = LabelResolver(default_accounts())
    keypair = Keypair.create_from_uri("//Bob")
    labels.register_ss58("alice", keypair.ss58_address)
    parameter = {"type": "address"}
    assert (
        logical_value(labels.accounts["alice"].evm_address, parameter, labels)
        == "$alice"
    )
    assert logical_value(keypair.ss58_address, parameter, labels) == "$alice"
    assert logical_value(list(keypair.public_key), parameter, labels) == "$alice"
    assert logical_value("0x" + "00" * 20, parameter, labels) == "$zero"
    assert logical_value("0x" + "00" * 32, parameter, labels) == "$zero"
    assert logical_value("0x" + "12" * 20, parameter, labels) != logical_value(
        "0x" + "12" * 32, parameter, labels
    )


def event(value):
    return {"name": "A", "args": [{"name": "data", "value": value}]}


EVENT_ABI = [
    {
        "type": "event",
        "name": "A",
        "inputs": [{"name": "data", "type": "bytes", "indexed": True}],
    }
]


def test_indexed_topic_difference_remains_visible_with_raw_events():
    evm = result("evm", 1, events=[event("0x" + "ab" * 32)])
    dot = result("polkadot", 1, events=[event([1, 2])])
    divergences, evidence = compare(evm, dot, events=EVENT_ABI)
    assert [d.kind for d in divergences] == ["EVENT_MISMATCH"]
    comparison = next(c for c in evidence["comparisons"] if c["signal"] == "events")
    assert comparison == {
        "signal": "events",
        "outcome": "different",
        "reason": "indexed_topic_representation",
    }
    assert evm.to_dict()["tx"]["raw_events"] == [{"data": "0x1234"}]


def test_repeated_event_payload_difference_is_not_suppressed():
    abi = [{**EVENT_ABI[0], "inputs": [{"name": "data", "type": "uint256"}]}]
    evm = result("evm", 1, events=[event(1), event(2), event(3)])
    dot = result("polkadot", 1, events=[event(3), event(3), event(3)])
    divergences, _ = compare(evm, dot, events=abi)
    assert divergences[0].signature == "EVENT_MISMATCH|0|get|args"


def test_plain_event_bytes_are_typed_and_disabled_events_stay_disabled():
    abi = [{**EVENT_ABI[0], "inputs": [{"name": "data", "type": "bytes"}]}]
    evm, dot = (
        result("evm", 1, events=[event("0x")]),
        result("polkadot", 1, events=[event([])]),
    )
    assert compare(evm, dot, events=abi)[0] == []
    dot.tx.events = [event([1])]
    assert compare(evm, dot, events=abi)[0][0].kind == "EVENT_MISMATCH"
    assert compare(evm, dot, events=abi, config=OracleConfig(events=False))[0] == []


def test_reference_signature_survives_value_and_array_length_reduction():
    signatures = []
    for a, b in [([255, 9], [254, 9]), ([1], [0])]:
        divergences, _ = compare(result("evm", a), result("polkadot", b), "uint256[]")
        signatures.append(_earliest(divergences))
    assert (
        signatures[0]
        == signatures[1]
        == {
            "point": 0,
            "signature": "RETURN_MISMATCH|0|get|typed(uint256[])/typed≠typed",
        }
    )


@pytest.mark.slow
def test_reference_observations_through_runner_and_json_replay(tmp_path):
    source = """pragma solidity >=0.8.0;
contract C {
    uint8 public a;
    uint8 public b;
    event E(bytes data);
    event A(uint256 value);
    function set() public {
        a = 128; b = 2; emit E(""); emit A(1); emit A(2); emit A(3);
    }
    function empty() public pure returns (bytes memory) { return ""; }
    function textBytes() public pure returns (bytes memory) { return "0x12"; }
    function pair() public pure returns (uint8, bytes memory) { return (1, "0x12"); }
    function array() public pure returns (uint8[] memory) {
        uint8[] memory values = new uint8[](2);
        values[0] = 128; values[1] = 2; return values;
    }
    struct S { uint8 n; bytes data; }
    function record() public pure returns (S memory) { return S(1, "0x12"); }
    function who() public view returns (address) { return msg.sender; }
}
"""
    spec = Spec(
        "reference-observations",
        source,
        "C",
        ConstructorSpec(),
        [
            StepSpec("call", "set"),
            StepSpec("query", "a"),
            StepSpec("query", "b"),
            StepSpec("query", "empty"),
            StepSpec("query", "textBytes"),
            StepSpec("query", "pair"),
            StepSpec("query", "array"),
            StepSpec("query", "record"),
            StepSpec("query", "who", sender="alice"),
        ],
        profile="reference",
    )
    report = DifferentialRunner(spec, workdir=tmp_path / "first").run()
    assert report["verdict"] == "PASS", report["divergences"]
    assert report["steps"][0]["evm"]["tx"]["raw_events"]
    assert report["steps"][0]["polkadot"]["tx"]["raw_events"]
    tx = report["steps"][0]["polkadot"]["tx"]
    assert tx["raw_events"][1]["data_hex"] == "0x" + (1).to_bytes(32, "little").hex()
    assert [e["args"][0]["value"] for e in tx["events"][1:]] == [3, 3, 3]
    assert [e["args"][0]["value"] for e in tx["decoded_observations"][1:]] == [1, 2, 3]
    assert report["steps"][3]["polkadot"]["dry_run"]["return_value"] == ""
    assert (
        report["steps"][4]["observations"]["values"][1]["return"]["value"]
        == "0x30783132"
    )
    assert (
        report["steps"][-1]["observations"]["values"][1]["return"]["value"] == "$alice"
    )
    serialized = json.loads(json.dumps(report))
    assert serialized["steps"][0]["observations"] == report["steps"][0]["observations"]
    assert "reference" in render_markdown(serialized)
    assert "independent_event_payload_decode" in render_markdown(serialized)
    legacy = DifferentialRunner(
        replace(spec, profile="legacy"), workdir=tmp_path / "legacy"
    ).run()
    assert any(d["kind"] == "STORAGE_MISMATCH" for d in legacy["divergences"])
    assert "observations" not in legacy["steps"][0]
