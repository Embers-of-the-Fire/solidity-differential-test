"""Feedback regressions use exact evidence, including agreeing controls."""

import copy
import random

from agent.config import AgentConfig
from agent.hypotheses import empty_notebook, save_notebook
from agent.llm import LLMError
from agent.loop import HuntLoop
from agent.seeds import Seed, pick_seed
from agent.usage import NoUsage


class FeedbackClient(NoUsage):
    calls = 0

    def chat_json(self, system, user, **kwargs):
        self.calls += 1
        if kwargs.get("stage") == "triage":
            return {
                "category": "bug_candidate",
                "confidence": "low",
                "rationale": "unresolved behavior",
                "blame": "unknown",
                "summary": "needs review",
                "assessments": [
                    {
                        "reason": "unclassified",
                        "code": "unresolved",
                        "note": "inspect changed evidence",
                    }
                ],
            }
        return {"ops": [], "reasoning": "reviewed"}


def test_reference_repeat_feedback_and_changed_evidence(tmp_path):
    client = FeedbackClient()
    loop = HuntLoop(AgentConfig(findings_dir=tmp_path), client=client)
    seed = Seed("s", "test", "test")
    spec = {"profile": "reference", "solidity": "contract C {}", "steps": []}
    report = {
        "verdict": "DIVERGENCE",
        "divergences": [
            {"kind": "RETURN_MISMATCH", "signature": "same", "polkadot": 2}
        ],
    }
    notebook = empty_notebook("s")
    first = copy.deepcopy(report)
    triage, notebook = loop._feedback(seed, notebook, spec, first, {})
    loop.store.record_probe(
        spec=spec, report=first, seed_id="s", category=triage["category"]
    )
    assert client.calls == 2
    repeated = copy.deepcopy(report)
    loop._feedback(seed, notebook, spec, repeated, {})
    assert client.calls == 2
    assert repeated["feedback"]["triage"] == "reused_exact_evidence"
    assert repeated["feedback"]["source_probe_id"] == loop.store.probes()[0]["probe_id"]
    changed = copy.deepcopy(report)
    changed["divergences"][0]["polkadot"] = 3
    loop._feedback(seed, notebook, spec, changed, {})
    assert client.calls == 4
    assert changed["feedback"]["triage"] == "fresh"


def test_agreeing_control_can_resolve_open_hypothesis(tmp_path):
    class ResolvingClient(FeedbackClient):
        def chat_json(self, system, user, **kwargs):
            self.calls += 1
            return {
                "ops": [
                    {
                        "op": "refute",
                        "id": "h1",
                        "evidence": {
                            "probe": "control",
                            "verdict": "PASS",
                            "note": "readback agrees",
                        },
                    }
                ],
                "reasoning": "control reached the disputed behavior",
            }

    client = ResolvingClient()
    loop = HuntLoop(AgentConfig(findings_dir=tmp_path), client=client)
    notebook = empty_notebook("s")
    notebook["hypotheses"] = [
        {
            "id": "h1",
            "status": "open",
            "statement": "update is lost",
            "next_probe": "read after update",
            "evidence": [],
        }
    ]
    save_notebook(tmp_path, notebook)
    report = {"verdict": "PASS"}
    _, notebook = loop._feedback(
        Seed("s", "test", "test"),
        notebook,
        {"profile": "reference", "name": "control"},
        report,
        {},
        mutation=True,
    )
    assert notebook["hypotheses"][0]["status"] == "refuted"
    assert notebook["hypotheses"][0]["evidence"][0]["probe"] == "control"
    assert report["feedback"]["reflection"] == "reviewed"


def test_seed_scheduling_accounts_for_repetition_and_keeps_exploration():
    seeds = [Seed("repeat", "", ""), Seed("open", "", "")]
    stats = {
        "repeat": {"probes": 2, "repeated_evidence": 2},
        "open": {"probes": 3},
    }
    assert pick_seed(seeds, stats, random.Random(0)).id == "open"
    stats["open"]["probes"] = 5
    assert pick_seed(seeds, stats, random.Random(0)).id == "repeat"


def test_failed_reflection_is_retried(tmp_path):
    class RetryingClient(FeedbackClient):
        def chat_json(self, system, user, **kwargs):
            if self.calls == 0:
                self.calls += 1
                raise LLMError("temporary failure")
            return super().chat_json(system, user, **kwargs)

    client = RetryingClient()
    loop = HuntLoop(
        AgentConfig(findings_dir=tmp_path, triage_backend="rules"), client=client
    )
    seed = Seed("s", "test", "test")
    spec = {"profile": "reference"}
    report = {"verdict": "DIVERGENCE", "divergences": [{"kind": "RETURN_MISMATCH"}]}
    first = copy.deepcopy(report)
    triage, notebook = loop._feedback(seed, empty_notebook("s"), spec, first, {})
    assert first["feedback"]["reflection"] == "failed"
    loop.store.record_probe(
        spec=spec, report=first, seed_id="s", category=triage["category"]
    )
    second = copy.deepcopy(report)
    loop._feedback(seed, notebook, spec, second, {})
    assert second["feedback"]["reflection"] == "reviewed"
    assert client.calls == 2


def test_repeated_mutation_siblings_share_triage_and_keep_probe_evidence(
    tmp_path, monkeypatch
):
    class ScriptedExecutor:
        runs = 0

        def run_many(self, specs):
            self.runs += len(specs)
            return [
                {
                    "verdict": "DIVERGENCE",
                    "divergences": [
                        {
                            "kind": "RETURN_MISMATCH",
                            "signature": "same",
                            "evm": 1,
                            "polkadot": 2,
                        }
                    ],
                }
                for _ in specs
            ]

    spec = {
        "profile": "reference",
        "name": "parent",
        "contract": "C",
        "solidity": "contract C { function f() public pure returns(uint) { return 1; } }",
        "steps": [{"action": "query", "function": "f"}],
    }
    client = FeedbackClient()
    loop = HuntLoop(
        AgentConfig(findings_dir=tmp_path, p_mutate=1, llm_mutants_per_round=0),
        client=client,
        executor=ScriptedExecutor(),
    )
    loop.store.corpus.admit(
        spec=spec,
        report={"verdict": "PASS"},
        seed_id="int-semantics",
        parent_id=None,
        origin="seed",
        category="pass",
        known_finding=False,
    )
    monkeypatch.setattr(
        "agent.loop.programmatic_mutants",
        lambda *_, **__: ([copy.deepcopy(spec), copy.deepcopy(spec)], 0),
    )
    monkeypatch.setattr(loop, "_known_witness", lambda _: True)
    loop.round(only_seeds=["int-semantics"])
    assert client.calls == 2
    probes = loop.store.probes()
    assert len(probes) == 2
    assert probes[0]["feedback"]["triage"] == "fresh"
    assert probes[1]["feedback"]["triage"] == "reused_exact_evidence"
    assert probes[1]["feedback"]["source_probe_id"] == probes[0]["probe_id"]
    assert probes[1]["corpus_decision"]["offspring_outcome"] == "divergent"
    assert (
        probes[1]["corpus_decision"]["parent_energy_after"]
        < probes[1]["corpus_decision"]["parent_energy_before"]
    )
    assert loop.store.seed_stats()["int-semantics"]["repeated_evidence"] == 1
