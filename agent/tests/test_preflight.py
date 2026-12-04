import pytest

from agent import preflight as module
from agent.preflight import preflight
from agent.solast import AstError


def spec(source, *, function="f", args=None, **extra):
    return {
        "profile": "reference",
        "contract": "C",
        "solidity": "pragma solidity >=0.8.0; " + source,
        "steps": [{"function": function, "args": args or []}],
        **extra,
    }


@pytest.mark.parametrize(
    ("probe", "code"),
    [
        (spec("contract C { function f() internal {} }"), "uncallable_entry_point"),
        (spec("contract C { function f() private {} }"), "uncallable_entry_point"),
        (spec("contract C { function f(uint x) public {} }"), "uncallable_entry_point"),
        (
            spec(
                "contract C { function f(uint x) public {} function f(int x) public {} }",
                args=[1],
            ),
            "ambiguous_entry_point",
        ),
        (
            spec("abstract contract C { function f() public virtual; }"),
            "non_deployable_target",
        ),
        (
            spec("contract C { constructor(uint x) {} function f() public {} }"),
            "constructor_argument_count",
        ),
        (spec("contract C { uint[] public f; }"), "getter_argument_count"),
        (
            spec("contract C { mapping(uint => uint[]) public f; }", args=[1]),
            "getter_argument_count",
        ),
        (spec("contract C { uint public f; }", args=[1]), "getter_argument_count"),
    ],
)
def test_unexercisable_reference_entry_points(probe, code):
    problems = preflight(probe)
    assert len(problems) == 1
    assert problems[0]["code"] == code
    assert problems[0]["reason"] == "invalid_or_unexercisable_probe"


@pytest.mark.parametrize(
    "probe",
    [
        spec("contract C { uint public f; }"),
        spec("contract C { uint[] public f; }", args=[0]),
        spec("contract C { mapping(uint => uint[]) public f; }", args=[1, 0]),
        spec("contract B { function f() public virtual {} } contract C is B {}"),
        spec(
            "contract B { function f() public virtual {} } contract C is B { function f() public override {} }"
        ),
        spec(
            "contract B { function f(uint[] calldata x) external virtual {} } contract C is B { function f(uint[] memory x) public override {} }",
            args=[[1]],
        ),
        spec("contract C { function f() public {} function f(uint x) public {} }"),
        spec("contract C { function f() public {} }", constructor={"args": []}),
        spec("contract C { function f(uint x) public {} }", args=[1]),
        spec("contract C { function f() public { this.f(); } }"),
        spec("contract C { function f() public {} }", profile="legacy"),
    ],
)
def test_callable_and_legacy_probes_are_preserved(probe):
    assert preflight(probe) == []


def test_solc_rejection_stays_available_for_compile_asymmetry(monkeypatch):
    def rejected(source):
        raise AstError("solc rejected the source")

    monkeypatch.setattr(module.solast, "parse_ast", rejected)
    assert preflight(spec("contract C {}")) == []


def test_legacy_never_invokes_ast(monkeypatch):
    def unexpected(source):
        pytest.fail("legacy preflight invoked solc")

    monkeypatch.setattr(module.solast, "parse_ast", unexpected)
    assert preflight(spec("contract C {}", profile="legacy")) == []
