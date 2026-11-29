import copy
import json

import pytest
from eth_utils import keccak

from agent.llm import LLMError
from agent.triage import _validate_reference_triage, triage_report
from agent.usage import NoUsage


class RecordingClient(NoUsage):
    def __init__(self):
        self.calls = 0
        self.prompt = ""

    def chat_json(self, system, user, *, validate=None, stage="unknown"):
        self.calls += 1
        self.prompt = user
        reply = {
            "category": "bug_candidate",
            "confidence": "medium",
            "rationale": "requires review",
            "blame": "solang",
            "summary": "unresolved observation",
            "assessments": [
                {
                    "reason": "unclassified",
                    "code": "needs_review",
                    "note": "insufficient evidence for a compiler defect",
                }
            ],
        }
        assert not validate(reply)
        return reply


def case(kind, evm=1, dot=2, source=None):
    spec = {
        "profile": "reference",
        "contract": "C",
        "solidity": source
        or "contract C { function f() public pure returns(uint) { return 1; } }",
        "steps": [{"function": "f"}],
    }
    report = {
        "verdict": "DIVERGENCE",
        "divergences": [
            {
                "kind": kind,
                "step": 0,
                "evm": evm,
                "polkadot": dot,
                "signature": f"{kind}|0|f|test",
            }
        ],
        "steps": [{"function": "f"}],
        "tool_versions": {"solang": "fixture-version"},
    }
    return spec, report


@pytest.mark.parametrize(
    ("kind", "evm", "dot", "code"),
    [
        ("GAS_MISMATCH", 1, 2, "gas_weight_models"),
        (
            "STATUS_MISMATCH",
            {"status": "success"},
            {"status": "revert", "error": "ReentranceDenied"},
            "runtime_reentrancy_denied",
        ),
        (
            "DEPLOY_MISMATCH",
            {"status": "success"},
            {"status": "error", "error": "BelowSubsistenceThreshold"},
            "native_existential_deposit",
        ),
        (
            "COMPILE_ASYMMETRY",
            {"solc_ok": True},
            {"solang_ok": False, "errors": ["construct is not supported on Polkadot"]},
            "unsupported_target_construct",
        ),
    ],
)
def test_reference_diagnostic_rules(kind, evm, dot, code):
    spec, report = case(kind, evm, dot)
    client = RecordingClient()
    result = triage_report(client, spec, report)
    assert client.calls == 0
    assert result["assessments"][0]["code"] == code
    assert result["candidate_metrics"] == {
        "broad_candidates": int(kind != "GAS_MISMATCH"),
        "strict_compiler_defects": 0,
        "unclassified": 0,
    }
    assert result["category"] == (
        "oracle_artifact" if kind == "GAS_MISMATCH" else "bug_candidate"
    )
    assert report["triage"] == result


def test_environment_rule_is_scoped_to_direct_return():
    spec, report = case(
        "RETURN_MISMATCH",
        source="contract C { function f() public view returns(uint) { return block.number; } }",
    )
    client = RecordingClient()
    result = triage_report(client, spec, report)
    assert client.calls == 0
    assert result["assessments"][0]["code"] == "environment_value"
    assert result["candidate_metrics"]["broad_candidates"] == 1


@pytest.mark.parametrize(
    "source",
    [
        "contract C { function f() public pure returns(uint) { return 1; } function g() public view returns(uint) { return block.number; } }",
        'contract C { string x = "function f() public { return block.number; }"; function f() public pure returns(uint) { if (true) { return 1; } return 2; } }',
        "contract C { function f() public pure returns(uint) { /* return block.number; */ return 1; } }",
        "contract C { function f() public view returns(uint) { return block.number + 1; } }",
    ],
)
def test_environment_markers_cannot_hide_semantic_failures(source):
    spec, report = case("RETURN_MISMATCH", source=source)
    result = triage_report(RecordingClient(), spec, report, backend="rules")
    assert result["triage_deferred"]
    assert result["candidate_metrics"]["unclassified"] == 1


def test_source_self_call_without_runtime_evidence_stays_unresolved():
    spec, report = case(
        "STATUS_MISMATCH",
        {"status": "success"},
        {"status": "revert", "error": "unknown"},
        "contract C { function f() public { this.f(); } }",
    )
    result = triage_report(RecordingClient(), spec, report, backend="rules")
    assert result["triage_deferred"]


def test_llm_failure_retains_unresolved_candidate_and_raw_evidence():
    class FailedClient(RecordingClient):
        def chat_json(self, *args, **kwargs):
            raise LLMError("fixture failure")

    spec, report = case("RETURN_MISMATCH")
    original = copy.deepcopy(report["divergences"])
    result = triage_report(FailedClient(), spec, report)
    assert result["triage_failed"]
    assert result["category"] == "bug_candidate"
    assert result["candidate_metrics"]["unclassified"] == 1
    assert report["divergences"] == original


@pytest.mark.parametrize(
    ("kind", "code"),
    [("address", "address_representation"), ("bytes", "bytes_rendering")],
)
def test_equal_typed_values_explain_rendering_only(kind, code):
    spec, report = case("RETURN_MISMATCH")
    report["steps"][0]["observations"] = {
        "values": [
            {
                "return": {
                    "reason": "typed",
                    "value": "$alice" if kind == "address" else "0x1234",
                    "types": [{"type": kind}],
                }
            }
            for _ in range(2)
        ]
    }
    result = triage_report(RecordingClient(), spec, report)
    assert result["assessments"][0]["code"] == code
    assert result["category"] == "oracle_artifact"
    report["steps"][0]["observations"]["values"][1]["return"]["value"] = "different"
    result = triage_report(RecordingClient(), spec, report, backend="rules")
    assert result["triage_deferred"]


def event_case(payload="hello", counter=7):
    spec, report = case("EVENT_MISMATCH")
    report["steps"][0]["observations"] = {
        "values": [
            {
                "events": {
                    "reason": "indexed_topic_representation",
                    "types": [
                        {
                            "name": "E",
                            "inputs": [
                                {"type": "string", "indexed": True},
                                {"type": "uint256"},
                            ],
                        }
                    ],
                    "value": [
                        {"name": "E", "args": [{"value": value}, {"value": count}]}
                    ],
                }
            }
            for value, count in [("0x" + keccak(b"hello").hex(), 7), (payload, counter)]
        ]
    }
    return spec, report


def test_event_topic_hash_is_verified_and_real_payload_changes_survive():
    spec, report = event_case()
    result = triage_report(RecordingClient(), spec, report)
    assert result["assessments"][0]["code"] == "event_topic_representation"
    for payload, counter in [("wrong", 7), ("hello", 8)]:
        spec, report = event_case(payload, counter)
        result = triage_report(RecordingClient(), spec, report, backend="rules")
        assert result["triage_deferred"]


def test_storage_rule_requires_reference_diagnostic_evidence():
    spec, report = case("STORAGE_MISMATCH")
    result = triage_report(RecordingClient(), spec, report, backend="rules")
    assert result["triage_deferred"]
    report["steps"][0]["observations"] = {
        "comparisons": [
            {
                "signal": "storage",
                "outcome": "diagnostic",
                "reason": "raw_storage_layout_not_logical_state",
            }
        ]
    }
    result = triage_report(RecordingClient(), spec, report)
    assert result["assessments"][0]["code"] == "storage_layout"


def test_unresolved_llm_receives_full_context_and_partial_rules():
    spec, report = case("RETURN_MISMATCH")
    report["compile"] = {"solang": {"errors": ["diagnostic context"]}}
    report["steps"][0]["polkadot"] = {"dry_run": {"return_data_raw": "0xabcd"}}
    report["divergences"].insert(0, {"kind": "GAS_MISMATCH", "signature": "gas"})

    class MixedClient(RecordingClient):
        def chat_json(self, system, user, *, validate=None, stage="unknown"):
            self.calls += 1
            self.prompt = user
            result = {
                "category": "bug_candidate",
                "confidence": "high",
                "rationale": "arithmetic differs",
                "blame": "solang",
                "summary": "arithmetic",
                "assessments": [
                    {
                        "reason": "compiler_semantic_defect",
                        "code": "wrong_gas",
                        "note": "cannot override rule",
                    },
                    {
                        "reason": "compiler_semantic_defect",
                        "code": "arithmetic",
                        "note": "return differs",
                    },
                ],
            }
            assert not validate(result)
            return result

    client = MixedClient()
    result = triage_report(client, spec, report)
    assert client.calls == 1
    for text in [
        "fixture-version",
        "diagnostic context",
        "0xabcd",
        "gas_weight_models",
        "documented_target_limitation",
    ]:
        assert text in client.prompt
    assert result["assessments"][0]["reason"] == "oracle_artifact"
    assert result["candidate_metrics"] == {
        "broad_candidates": 1,
        "strict_compiler_defects": 1,
        "unclassified": 0,
    }


def test_supplied_human_assessment_takes_precedence():
    spec, report = case("GAS_MISMATCH")
    report["divergences"][0]["assessment"] = {
        "reason": "compiler_semantic_defect",
        "note": "human-reviewed cause",
        "disposition": "previously_identified",
    }
    result = triage_report(RecordingClient(), spec, report)
    assert result["candidate_metrics"]["strict_compiler_defects"] == 1
    assert result["assessments"][0]["disposition"] == "previously_identified"


def test_reference_validator_requires_reason_and_evidence():
    client = RecordingClient()
    spec, report = case("RETURN_MISMATCH")
    result = triage_report(client, spec, report)
    result = copy.deepcopy(result)
    result["assessments"][0].pop("note")
    assert _validate_reference_triage(result, 1)
    assert json.loads(json.dumps(report))["divergences"] == report["divergences"]


def test_offline_fixture_pilot_reduces_triage_calls():
    fixtures = [
        case(
            "STATUS_MISMATCH",
            {"status": "success"},
            {"status": "revert", "error": "ReentranceDenied"},
        ),
        case(
            "DEPLOY_MISMATCH",
            {"status": "success"},
            {"status": "error", "error": "BelowSubsistenceThreshold"},
        ),
        case(
            "COMPILE_ASYMMETRY",
            {"solc_ok": True},
            {"solang_ok": False, "errors": ["not supported on Polkadot"]},
        ),
        event_case(),
    ]
    reference = RecordingClient()
    legacy = RecordingClient()
    for spec, report in fixtures:
        triage_report(reference, spec, copy.deepcopy(report))
        triage_report(legacy, {**spec, "profile": "legacy"}, copy.deepcopy(report))
    assert (legacy.calls, reference.calls) == (4, 0)
