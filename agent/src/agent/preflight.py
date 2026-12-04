"""Conservative reference-profile checks before starting either chain."""

from __future__ import annotations

import re
import subprocess
from typing import Any

from . import solast


def preflight(spec: dict[str, Any]) -> list[dict[str, str]]:
    """Identify entry points the name/arity dispatcher cannot exercise.

    A solc failure stays available as a compile-asymmetry probe. Unsupported
    target features also proceed to compilation so their diagnostics survive.
    """
    if spec.get("profile", "legacy") != "reference":
        return []
    try:
        root = solast.parse_ast(spec.get("solidity", ""))
    except (solast.AstError, OSError, subprocess.SubprocessError):
        return []
    contracts = {
        n["id"]: n
        for n in root.get("nodes", [])
        if n.get("nodeType") == "ContractDefinition"
    }
    target = next(
        (n for n in contracts.values() if n["name"] == spec.get("contract")), None
    )
    if target is None:
        return []
    if target.get("abstract") or target.get("contractKind") != "contract":
        return [
            {
                "code": "non_deployable_target",
                "reason": "invalid_or_unexercisable_probe",
                "detail": "the selected target is abstract, an interface, or a library",
            }
        ]
    constructors = [
        n
        for n in target.get("nodes", [])
        if n.get("nodeType") == "FunctionDefinition" and n.get("kind") == "constructor"
    ]
    ctor_arity = len(constructors[0]["parameters"]["parameters"]) if constructors else 0
    if len(spec.get("constructor", {}).get("args", [])) != ctor_arity:
        return [
            {
                "code": "constructor_argument_count",
                "reason": "invalid_or_unexercisable_probe",
                "detail": f"constructor expects {ctor_arity} arguments",
            }
        ]
    functions: dict[str, dict[tuple[str, ...], dict]] = {}
    getters = {}
    for cid in target.get("linearizedBaseContracts", [target["id"]]):
        for node in contracts.get(cid, {}).get("nodes", []):
            if (
                node.get("nodeType") == "VariableDeclaration"
                and node.get("visibility") == "public"
            ):
                arity = 0
                type_node = node["typeName"]
                while type_node.get("nodeType") in ("Mapping", "ArrayTypeName"):
                    arity += 1
                    type_node = (
                        type_node["valueType"]
                        if type_node["nodeType"] == "Mapping"
                        else type_node["baseType"]
                    )
                getters.setdefault(node["name"], arity)
            if node.get("nodeType") != "FunctionDefinition":
                continue
            signature = tuple(
                re.sub(
                    r"\s+(?:memory|calldata|storage)(?:\s+(?:ref|pointer))?$",
                    "",
                    p["typeDescriptions"]["typeString"],
                )
                for p in node["parameters"]["parameters"]
            )
            functions.setdefault(node["name"], {}).setdefault(signature, node)
    problems = []
    for index, step in enumerate(spec.get("steps", [])):
        name = step.get("function")
        if name in getters:
            if len(step.get("args", [])) != getters[name]:
                problems.append(
                    {
                        "code": "getter_argument_count",
                        "reason": "invalid_or_unexercisable_probe",
                        "detail": f"step {index} ({name}) getter expects {getters[name]} arguments",
                    }
                )
            continue
        matches = [
            n
            for signature, n in functions.get(name, {}).items()
            if len(signature) == len(step.get("args", []))
            and n.get("visibility") in ("public", "external")
        ]
        if len(matches) != 1:
            problems.append(
                {
                    "code": "ambiguous_entry_point"
                    if matches
                    else "uncallable_entry_point",
                    "reason": "invalid_or_unexercisable_probe",
                    "detail": f"step {index} ({name}) has {len(matches)} external entry points with this argument count",
                }
            )
    return problems


def invalid_report(problems: list[dict[str, str]]) -> dict[str, Any]:
    return {
        "verdict": "INVALID",
        "divergences": [],
        "preflight": problems,
        "reason": "invalid_or_unexercisable_probe",
    }
