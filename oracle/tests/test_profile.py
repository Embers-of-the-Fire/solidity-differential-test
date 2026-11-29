from oracle.runner import _profile_evidence
from oracle.schema import Divergence
from oracle.spec import TestSpec as Spec


def _spec(assessments):
    return Spec("t", "", "c", None, [], assessments=assessments)


def test_profile_metrics_preserve_broad_and_strict_distinction():
    divergences = [
        Divergence("RETURN_MISMATCH", 0, "diff", point=0, signature="defect"),
        Divergence("STATUS_MISMATCH", 1, "diff", point=1, signature="limit"),
        Divergence("EVENT_MISMATCH", 2, "diff", point=2, signature="gap"),
        Divergence("STORAGE_MISMATCH", 3, "diff", point=3, signature="unknown"),
    ]
    evidence = _profile_evidence(
        divergences,
        _spec(
            {
                "defect": {"reason": "compiler_semantic_defect"},
                "limit": {"reason": "documented_target_limitation"},
                "gap": {"reason": "undocumented_compatibility_gap"},
            }
        ),
    )
    assert evidence["candidate_metrics"] == {
        "broad_candidates": 3,
        "strict_compiler_defects": 1,
        "unclassified": 1,
    }
    assert evidence["divergences"][-1]["assessment"]["reason"] == "unclassified"
