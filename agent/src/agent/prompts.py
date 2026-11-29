"""Prompt template loading (string.Template; `$var` slots)."""

from __future__ import annotations

import json
from importlib.resources import files
from string import Template
from typing import Any

REASON_LABELS = {
    "compiler_semantic_defect",
    "documented_target_limitation",
    "undocumented_compatibility_gap",
    "oracle_artifact",
    "invalid_or_unexercisable_probe",
    "execution_or_harness_error",
}


def profile_context(
    spec: dict[str, Any] | None = None, report: dict[str, Any] | None = None
) -> str:
    """Shared policy for generation and reference-profile follow-up prompts."""
    if spec is not None and spec.get("profile", "legacy") != "reference":
        return ""
    return (
        "\n\n# Reference profile\n"
        "Use standard Solidity and solc/EVM as the reference for Solang/Polkadot. "
        'New probes should include "profile": "reference". Preserve the parent profile. '
        "Use reason labels " + ", ".join(sorted(REASON_LABELS)) + ". "
        "Documented target limitations and undocumented compatibility gaps count as "
        "broad reportable candidates. Only compiler_semantic_defect counts in the "
        "strict metric. Record concrete evidence and a stable target-reason code. "
        "Established codes include environment_value, gas_weight_models, "
        "address_representation, bytes_rendering, event_topic_representation, "
        "storage_layout, runtime_reentrancy_denied, native_existential_deposit, "
        "and unsupported_target_construct. "
        "Raw storage layouts, gas/weight, environment values, native address "
        "representations, and bytes rendering require explicit interpretation. "
        "Use getters for logical state. Dynamic indexed event topics require "
        "encoding-aware evidence. ReentranceDenied identifies a runtime restriction. "
        "Value transfers depend on native units and existential deposits. "
        "Unsupported target features need compiler diagnostics. Preserve unresolved "
        "cases for review. Existing upstream reports retain their defect reason "
        "and have a separate previously-identified disposition. "
        "Avoid same-arity overload dispatch and internal/private step entry points. "
        "Keep compile-asymmetry probes available. Tuple/struct returns are supported. "
        "Tuple/struct object arguments exceed the current agent input schema.\n"
        "Relevant evidence and exclusions\n" + json.dumps(report or {}, indent=2)
    )


def load_prompt(name: str) -> Template:
    text = (files("agent") / "prompts" / f"{name}.md").read_text()
    return Template(text)
