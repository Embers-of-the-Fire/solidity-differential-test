import pytest

from agent.generator import build_generation_prompt
from agent.minimize import ReduceConfig, Reducer
from agent.mutate import llm_mutants
from agent.prompts import profile_context
from agent.reflect import reflect_notebook
from agent.seeds import Seed


@pytest.mark.parametrize("stage", ["generate", "mutate", "reflect", "minimize"])
def test_reference_policy_reaches_each_prompt(stage, tmp_path):
    seed = Seed(id="ints", title="Integers", why="arithmetic", hints=[])
    spec = {
        "profile": "reference",
        "contract": "C",
        "solidity": "contract C { function f() public {} }",
        "steps": [{"function": "f"}],
    }
    notebook = {"hypotheses": []}
    report = {
        "verdict": "DIVERGENCE",
        "divergences": [],
        "diagnostic_context": "retained-evidence",
    }

    class Client:
        prompt = ""

        def chat_json(self, system, user, **kwargs):
            self.prompt = user
            return {
                "mutate": {"mutants": []},
                "reflect": {"ops": [], "reasoning": "no new evidence"},
                "minimize": {"solidity": spec["solidity"]},
            }[stage]

    client = Client()
    if stage == "generate":
        _, client.prompt = build_generation_prompt(seed, [], notebook)
    elif stage == "mutate":
        llm_mutants(client, spec, "DIVERGENCE", seed, notebook, 1)
    elif stage == "reflect":
        reflect_notebook(
            client,
            tmp_path,
            seed,
            spec,
            report,
            {"category": "bug_candidate", "assessments": [{"code": "existing-code"}]},
        )
        assert "existing-code" in client.prompt
    else:
        reducer = Reducer(
            report,
            lambda _: pytest.fail("unexpected oracle call"),
            client,
            ReduceConfig(llm_rounds=1),
        )
        reducer.llm_simplify(spec)
    for text in [
        "documented_target_limitation",
        "strict metric",
        "reference",
        "runtime_reentrancy_denied",
        "native_existential_deposit",
        "unsupported_target_construct",
        "event_topic_representation",
    ]:
        assert text in client.prompt
    if stage in ("reflect", "minimize"):
        assert "retained-evidence" in client.prompt


def test_legacy_followup_has_no_reference_policy():
    assert profile_context({"solidity": "contract C {}"}) == ""
    assert profile_context({"profile": "legacy"}) == ""
