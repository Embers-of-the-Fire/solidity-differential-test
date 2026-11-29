"""Triage: classify a diverging report as known_semantic / oracle_artifact /
bug_candidate / invalid_probe.

Cheap deterministic rules run first (documented platform differences, known
oracle artifacts); anything unresolved goes to one LLM triage call.
"""

from __future__ import annotations

import json
import re
from importlib.resources import files
from typing import Any

from eth_utils import keccak

from .executor import divergence_kinds
from .llm import ChatClient, LLMError
from .prompts import REASON_LABELS, load_prompt, profile_context

VALID_CATEGORIES = {
    "known_semantic",
    "oracle_artifact",
    "bug_candidate",
    "invalid_probe",
}


def _known_rules() -> list[dict[str, Any]]:
    return json.loads((files("agent") / "data" / "known_differences.json").read_text())


def classify_by_rules(divergence: dict[str, Any], source: str) -> str | None:
    """Deterministic pre-classification; None = needs the LLM.

    Returns the rule's "category" ("known_semantic" | "oracle_artifact");
    rules without a "category" field default to "known_semantic".
    """
    kind = divergence.get("kind")
    for rule in _known_rules():
        if rule.get("profiles") == ["reference"]:
            continue
        if kind not in rule["kinds"]:
            continue
        markers = rule["source_markers"]
        if not markers or any(m in source for m in markers):
            return rule.get("category", "known_semantic")
    return None


def _validate_triage(d: dict[str, Any]) -> list[str]:
    problems = []
    if d.get("category") not in VALID_CATEGORIES:
        problems.append(f"'category' must be one of {sorted(VALID_CATEGORIES)}")
    if d.get("confidence") not in ("high", "medium", "low"):
        problems.append("'confidence' must be high|medium|low")
    for key in ("rationale", "blame", "summary"):
        if not isinstance(d.get(key), str) or not d[key]:
            problems.append(f"'{key}' must be a non-empty string")
    return problems


def triage_report(
    client: ChatClient,
    spec_dict: dict[str, Any],
    report: dict[str, Any],
    *,
    backend: str = "llm",
) -> dict[str, Any]:
    """Classify one oracle report. Never raises on LLM failure.

    ``backend=rules`` supports genuinely LLM-free hunts: unresolved divergences
    remain bug candidates and are deferred to the common offline review layer.
    """
    if spec_dict.get("profile", "legacy") == "reference":
        result = _triage_reference(client, spec_dict, report, backend=backend)
        report["triage"] = result
        return result
    verdict = report.get("verdict")
    if verdict == "PASS":
        return {"category": "pass", "rationale": "chains agree"}
    if verdict not in ("DIVERGENCE",):
        return {
            "category": "error",
            "rationale": f"oracle run failed: {report.get('error', 'unknown')}",
        }

    source = spec_dict.get("solidity", "")
    divs = report.get("divergences", [])
    ruled = [classify_by_rules(d, source) for d in divs]
    if divs and all(r is not None for r in ruled):
        category = "known_semantic" if "known_semantic" in ruled else "oracle_artifact"
        rationale = (
            "all divergences match documented platform differences"
            if category == "known_semantic"
            else "all divergences match known oracle artifacts"
        )
        return {
            "category": category,
            "confidence": "high",
            "rationale": rationale,
            "blame": "neither",
            "summary": "; ".join(d.get("detail", "") for d in divs),
            "rule_based": True,
        }

    if backend == "rules":
        return {
            "category": "bug_candidate",
            "confidence": "low",
            "rationale": "deterministic triage could not resolve the divergence; deferred to offline adjudication",
            "blame": "neither",
            "summary": "; ".join(d.get("detail", "") for d in divs),
            "rule_based": True,
            "triage_deferred": True,
        }

    kinds = divergence_kinds(report)
    heuristic_note = ""
    if kinds == {"STORAGE_MISMATCH"}:
        heuristic_note = (
            "\n\nNOTE: the ONLY divergence is STORAGE_MISMATCH and the storage "
            "comparison runs in 'count' heuristic mode (zero-stripped values, "
            "keys ignored, endianness differences). Scrutinize whether this is "
            "an oracle artifact before calling it a bug."
        )

    system = (
        "You triage differential-testing findings between two Solidity toolchains. "
        "You reply with a single JSON object and nothing else."
    )
    user = (
        load_prompt("triage").substitute(
            spec_json=json.dumps(spec_dict, indent=2),
            divergences_json=json.dumps(divs, indent=2),
        )
        + heuristic_note
    )
    try:
        return client.chat_json(system, user, validate=_validate_triage, stage="triage")
    except LLMError as e:
        return {
            "category": "bug_candidate",
            "confidence": "low",
            "rationale": f"triage LLM failed ({e}); kept for manual review",
            "blame": "neither",
            "summary": "; ".join(d.get("detail", "") for d in divs),
            "triage_failed": True,
        }


def _assessment(reason: str, code: str, note: str) -> dict[str, str]:
    return {"reason": reason, "code": code, "note": note}


def _indexed_events_equal(values: list[dict[str, Any]]) -> bool:
    """Verify bytes/string topic hashes and every remaining event argument."""
    left, right = (v.get("events", {}) for v in values)
    if "indexed_topic_representation" not in (left.get("reason"), right.get("reason")):
        return False
    evm, dot = left.get("value", []), right.get("value", [])
    if len(evm) != len(dot):
        return False
    types = left.get("types", [])
    verified_topic = False
    for a, b in zip(evm, dot, strict=True):
        matches = [t for t in types if t.get("name") == a.get("name")]
        if a.get("name") != b.get("name") or len(matches) != 1:
            return False
        parameters = matches[0].get("inputs", [])
        if len(a.get("args", [])) != len(parameters) or len(b.get("args", [])) != len(
            parameters
        ):
            return False
        for x, y, parameter in zip(a["args"], b["args"], parameters, strict=True):
            av, bv = x.get("value"), y.get("value")
            kind = parameter["type"]
            if parameter.get("indexed") and kind in ("bytes", "string"):
                try:
                    if kind == "string":
                        raw = bv.encode("utf-8")
                    elif isinstance(bv, str) and bv.startswith("0x"):
                        raw = bytes.fromhex(bv[2:])
                    elif isinstance(bv, list) and all(
                        type(v) is int and 0 <= v <= 255 for v in bv
                    ):
                        raw = bytes(bv)
                    else:
                        return False
                except (ValueError, AttributeError):
                    return False
                if av != "0x" + keccak(raw).hex():
                    return False
                verified_topic = True
            elif av != bv:
                return False
    return verified_topic


def _reference_rule(
    divergence: dict[str, Any], spec: dict[str, Any], report: dict[str, Any]
) -> dict[str, str] | None:
    """Match concrete observations and target diagnostics before LLM review."""
    assessed = divergence.get("assessment", {})
    if assessed.get("reason") in REASON_LABELS:
        return {
            **assessed,
            "code": assessed.get("code", "supplied_assessment"),
            "note": assessed.get(
                "note", "explicit assessment supplied with the report"
            ),
        }
    kind = divergence.get("kind")
    if kind == "GAS_MISMATCH":
        return _assessment(
            "oracle_artifact",
            "gas_weight_models",
            "EVM gas and Substrate weights use incomparable models",
        )
    index = divergence.get("step")
    steps = report.get("steps", [])
    step = steps[index] if isinstance(index, int) and 0 <= index < len(steps) else {}
    observations = step.get("observations", {})
    signal = {"RETURN_MISMATCH": "return", "EVENT_MISMATCH": "events"}.get(kind)
    values = observations.get("values", [])
    if signal and len(values) == 2:
        left, right = (v.get(signal, {}) for v in values)
        if left.get("reason") == right.get("reason") == "typed" and left.get(
            "value"
        ) == right.get("value"):
            types = json.dumps(left.get("types", []))
            code = "typed_representation"
            if "address" in types:
                code = "address_representation"
            elif "bytes" in types:
                code = "bytes_rendering"
            return _assessment(
                "oracle_artifact",
                code,
                "typed logical observations agree while raw decoded representations differ",
            )
        if signal == "events" and _indexed_events_equal(values):
            return _assessment(
                "oracle_artifact",
                "event_topic_representation",
                "EVM indexed bytes/string hashes match the target payload and all other event arguments agree",
            )
    if kind == "STORAGE_MISMATCH" and any(
        c.get("signal") == "storage"
        and c.get("outcome") == "diagnostic"
        and c.get("reason") == "raw_storage_layout_not_logical_state"
        for c in observations.get("comparisons", [])
    ):
        return _assessment(
            "oracle_artifact",
            "storage_layout",
            "reference raw storage is diagnostic and logical state is observed through getters",
        )
    # Environment classification requires a direct-return entry point. A marker
    # elsewhere in the contract cannot explain an arbitrary arithmetic failure.
    spec_steps = spec.get("steps", [])
    if (
        kind == "RETURN_MISMATCH"
        and isinstance(index, int)
        and 0 <= index < len(spec_steps)
    ):
        name = re.escape(spec_steps[index].get("function", ""))
        source = re.sub(
            r"""//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'""",
            " ",
            spec.get("solidity", ""),
            flags=re.S,
        )
        functions = re.findall(
            rf"\bfunction\s+{name}\s*\([^)]*\)[^{{;]*\{{([^{{}}]*)\}}", source
        )
        if len(functions) == 1 and re.fullmatch(
            r"\s*return\s+(?:block\.(?:number|timestamp|coinbase|chainid|basefee|prevrandao|difficulty|gaslimit)|tx\.gasprice|gasleft\s*\(\s*\))\s*;\s*",
            functions[0],
        ):
            return _assessment(
                "documented_target_limitation",
                "environment_value",
                "the selected function directly returns an independent chain environment value",
            )
    if kind in (
        "COMPILE_ASYMMETRY",
        "STATUS_MISMATCH",
        "TX_STATUS_MISMATCH",
        "DEPLOY_MISMATCH",
    ):
        dot = divergence.get("polkadot")
        diagnostics = json.dumps(dot)
        if kind == "TX_STATUS_MISMATCH":
            diagnostics = json.dumps(step.get("polkadot", {}).get("tx", {}))
        for rule in _known_rules():
            if rule.get("profiles") != ["reference"] or kind not in rule["kinds"]:
                continue
            if not any(m in diagnostics for m in rule.get("error_markers", [])):
                continue
            if kind == "COMPILE_ASYMMETRY" and not (
                divergence.get("evm", {}).get("solc_ok") is True
                and isinstance(dot, dict)
                and dot.get("solang_ok") is False
            ):
                continue
            return _assessment(rule["reason"], rule["id"], rule["rationale"])
    return None


def _validate_reference_triage(d: dict[str, Any], count: int) -> list[str]:
    problems = _validate_triage(d)
    assessments = d.get("assessments")
    if not isinstance(assessments, list) or len(assessments) != count:
        return problems + [
            "assessments must contain one entry per divergence in report order"
        ]
    for assessment in assessments:
        if not isinstance(assessment, dict) or assessment.get(
            "reason"
        ) not in REASON_LABELS | {"unclassified"}:
            problems.append("each assessment needs a valid reason")
        elif not all(
            isinstance(assessment.get(k), str) and assessment[k].strip()
            for k in ("code", "note")
        ):
            problems.append("each assessment needs nonempty code and note")
    return problems


def _triage_reference(
    client: ChatClient, spec: dict[str, Any], report: dict[str, Any], *, backend: str
) -> dict[str, Any]:
    verdict = report.get("verdict")
    if verdict == "PASS":
        return {"category": "pass", "rationale": "chains agree"}
    if verdict == "INVALID":
        return {
            "category": "invalid_probe",
            "reason": "invalid_or_unexercisable_probe",
            "rationale": "preflight rejected an unexercisable entry point",
            "preflight": report.get("preflight", []),
            "rule_based": True,
        }
    if verdict != "DIVERGENCE":
        return {
            "category": "error",
            "reason": "execution_or_harness_error",
            "rationale": report.get("error", "oracle execution failed"),
        }
    divs = report.get("divergences", [])
    assessments = [_reference_rule(d, spec, report) for d in divs]
    unresolved = any(a is None for a in assessments) or not divs
    result: dict[str, Any] = {
        "confidence": "low" if unresolved else "high",
        "rationale": "deterministic evidence recorded for each resolved divergence",
        "blame": "neither",
        "summary": "; ".join(d.get("detail", "") for d in divs),
        "rule_based": True,
    }
    if unresolved and backend != "rules":
        user = (
            "Classify every divergence in report order. Return category "
            "(known_semantic, oracle_artifact, bug_candidate, invalid_probe), "
            "confidence (high, medium, low), rationale, blame, summary, and "
            "assessments, an array with reason, code, and note for every divergence. "
            "Use concrete report evidence. Deterministic assessments are retained. "
            "An unresolved divergence may remain unclassified when evidence is insufficient.\n"
            + json.dumps(
                {
                    "spec": spec,
                    "report": report,
                    "deterministic_assessments": assessments,
                },
                indent=2,
            )
            + profile_context(spec, {"known_target_rules": _known_rules()})
        )
        try:
            result = client.chat_json(
                "You triage differential-testing findings between two Solidity toolchains. Reply with one JSON object.",
                user,
                validate=lambda d: _validate_reference_triage(d, len(divs)),
                stage="triage",
            )
            result["rule_based"] = False
            assessments = [
                a or b for a, b in zip(assessments, result["assessments"], strict=True)
            ]
        except LLMError as exc:
            result["triage_failed"] = True
            result["rationale"] = f"triage LLM failed ({exc}); retained for review"
    elif unresolved:
        result["triage_deferred"] = True
    resolved = [
        a or _assessment("unclassified", "unresolved", "requires offline adjudication")
        for a in assessments
    ]
    reasons = [a["reason"] for a in resolved]
    candidates = {
        "compiler_semantic_defect",
        "documented_target_limitation",
        "undocumented_compatibility_gap",
    }
    result["category"] = "bug_candidate"
    if reasons and all(r not in candidates | {"unclassified"} for r in reasons):
        result["category"] = "oracle_artifact"
        if "invalid_or_unexercisable_probe" in reasons:
            result["category"] = "invalid_probe"
        if "execution_or_harness_error" in reasons:
            result["category"] = "error"
    result["assessments"] = [
        {"signature": d.get("signature"), **a}
        for d, a in zip(divs, resolved, strict=True)
    ]
    result["candidate_metrics"] = {
        "broad_candidates": sum(r in candidates for r in reasons),
        "strict_compiler_defects": reasons.count("compiler_semantic_defect"),
        "unclassified": reasons.count("unclassified"),
    }
    return result
