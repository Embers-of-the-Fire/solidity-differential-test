import json

import pytest

from agent.store import FindingStore, fingerprint


def spec(source="contract c {}", name="x"):
    return {"name": name, "solidity": source, "contract": "c", "steps": []}


SIG = "RETURN_MISMATCH|0|get|int≠int"
SIG2 = "EVENT_MISMATCH|0|emit|args"


def div_report(kind="RETURN_MISMATCH", detail="dry-run return values differ", sig=SIG):
    return {
        "verdict": "DIVERGENCE",
        "divergences": [{"kind": kind, "step": 0, "detail": detail, "signature": sig}],
        "earliest_divergence": {"point": 0, "signature": sig},
        "tool_versions": {"solc": "x"},
    }


TRIAGE = {
    "category": "bug_candidate",
    "confidence": "high",
    "rationale": "r",
    "blame": "solang",
    "summary": "s",
}


def test_add_finding_and_dedup(tmp_path):
    store = FindingStore(tmp_path)
    fid = store.add_finding(
        spec=spec(), report=div_report(), triage=TRIAGE, seed_id="s1"
    )
    assert fid is not None
    dup = store.add_finding(
        spec=spec(), report=div_report(), triage=TRIAGE, seed_id="s1"
    )
    assert dup is None
    assert len(store.findings()) == 1
    finding = store.get_finding(fid)
    assert finding is not None and finding["triage"]["blame"] == "solang"
    assert finding["earliest_signature"] == SIG
    assert finding["signatures"] == [SIG]
    report = store.report_for(fid)
    assert report is not None and report["verdict"] == "DIVERGENCE"


def test_same_signature_different_source_dedups(tmp_path):
    """T0.2/D2: the fingerprint is the signature set, not the source text."""
    store = FindingStore(tmp_path)
    fid = store.add_finding(
        spec=spec(
            source="contract c { function get() external returns (uint) { return 1; } }"
        ),
        report=div_report(),
        triage=TRIAGE,
        seed_id="s1",
    )
    assert fid is not None
    dup = store.add_finding(
        spec=spec(
            source="contract c { // different spelling\n function get() external returns (uint) { return 2; } }"
        ),
        report=div_report(),
        triage=TRIAGE,
        seed_id="s1",
    )
    assert dup is None
    assert len(store.findings()) == 1


def test_distinct_signatures_are_distinct_findings(tmp_path):
    store = FindingStore(tmp_path)
    a = store.add_finding(spec=spec(), report=div_report(), triage=TRIAGE, seed_id="s1")
    b = store.add_finding(
        spec=spec(),
        report=div_report(kind="EVENT_MISMATCH", sig=SIG2),
        triage=TRIAGE,
        seed_id="s1",
    )
    assert a is not None and b is not None and a != b
    assert store.known_signatures() == {SIG, SIG2}


def test_fingerprint_is_order_insensitive():
    assert fingerprint({"a", "b"}) == fingerprint({"b", "a"})
    assert fingerprint({"a", "b"}) != fingerprint({"a"})


def test_probes_and_seed_stats(tmp_path):
    store = FindingStore(tmp_path)
    for i in range(3):
        store.record_probe(
            spec=spec(name=f"p{i}"),
            report={"verdict": "PASS"},
            seed_id="s1",
            category="pass",
        )
    store.note_seed_result("s1", {"RETURN_MISMATCH"})
    store.note_seed_result("s1", set())
    recent = store.recent_probes(2)
    assert [p["name"] for p in recent] == ["p1", "p2"]
    assert store.seed_stats()["s1"]["probes"] == 2
    assert store.seed_stats()["s1"]["kinds_found"] == ["RETURN_MISMATCH"]


def test_empty_store(tmp_path):
    store = FindingStore(tmp_path)
    assert store.findings() == []
    assert store.recent_probes() == []
    assert store.known_fingerprints() == set()


def test_probe_and_finding_carry_timing_and_usage(tmp_path):
    store = FindingStore(tmp_path)
    timing = {"generate_ms": 10.0, "oracle_ms": 500.0, "round_ms": 600.0}
    usage = {"calls": 2, "total_tokens": 300, "cost_usd": 0.001}
    store.record_probe(
        spec=spec(),
        report={"verdict": "PASS"},
        seed_id="s1",
        category="pass",
        timing=timing,
        usage=usage,
    )
    probe = store.probes()[0]
    assert probe["timing"]["oracle_ms"] == 500.0
    assert probe["usage"]["total_tokens"] == 300

    fid = store.add_finding(
        spec=spec(),
        report=div_report(),
        triage=TRIAGE,
        seed_id="s1",
        timing=timing,
        usage=usage,
    )
    assert fid is not None
    finding = store.get_finding(fid)
    assert finding is not None
    assert finding["timing"]["round_ms"] == 600.0
    assert finding["usage"]["cost_usd"] == 0.001


def test_usage_summary_empty(tmp_path):
    store = FindingStore(tmp_path)
    assert store.usage_summary()["totals"]["calls"] == 0


def test_divergent_probe_retains_replayable_evidence(tmp_path):
    store = FindingStore(tmp_path)
    probe_id = store.record_probe(
        spec=spec(),
        report=div_report(),
        seed_id="s1",
        category="oracle_artifact",
        oracle_runs_total=7,
        llm_calls_total=3,
        llm_tokens_total=1234,
    )
    probe = store.probes()[0]
    assert probe["probe_id"] == probe_id
    assert probe["category"] == "oracle_artifact"
    assert probe["earliest_signature"] == SIG
    assert probe["llm_tokens_total"] == 1234
    assert (tmp_path / probe["spec_path"]).exists()
    assert (tmp_path / probe["report_path"]).exists()


def test_finding_links_to_first_witness_probe(tmp_path):
    store = FindingStore(tmp_path)
    probe_id = store.record_probe(
        spec=spec(), report=div_report(), seed_id="s1", category="bug_candidate"
    )
    fid = store.add_finding(
        spec=spec(),
        report=div_report(),
        triage=TRIAGE,
        seed_id="s1",
        origin_probe_id=probe_id,
    )
    assert fid is not None
    assert store.get_finding(fid)["origin_probe_id"] == probe_id


@pytest.mark.parametrize("verdict", ["PASS", "ERROR", "INVALID", "DIVERGENCE"])
def test_every_probe_keeps_original_report_and_spec(tmp_path, verdict):
    store = FindingStore(tmp_path)
    report = {**div_report(), "verdict": verdict, "diagnostic": "original"}
    store.record_probe(spec=spec(), report=report, seed_id="s", category="error")
    probe = store.probes()[0]
    assert json.loads((tmp_path / probe["spec_path"]).read_text()) == spec()
    assert json.loads((tmp_path / probe["report_path"]).read_text()) == report


def test_feedback_reuse_requires_same_inputs_versions_and_evidence(tmp_path):
    store = FindingStore(tmp_path)
    report = {**div_report(), "triage": TRIAGE, "timing": {"total_ms": 1}}
    store.record_probe(
        spec=spec(), report=report, seed_id="s", category="bug_candidate"
    )
    assert store.matching_assessment(spec(name="renamed"), report)
    assert store.matching_assessment(spec(), {**report, "timing": {"total_ms": 2}})
    assert (
        store.matching_assessment(spec(source="contract c { uint x; }"), report) is None
    )
    assert (
        store.matching_assessment(spec(), {**report, "tool_versions": {"solc": "new"}})
        is None
    )
    assert store.matching_assessment(spec(), {**report, "diagnostics": "new"}) is None
    changed = div_report()
    changed["divergences"][0]["polkadot"] = "changed observation"
    assert store.matching_assessment(spec(), changed) is None
