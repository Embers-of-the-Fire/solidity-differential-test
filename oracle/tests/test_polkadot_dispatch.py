"""Exact metadata dispatch for overloaded Polkadot messages."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from scalecodec.base import RuntimeConfigurationObject, ScaleBytes
from scalecodec.type_registry import load_type_registry_preset
from substrateinterface import Keypair
from substrateinterface.contracts import ContractMetadata

from oracle.accounts import LabelResolver, default_accounts
from oracle.chains.polkadot import ContractsNodeChain
from oracle.runner import DifferentialRunner
from oracle.spec import ConstructorSpec, StepSpec
from oracle.spec import TestSpec as Spec


def message(selector, types, return_type):
    return {
        "label": "choose",
        "selector": selector,
        "args": [
            {"label": f"arg{i}", "type": {"type": kind}} for i, kind in enumerate(types)
        ],
        "returnType": None if return_type is None else {"type": return_type},
    }


SHORT = message("0x11223344", ["u8"], "u16")
LONG = message("0xaabbccdd", ["u16", "bool"], "bool")


@pytest.fixture
def chain(tmp_path, monkeypatch):
    runtime = RuntimeConfigurationObject()
    runtime.update_type_registry(load_type_registry_preset("core"))
    substrate = Mock()
    substrate.encode_scale.side_effect = lambda type_string, value: (
        runtime.create_scale_object(type_string).encode(value)
    )
    substrate.create_scale_object.side_effect = runtime.create_scale_object
    metadata = Mock()
    metadata.substrate = substrate
    metadata.metadata_dict = {"spec": {"messages": [SHORT, LONG]}}
    metadata.get_type_string_for_metadata_type.side_effect = lambda kind: kind
    metadata.generate_message_data.side_effect = lambda name, args: (
        ContractMetadata.generate_message_data(metadata, name, args)
    )
    metadata.get_return_type_string_for_message.side_effect = lambda name: (
        ContractMetadata.get_return_type_string_for_message(metadata, name)
    )
    adapter = ContractsNodeChain(tmp_path, LabelResolver(default_accounts()))
    adapter.substrate = substrate
    adapter.contract = SimpleNamespace(metadata=metadata)
    keypair = Keypair.create_from_uri("//Alice")
    adapter._keypairs["deployer"] = keypair
    adapter.address = keypair.ss58_address
    monkeypatch.setattr(
        "oracle.chains.polkadot.decode_contract_exec_result",
        lambda raw: {
            "debug_message": "",
            "result": {"Ok": {"flags": 0, "data": substrate.return_data}},
        },
    )
    substrate.rpc_request.return_value = {"result": "0x"}
    return adapter


@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize(
    ("args", "encoded", "return_data", "expected"),
    [
        ([7], "0x1122334407", "0x3412", 0x1234),
        ([513, True], "0xaabbccdd010201", "0x01", True),
    ],
)
def test_dry_run_uses_selected_selector_arguments_and_return_type(
    chain, monkeypatch, reverse, args, encoded, return_data, expected
):
    if reverse:
        chain.contract.metadata.metadata_dict["spec"]["messages"].reverse()
    encode_call = Mock(return_value=b"runtime-call")
    monkeypatch.setattr("oracle.chains.polkadot.encode_contracts_api_call", encode_call)
    chain.substrate.return_data = return_data
    result = chain.dry_run(StepSpec("query", "choose", args))
    assert result.status == "success"
    assert result.return_value == expected
    assert result.decoded_observation == {"value": expected}
    assert encode_call.call_args.kwargs["input_data"] == bytes(ScaleBytes(encoded).data)
    chain.contract.metadata.generate_message_data.assert_not_called()
    chain.contract.metadata.get_return_type_string_for_message.assert_not_called()


@pytest.mark.parametrize("operation", ["dry_run", "transact"])
@pytest.mark.parametrize("ambiguous", [False, True])
def test_invalid_resolution_returns_error_before_rpc(chain, operation, ambiguous):
    messages = chain.contract.metadata.metadata_dict["spec"]["messages"]
    messages[:] = [SHORT, {**SHORT, "selector": "0x55667788"}] if ambiguous else []
    result = getattr(chain, operation)(StepSpec("call", "choose", [7]))
    assert result.status == "error"
    assert "choose" in result.error and "1 args" in result.error
    assert ("ambiguous" if ambiguous else "not in metadata") in result.error
    chain.substrate.rpc_request.assert_not_called()
    chain.substrate.compose_call.assert_not_called()
    chain.substrate.submit_extrinsic.assert_not_called()


def test_non_overloaded_void_message(chain):
    chain.contract.metadata.metadata_dict["spec"]["messages"] = [
        message("0x01020304", [], None)
    ]
    chain.substrate.return_data = "0x"
    result = chain.dry_run(StepSpec("query", "choose"))
    assert result.status == "success"
    assert result.return_value is None
    assert result.decoded_observation == {"value": None}
    chain.substrate.create_scale_object.assert_not_called()


def test_non_overloaded_return_value(chain):
    chain.contract.metadata.metadata_dict["spec"]["messages"] = [SHORT]
    chain.substrate.return_data = "0x3412"
    result = chain.dry_run(StepSpec("query", "choose", [7]))
    assert result.status == "success"
    assert result.return_value == 0x1234
    assert result.decoded_observation == {"value": 0x1234}


@pytest.mark.parametrize(
    ("execution_result", "status"),
    [
        ({"Ok": {"flags": 1, "data": "0x"}}, "revert"),
        ({"Err": {"raw": "runtime failure"}}, "error"),
    ],
)
def test_unsuccessful_execution_skips_return_decode(
    chain, monkeypatch, execution_result, status
):
    monkeypatch.setattr(
        "oracle.chains.polkadot.decode_contract_exec_result",
        lambda raw: {"debug_message": "diagnostic", "result": execution_result},
    )
    result = chain.dry_run(StepSpec("query", "choose", [7]))
    assert result.status == status
    assert result.debug_message == "diagnostic"
    chain.substrate.create_scale_object.assert_not_called()


@pytest.mark.parametrize(
    ("args", "encoded"),
    [([7], "0x1122334407"), ([513, True], "0xaabbccdd010201")],
)
def test_transaction_submits_selected_calldata(chain, monkeypatch, args, encoded):
    receipt = SimpleNamespace(
        is_success=True,
        contract_events=[],
        triggered_events=[],
        extrinsic_hash="0x1234",
        block_hash="0x5678",
    )
    wrap_receipt = Mock(return_value=receipt)
    monkeypatch.setattr(
        "oracle.chains.polkadot.ContractExecutionReceipt.create_from_extrinsic_receipt",
        wrap_receipt,
    )
    result = chain.transact(StepSpec("call", "choose", args, value=123))
    assert result.status == "success"
    params = chain.substrate.compose_call.call_args.kwargs["call_params"]
    assert params["data"] == encoded
    assert params["value"] == 123
    chain.substrate.submit_extrinsic.assert_called_once_with(
        chain.substrate.create_signed_extrinsic.return_value,
        wait_for_inclusion=True,
        wait_for_finalization=False,
    )
    wrap_receipt.assert_called_once_with(
        chain.substrate.submit_extrinsic.return_value,
        chain.contract.metadata,
        chain.address,
    )
    chain.contract.metadata.generate_message_data.assert_not_called()


@pytest.mark.slow
def test_overloads_on_both_chains(tmp_path, monkeypatch):
    source = """pragma solidity >=0.8.0;
contract Base {
    function choose(uint32 x) public virtual returns (uint32) { return x; }
    function choose(uint32 x, uint32 y) public virtual returns (bool) { return x == y; }
}
contract Overloads is Base {
    uint32 public stored;
    function choose(uint32 x) public override returns (uint32) {
        stored = x + 10;
        return stored;
    }
    function choose(uint32 x, uint32 y) public override returns (bool) {
        stored = x + y + 100;
        return true;
    }
}
"""
    spec = Spec(
        "polkadot-overload-dispatch",
        source,
        "Overloads",
        ConstructorSpec(),
        [
            StepSpec("call", "choose", [7]),
            StepSpec("query", "stored"),
            StepSpec("call", "choose", [2, 3]),
            StepSpec("query", "stored"),
        ],
        profile="reference",
    )
    encoded_calls = []
    encode_message = ContractsNodeChain._encode_message

    def record_input(self, selected, args):
        data = encode_message(self, selected, args)
        encoded_calls.append(
            {
                "selector": selected["selector"],
                "arity": len(args),
                "input": data.to_hex(),
            }
        )
        return data

    monkeypatch.setattr(ContractsNodeChain, "_encode_message", record_input)
    report = DifferentialRunner(spec, workdir=tmp_path).run()
    assert report["verdict"] == "PASS", (report, encoded_calls)
    assert [
        step["polkadot"]["dry_run"]["return_value"] for step in report["steps"]
    ] == [17, 17, True, 105], encoded_calls
    assert all(
        report["steps"][i]["polkadot"]["tx"]["status"] == "success" for i in (0, 2)
    ), encoded_calls
    choices = [call for call in encoded_calls if call["arity"] > 0]
    assert [call["arity"] for call in choices] == [1, 1, 2, 2], encoded_calls
    assert choices[0]["input"] == choices[1]["input"], encoded_calls
    assert choices[2]["input"] == choices[3]["input"], encoded_calls
    assert choices[0]["selector"] != choices[2]["selector"], encoded_calls
