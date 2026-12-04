"""Reachability controls for state-dependent generation guidance."""

import random

import pytest

from agent.executor import Executor
from agent.generator import validate_spec_dict
from agent.preflight import preflight
from agent.store import FindingStore
from agent.template_generator import generate_template_spec

CASES = [
    (
        "storage-reference",
        """contract C {
            struct Cell { uint value; }
            Cell[] private cells;
            function setup() public { cells.push(Cell(7)); cells.push(Cell(11)); }
            function update() public { Cell storage c = cells[0]; c.value += 5; }
            function read() public view returns (uint) { return cells[0].value + cells[1].value * 100; }
        }""",
        [
            {"action": "call", "function": "setup"},
            {"action": "query", "function": "read"},
            {"action": "call", "function": "update"},
            {"action": "query", "function": "read"},
        ],
        {1: 1107, 3: 1112},
        set(),
    ),
    (
        "array-update-pop",
        """contract C {
            uint[] private values;
            function setup() public { values.push(7); values.push(11); }
            function update() public { values[0] += values[1]; values.pop(); }
            function read() public view returns (uint) { return values.length * 100 + values[0]; }
        }""",
        [
            {"action": "call", "function": "setup"},
            {"action": "query", "function": "read"},
            {"action": "call", "function": "update"},
            {"action": "query", "function": "read"},
        ],
        {1: 207, 3: 118},
        set(),
    ),
    (
        "inherited-dispatch",
        """contract B {
            uint internal value = 7;
            function read() public view virtual returns (uint) { return value; }
            function update() public { value = 11; }
        }
        contract C is B {
            function read() public view override returns (uint) { return value * 3; }
        }""",
        [
            {"action": "query", "function": "read"},
            {"action": "call", "function": "update"},
            {"action": "query", "function": "read"},
        ],
        {0: 21, 2: 33},
        set(),
    ),
    (
        "rollback",
        """contract C {
            uint private value;
            function setup() public { value = 7; }
            function fail() public { value = 99; revert("rollback"); }
            function read() public view returns (uint) { return value; }
        }""",
        [
            {"action": "call", "function": "setup"},
            {"action": "query", "function": "read"},
            {"action": "call", "function": "fail"},
            {"action": "query", "function": "read"},
        ],
        {1: 7, 3: 7},
        {2},
    ),
]


@pytest.mark.slow
@pytest.mark.parametrize("profile", ["reference", "legacy"])
@pytest.mark.parametrize(
    ("name", "source", "steps", "readbacks", "reverts"),
    CASES,
    ids=[case[0] for case in CASES],
)
def test_stateful_entry_points_and_readback(
    tmp_path, profile, name, source, steps, readbacks, reverts
):
    spec = {
        "name": name,
        "profile": profile,
        "contract": "C",
        "solidity": "pragma solidity >=0.8.0;\n" + source,
        "steps": steps,
        "oracle": {"storage": "off", "events": False, "revert_reasons": False},
    }
    assert validate_spec_dict(spec) == []
    assert preflight(spec) == []
    executor = Executor(parallel=1)
    try:
        report = executor.run(spec)
    finally:
        executor.close()
    store = FindingStore(tmp_path)
    store.record_probe(spec=spec, report=report, seed_id=name, category="pass")
    assert report["verdict"] == "PASS", report
    for index, step in enumerate(steps):
        for chain in ("evm", "polkadot"):
            observed = report["steps"][index][chain]
            if step["action"] == "call":
                assert observed["tx"]["status"] == (
                    "revert" if index in reverts else "success"
                ), observed
            else:
                assert observed["dry_run"]["status"] == "success", observed
                assert observed["dry_run"]["return_value"] == readbacks[index]


@pytest.mark.slow
@pytest.mark.parametrize(
    ("seed", "draw", "readbacks", "reverts"),
    [
        ("contract-structure", 0, {0: 131, 2: 38, 3: 0}, set()),
        ("revert-reasons", 0, {1: 16, 3: 16}, {2}),
        ("revert-reasons", 1, {1: 16, 3: 16}, {2}),
        ("revert-reasons", 5, {1: (2**256 - 1) // 3, 3: (2**256 - 1) // 3}, {2}),
    ],
)
def test_changed_templates_reach_state_dependency(seed, draw, readbacks, reverts):
    spec = generate_template_spec(seed, random.Random(draw))
    executor = Executor(parallel=1)
    try:
        report = executor.run(spec)
    finally:
        executor.close()
    for index, step in enumerate(spec["steps"]):
        for chain in ("evm", "polkadot"):
            observed = report["steps"][index][chain]
            if step["action"] == "call":
                assert observed["tx"]["status"] == (
                    "revert" if index in reverts else "success"
                ), observed
            else:
                assert observed["dry_run"]["status"] == "success", observed
                assert observed["dry_run"]["return_value"] == readbacks[index]
