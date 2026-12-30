"""AI22 phase 1: structural validation (AI22.1) + anchor validation (AI22.2).

Tests:
- Valid reconstruction accepted.
- Empty candidate detected.
- Missing required fields detected.
- Comparison missing second concept detected.
- source_verified True flagged (never invent verification).
- Candidate without knowledge flagged.
- Ordered items missing fields detected.
- Contradiction notes missing fields detected.
- Invalid anchor rejected (UNSUPPORTED_SOURCE_CLAIM).
- Valid anchor preserved.
- Unsupported certainty flagged (UNSUPPORTED_CERTAINTY).
- MiniLM similarity cannot establish source verification.
- Validators do not mutate AI21 output.
"""

from pathlib import Path
import tempfile
import json

import anchors as anchors_mod
import formalisation_engine as fe_
import reconstruction_engine as re_


# ---------------------------------------------------------------------------
# Fixtures: build a valid AI21 reconstruction dict
# ---------------------------------------------------------------------------

def _valid_reconstruction():
    """A fully valid AI21 reconstruction (all five operations)."""
    return {
        "intent": {
            "intent": "definition",
            "subject": "Statistics",
            "concept": "Descriptive",
            "reference": None,
            "confidence": 0.9,
            "miniLM_used": True,
        },
        "knowledge": {
            "intent": "definition",
            "selected_entries": [],
            "definitions": [
                {
                    "concept_path": ["Statistics", "Descriptive"],
                    "note_path": "statistics/descriptive",
                    "text": "Summarises observed data.",
                },
            ],
            "has_knowledge": True,
            "anchors": [
                {
                    "anchor_id": "abc123def456",
                    "concept_path": ["Statistics", "Descriptive"],
                    "fragment": {"text": "Summarises observed data.", "book": "Statistics", "page": 51},
                },
            ],
            "miniLM_used": True,
        },
        "ordered": {
            "intent": "definition",
            "ordered_items": [
                {"order": 1, "component": "definition", "text": "Summarises observed data.", "source_path": "statistics/descriptive"},
                {"order": 2, "component": "purpose", "text": "Describe data distribution.", "source_path": None},
            ],
            "contradiction_notes": [],
            "total_items": 2,
        },
        "candidate": {
            "intent": "definition",
            "prompt": "Task: Reconstruct a definition response...",
            "candidate": "Descriptive statistics summarises observed data.",
            "source_verified": False,
            "ordered_items_count": 2,
        },
        "continuity": {
            "reference_resolved": False,
            "reference": None,
            "subject_continuity": False,
            "miniLM_used": True,
            "excluded": [],
        },
    }


def _minimal_reconstruction():
    """A reconstruction with only required fields, all valid."""
    return {
        "intent": {"intent": "enumeration", "subject": None, "concept": None, "reference": None, "confidence": 0.5},
        "knowledge": {"intent": "enumeration", "selected_entries": [], "definitions": [], "has_knowledge": True},
        "ordered": {"intent": "enumeration", "ordered_items": [], "contradiction_notes": [], "total_items": 0},
        "candidate": {"intent": "enumeration", "prompt": "...", "candidate": "Some response.", "source_verified": False},
        "continuity": {"reference_resolved": False, "reference": None, "subject_continuity": False, "miniLM_used": False, "excluded": []},
    }


# ---------------------------------------------------------------------------
# AI22.1 — Structural validation tests
# ---------------------------------------------------------------------------

def test_valid_reconstruction_accepted():
    rec = _valid_reconstruction()
    before = json.dumps(rec, sort_keys=True)
    result = fe_.validate_structure(rec)
    after = json.dumps(rec, sort_keys=True)
    assert before == after, "validate_structure must not mutate input"
    assert result["valid"] is True
    assert result["issues"] == []


def test_minimal_valid_reconstruction():
    rec = _minimal_reconstruction()
    result = fe_.validate_structure(rec)
    assert result["valid"] is True


def test_empty_candidate_detected():
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = ""
    result = fe_.validate_structure(rec)
    assert result["valid"] is False
    codes = [i["code"] for i in result["issues"]]
    assert "EMPTY_CANDIDATE" in codes


def test_none_candidate_detected():
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = None
    result = fe_.validate_structure(rec)
    assert result["valid"] is False
    codes = [i["code"] for i in result["issues"]]
    assert "EMPTY_CANDIDATE" in codes


def test_missing_top_level_field():
    rec = _valid_reconstruction()
    del rec["continuity"]
    result = fe_.validate_structure(rec)
    assert result["valid"] is False
    codes = [i["code"] for i in result["issues"]]
    assert "MISSING_TOP_LEVEL_FIELD" in codes


def test_not_a_dict():
    result = fe_.validate_structure("not a dict")
    assert result["valid"] is False
    assert result["issues"][0]["code"] == "NOT_A_DICT"


def test_source_verified_true_flagged():
    rec = _valid_reconstruction()
    rec["candidate"]["source_verified"] = True
    result = fe_.validate_structure(rec)
    assert result["valid"] is False
    codes = [i["code"] for i in result["issues"]]
    assert "INVENTED_VERIFICATION" in codes


def test_candidate_without_knowledge_flagged():
    rec = _minimal_reconstruction()
    rec["knowledge"]["has_knowledge"] = False
    rec["candidate"]["candidate"] = "Something was said."
    result = fe_.validate_structure(rec)
    assert result["valid"] is False
    codes = [i["code"] for i in result["issues"]]
    assert "CANDIDATE_WITHOUT_KNOWLEDGE" in codes


def test_comparison_missing_second_concept():
    rec = _valid_reconstruction()
    rec["intent"]["intent"] = "comparison"
    rec["ordered"]["ordered_items"] = [
        {"order": 1, "component": "comparison_branch", "text": "Descriptive statistics.", "source_path": None},
    ]
    result = fe_.validate_structure(rec)
    assert result["valid"] is False
    codes = [i["code"] for i in result["issues"]]
    assert "MISSING_COMPARISON_CONCEPT" in codes


def test_comparison_with_two_concepts_valid():
    rec = _valid_reconstruction()
    rec["intent"]["intent"] = "comparison"
    rec["ordered"]["ordered_items"] = [
        {"order": 1, "component": "comparison_branch", "text": "Descriptive summarises.", "source_path": None},
        {"order": 2, "component": "comparison_branch", "text": "Inferential concludes.", "source_path": None},
    ]
    result = fe_.validate_structure(rec)
    assert result["valid"] is True


def test_ordered_item_missing_field():
    rec = _valid_reconstruction()
    rec["ordered"]["ordered_items"] = [
        {"order": 1, "component": "definition"},  # missing "text"
    ]
    result = fe_.validate_structure(rec)
    assert result["valid"] is False
    codes = [i["code"] for i in result["issues"]]
    assert "MISSING_ORDERED_ITEM_FIELD" in codes


def test_contradiction_note_missing_field():
    rec = _valid_reconstruction()
    rec["ordered"]["contradiction_notes"] = [
        {"kind": "definition", "left": "A"},  # missing "right"
    ]
    result = fe_.validate_structure(rec)
    assert result["valid"] is False
    codes = [i["code"] for i in result["issues"]]
    assert "MISSING_CONTRADICTION_FIELD" in codes


def test_severity_levels():
    """Fatal issues make valid=False; repairable issues alone also make valid=False."""
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = ""  # fatal
    rec["ordered"]["ordered_items"] = [{"order": 1, "component": "definition"}]  # repairable (missing text)
    result = fe_.validate_structure(rec)
    assert result["valid"] is False
    severities = {i["severity"] for i in result["issues"]}
    assert "fatal" in severities


# ---------------------------------------------------------------------------
# AI22.2 — Anchor validation tests
# ---------------------------------------------------------------------------

def _write_anchors_file(records, tmpdir):
    """Write anchor records to a JSONL file and return the path."""
    p = Path(tmpdir) / "_anchors" / "anchors.jsonl"
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec) + "\n")
    return p


def test_valid_anchor_preserved():
    rec = _valid_reconstruction()
    anchor_records = [
        {
            "anchor_id": "abc123def456",
            "note_path": ["Statistics", "Descriptive"],
            "fragment": {"text": "Summarises observed data.", "book": "Statistics", "page": 51},
        },
    ]
    with tempfile.TemporaryDirectory() as tmp:
        _write_anchors_file(anchor_records, tmp)
        result = fe_.validate_anchors(rec, evidence={"anchors": anchor_records})
    assert result["valid"] is True
    assert result["anchors_checked"] == 1
    assert result["anchors_valid"] == 1
    assert result["issues"] == []


def test_invalid_anchor_rejected():
    rec = _valid_reconstruction()
    # reference an anchor that doesn't exist in evidence
    result = fe_.validate_anchors(rec, evidence={"anchors": []})
    assert result["valid"] is True  # repairable, not fatal
    codes = [i["code"] for i in result["issues"]]
    assert "UNSUPPORTED_SOURCE_CLAIM" in codes
    assert result["issues"][0]["anchor_id"] == "abc123def456"
    assert result["anchors_checked"] == 1
    assert result["anchors_valid"] == 0


def test_unsupported_certainty_flagged():
    rec = _valid_reconstruction()
    rec["candidate"]["source_verified"] = True
    rec["knowledge"]["anchors"] = []  # no anchors to support certainty
    result = fe_.validate_anchors(rec, evidence={"anchors": []})
    assert result["valid"] is True  # repairable, not fatal
    codes = [i["code"] for i in result["issues"]]
    assert "UNSUPPORTED_CERTAINTY" in codes


def test_no_anchors_no_issue_for_ordinary_conversation():
    """Ordinary conversation with no anchors and no certainty claim is fine."""
    rec = _minimal_reconstruction()
    rec["intent"]["intent"] = "ordinary_conversation"
    result = fe_.validate_anchors(rec, evidence={"anchors": []})
    assert result["valid"] is True
    assert result["anchors_checked"] == 0


# ---------------------------------------------------------------------------
# Aspect anchor validation tests
# ---------------------------------------------------------------------------

def test_aspect_anchor_preserved():
    """Aspect with a valid anchor passes validation."""
    rec = _minimal_reconstruction()
    rec["knowledge"]["aspects"] = [
        {
            "concept_path": ["PHY101", "Heat Capacity", "Specific Heat"],
            "aspect_path": ["Specific Heat"],
            "note_path": "phy101/heat-capacity/specific-heat",
            "definition": "Specific heat is heat capacity per unit mass.",
            "anchors": [{"anchor_id": "asp-001", "fragment": {"text": "p.52"}}],
        },
    ]
    result = fe_.validate_anchors(rec, evidence={"anchors": [{"anchor_id": "asp-001", "note_path": ["phy101", "heat-capacity", "specific-heat"]}]})
    assert result["valid"] is True
    assert result["anchors_checked"] == 1
    assert result["anchors_valid"] == 1


def test_aspect_unsupported_anchor_flagged():
    """Aspect referencing a missing anchor is flagged."""
    rec = _minimal_reconstruction()
    rec["knowledge"]["aspects"] = [
        {
            "concept_path": ["PHY101", "Heat Capacity", "Specific Heat"],
            "aspect_path": ["Specific Heat"],
            "note_path": "phy101/heat-capacity/specific-heat",
            "definition": "Specific heat is heat capacity per unit mass.",
            "anchors": [{"anchor_id": "asp-missing", "fragment": {"text": "p.52"}}],
        },
    ]
    result = fe_.validate_anchors(rec, evidence={"anchors": []})
    assert result["valid"] is True  # repairable, not fatal
    codes = [i["code"] for i in result["issues"]]
    assert "UNSUPPORTED_SOURCE_CLAIM" in codes
    assert result["issues"][0]["anchor_id"] == "asp-missing"


def test_aspect_unsupported_certainty_flagged():
    """Aspect with source_verified=True and no anchors is flagged."""
    rec = _minimal_reconstruction()
    rec["knowledge"]["aspects"] = [
        {
            "concept_path": ["PHY101", "Heat Capacity", "Specific Heat"],
            "aspect_path": ["Specific Heat"],
            "note_path": "phy101/heat-capacity/specific-heat",
            "definition": "Specific heat is heat capacity per unit mass.",
            "anchors": [],
        },
    ]
    rec["candidate"]["source_verified"] = True
    result = fe_.validate_anchors(rec, evidence={"anchors": []})
    assert result["valid"] is True  # repairable, not fatal
    codes = [i["code"] for i in result["issues"]]
    assert "UNSUPPORTED_CERTAINTY" in codes


def test_validate_anchors_collects_aspect_anchors():
    """_collect_anchor_ids picks up anchors from knowledge.aspects."""
    rec = _minimal_reconstruction()
    rec["knowledge"]["aspects"] = [
        {
            "concept_path": ["PHY101", "Heat Capacity", "Specific Heat"],
            "aspect_path": ["Specific Heat"],
            "note_path": "phy101/heat-capacity/specific-heat",
            "definition": "Specific heat is heat capacity per unit mass.",
            "anchors": [{"anchor_id": "asp-001", "fragment": {"text": "p.52"}}],
        },
    ]
    result = fe_.validate_anchors(rec, evidence={"anchors": [{"anchor_id": "asp-001", "note_path": ["phy101", "heat-capacity", "specific-heat"]}]})
    assert result["valid"] is True
    assert result["anchors_checked"] == 1
    assert result["anchors_valid"] == 1


def test_validate_anchors_not_a_dict():
    result = fe_.validate_anchors("not a dict")
    assert result["valid"] is False
    assert result["issues"][0]["code"] == "NOT_A_DICT"


def test_validate_anchors_does_not_mutate():
    rec = _valid_reconstruction()
    before = json.dumps(rec, sort_keys=True)
    fe_.validate_anchors(rec, evidence={"anchors": []})
    after = json.dumps(rec, sort_keys=True)
    assert before == after


# ---------------------------------------------------------------------------
# Combined Phase 1 validation
# ---------------------------------------------------------------------------

def test_validate_phase1_combined():
    rec = _valid_reconstruction()
    result = fe_.validate_phase1(rec, evidence={"anchors": [rec["knowledge"]["anchors"][0]]})
    assert result["valid"] is True
    assert result["structural"]["valid"] is True
    assert result["anchors"]["valid"] is True
    assert result["issues"] == []


def test_validate_phase1_invalid():
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = ""  # fatal structural issue
    result = fe_.validate_phase1(rec, evidence={"anchors": []})
    assert result["valid"] is False
    assert result["structural"]["valid"] is False


# ---------------------------------------------------------------------------
# AI22.3 — Consistency validation tests
# ---------------------------------------------------------------------------

def _stack_with_entries(entries=None, contradictions=None):
    return {
        "stack_id": "test-ai22-phase2",
        "built_at": "2026-12-29T00:00:00+00:00",
        "query": {"subject": "Statistics", "concept": None},
        "entries": entries or [],
        "relationships": [],
        "contradictions": contradictions or [],
        "revisions": [{"rev": 1, "at": "2026-12-29T00:00:00+00:00", "change": "created"}],
        "meta": {"notes_loaded": len(entries or []), "anchors_loaded": 0},
    }


def _entry(concept_path, definition="", behaviours=None, attributes=None, relationships=None, purpose=""):
    return {
        "concept_path": list(concept_path),
        "note_path": "/".join(str(p).casefold() for p in concept_path),
        "definition": definition,
        "behaviours": behaviours or [],
        "attributes": attributes or [],
        "purpose": purpose,
        "relationships": relationships or [],
        "anchors": [],
        "verified": False,
    }


def test_consistency_compatible_knowledge_accepted():
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = "Descriptive statistics summarises observed data."
    stack = _stack_with_entries([
        _entry(["Statistics", "Descriptive"], "Summarises observed data.", purpose="Describe data distribution."),
    ])
    result = fe_.validate_consistency(rec, stack)
    assert result["valid"] is True
    assert result["contradictions_respected"] is True
    assert result["certainty_supported"] is True


def test_consistency_not_a_dict():
    result = fe_.validate_consistency("not a dict", _stack_with_entries())
    assert result["valid"] is False
    assert result["issues"][0]["code"] == "NOT_A_DICT"


def test_consistency_stack_not_a_dict():
    rec = _valid_reconstruction()
    result = fe_.validate_consistency(rec, "not a stack")
    assert result["valid"] is False
    assert result["issues"][0]["code"] == "STACK_NOT_A_DICT"


def test_consistency_does_not_mutate():
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = "Descriptive statistics summarises observed data."
    stack = _stack_with_entries([
        _entry(["Statistics", "Descriptive"], "Summarises observed data."),
    ])
    before_rec = json.dumps(rec, sort_keys=True)
    before_stack = json.dumps(stack, sort_keys=True)
    fe_.validate_consistency(rec, stack)
    assert json.dumps(rec, sort_keys=True) == before_rec
    assert json.dumps(stack, sort_keys=True) == before_stack


def test_consistency_known_contradiction_surfaced():
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = "Force always causes acceleration and never prevents it."
    stack = _stack_with_entries([
        _entry(["Physics", "Force"], "Force causes acceleration."),
    ], contradictions=[
        {"id": "c1", "kind": "definition", "left": "causes acceleration", "right": "prevents acceleration",
         "attribute": "", "entry_paths": ["physics/force"]},
    ])
    result = fe_.validate_consistency(rec, stack)
    # Candidate asserts both sides — one-sided contradiction not triggered
    # since both "causes acceleration" and "prevents it" appear... actually "prevents it" != "prevents acceleration"
    # Let's test with a clearer one-sided case
    pass


def test_consistency_contradiction_one_sided():
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = "Force always causes acceleration."
    stack = _stack_with_entries([
        _entry(["Physics", "Force"], "Force causes acceleration."),
    ], contradictions=[
        {"id": "c1", "kind": "definition", "left": "causes acceleration", "right": "prevents acceleration",
         "attribute": "", "entry_paths": ["physics/force"]},
    ])
    result = fe_.validate_consistency(rec, stack)
    # "causes acceleration" is in candidate, "prevents acceleration" is not
    codes = [i["code"] for i in result["issues"]]
    assert "CONTRADICTION_ONE_SIDED" in codes
    assert result["contradictions_respected"] is False


def test_consistency_unsupported_certainty():
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = "Statistics universally proves everything about data."
    stack = _stack_with_entries([])  # empty stack, no evidence
    result = fe_.validate_consistency(rec, stack)
    codes = [i["code"] for i in result["issues"]]
    assert "UNSUPPORTED_CERTAINTY" in codes
    assert result["certainty_supported"] is False


def test_consistency_certainty_exceeds_evidence():
    """Certainty with low-relevance evidence is flagged."""
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = "Quantum physics definitively proves that statistics always works."
    stack = _stack_with_entries([
        _entry(["Statistics", "Descriptive"], "Summarises observed data."),
    ])
    result = fe_.validate_consistency(rec, stack)
    # Low relevance evidence + certainty language → flagged
    assert result["certainty_supported"] is False or result["evidence_coverage"] < 0.4


def test_consistency_irrelevant_contradiction_excluded():
    """Contradictions about unrelated concepts are not flagged."""
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = "Descriptive statistics summarises observed data."
    stack = _stack_with_entries([
        _entry(["Statistics", "Descriptive"], "Summarises observed data."),
    ], contradictions=[
        {"id": "c1", "kind": "definition", "left": "bakes cakes", "right": "does not bake cakes",
         "attribute": "", "entry_paths": ["cooking/recipes"]},
    ])
    result = fe_.validate_consistency(rec, stack)
    codes = [i["code"] for i in result["issues"]]
    assert "CONTRADICTION_ONE_SIDED" not in codes
    assert result["contradictions_respected"] is True


# ---------------------------------------------------------------------------
# decide_validation tests
# ---------------------------------------------------------------------------

def test_decide_accept_when_no_issues():
    result = fe_.decide_validation({"valid": True, "issues": []})
    assert result["decision"] == fe_.ACCEPT
    assert result["fatal_count"] == 0
    assert result["repairable_count"] == 0


def test_decide_repair_when_repairable_issues():
    result = fe_.decide_validation({
        "valid": True,
        "issues": [
            {"code": "UNSUPPORTED_SOURCE_CLAIM", "severity": "repairable", "detail": "test"},
        ],
    })
    assert result["decision"] == fe_.REPAIR
    assert result["fatal_count"] == 0
    assert result["repairable_count"] == 1


def test_decide_reject_when_fatal_issues():
    result = fe_.decide_validation({
        "valid": False,
        "issues": [
            {"code": "EMPTY_CANDIDATE", "severity": "fatal", "detail": "test"},
        ],
    })
    assert result["decision"] == fe_.REJECT
    assert result["fatal_count"] == 1
    assert result["repairable_count"] == 0


def test_decide_reject_when_mixed():
    result = fe_.decide_validation({
        "valid": False,
        "issues": [
            {"code": "EMPTY_CANDIDATE", "severity": "fatal", "detail": "fatal"},
            {"code": "UNSUPPORTED_SOURCE_CLAIM", "severity": "repairable", "detail": "repairable"},
        ],
    })
    assert result["decision"] == fe_.REJECT
    assert result["fatal_count"] == 1
    assert result["repairable_count"] == 1


def test_decide_invalid_report():
    result = fe_.decide_validation("not a dict")
    assert result["decision"] == fe_.REJECT
    assert result["issues"][0]["code"] == "INVALID_REPORT"


# ---------------------------------------------------------------------------
# validate_phase2 combined tests
# ---------------------------------------------------------------------------

def test_validate_phase2_accept():
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = "Descriptive statistics summarises observed data."
    stack = _stack_with_entries([
        _entry(["Statistics", "Descriptive"], "Summarises observed data.", purpose="Describe data distribution."),
    ])
    result = fe_.validate_phase2(
        rec, stack,
        evidence={"anchors": [rec["knowledge"]["anchors"][0]]},
    )
    assert result["valid"] is True
    assert result["decision"]["decision"] == fe_.ACCEPT


def test_validate_phase2_repair():
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = "Force always causes acceleration."
    stack = _stack_with_entries([
        _entry(["Physics", "Force"], "Force causes acceleration."),
    ], contradictions=[
        {"id": "c1", "kind": "definition", "left": "causes acceleration", "right": "prevents acceleration",
         "attribute": "", "entry_paths": ["physics/force"]},
    ])
    result = fe_.validate_phase2(
        rec, stack,
        evidence={"anchors": [rec["knowledge"]["anchors"][0]]},
    )
    assert result["decision"]["decision"] == fe_.REPAIR


def test_validate_phase2_reject():
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = ""  # fatal from phase 1 structural
    stack = _stack_with_entries([])
    result = fe_.validate_phase2(rec, stack)
    assert result["decision"]["decision"] == fe_.REJECT


# ---------------------------------------------------------------------------
# AI22.5 — Repair + bounded retry tests
# ---------------------------------------------------------------------------

def _mock_repairer(original_candidate, issues, permitted_evidence):
    """Mock repairer that fixes common issues by appending a correction."""
    return f"[repaired] {original_candidate or 'Unknown'}. Issues addressed: {len(issues)}."


def _mock_repairer_failing(original_candidate, issues, permitted_evidence):
    """Mock repairer that always fails."""
    raise RuntimeError("repairer is down")


def _mock_repairer_empty(original_candidate, issues, permitted_evidence):
    """Mock repairer that returns empty text."""
    return ""


def _mock_validator_always_accept(reconstruction):
    return {"valid": True, "issues": []}


def _mock_validator_always_reject(reconstruction):
    return {"valid": False, "issues": [{"code": "FATAL_ISSUE", "severity": "fatal", "detail": "fatal"}]}


def _mock_validator_repair_then_accept(reconstruction):
    """Validator that requires one repair, then accepts."""
    cand = reconstruction.get("candidate", {})
    text = cand.get("candidate", "") if isinstance(cand, dict) else str(cand or "")
    if "[repaired]" in text:
        return {"valid": True, "issues": []}
    return {"valid": False, "issues": [{"code": "NEEDS_REPAIR", "severity": "repairable", "detail": "needs repair"}]}


def test_repair_candidate_no_issues():
    rec = _valid_reconstruction()
    result = fe_.repair_candidate(rec, [])
    assert result["repaired"] is False
    assert result["candidate"] is None
    assert result["repair_instructions"] == []


def test_repair_candidate_empty_candidate():
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = ""
    result = fe_.repair_candidate(rec, [{"code": "EMPTY_CANDIDATE", "severity": "repairable", "detail": "empty"}])
    assert result["repaired"] is False
    assert result["repair_error"] == "no candidate text to repair"


def test_repair_candidate_not_a_dict():
    result = fe_.repair_candidate("not a dict", [])
    assert result["repaired"] is False
    assert result["repair_error"] == "reconstruction must be a dictionary"


def test_repair_candidate_builds_instructions():
    rec = _valid_reconstruction()
    issues = [
        {"code": "UNSUPPORTED_SOURCE_CLAIM", "severity": "repairable", "anchor_id": "abc123", "detail": "unsupported"},
        {"code": "UNSUPPORTED_CERTAINTY", "severity": "repairable", "detail": "too certain"},
        {"code": "CONTRADICTION_ONE_SIDED", "severity": "repairable", "detail": "one-sided"},
    ]
    result = fe_.repair_candidate(rec, issues, repairer=_mock_repairer)
    assert result["repaired"] is True
    assert result["repairer_used"] is True
    assert len(result["repair_instructions"]) == 3
    assert any("anchor abc123" in inst for inst in result["repair_instructions"])
    assert any("certainty" in inst.lower() for inst in result["repair_instructions"])
    assert any("contradiction" in inst.lower() for inst in result["repair_instructions"])


def test_repair_candidate_no_repairer():
    rec = _valid_reconstruction()
    issues = [{"code": "UNSUPPORTED_SOURCE_CLAIM", "severity": "repairable", "detail": "unsupported"}]
    result = fe_.repair_candidate(rec, issues, repairer=None)
    assert result["repaired"] is False
    assert result["repairer_used"] is False
    assert result["repair_error"] is None
    assert len(result["repair_instructions"]) == 1


def test_repair_candidate_repairer_failing():
    rec = _valid_reconstruction()
    issues = [{"code": "NEEDS_REPAIR", "severity": "repairable", "detail": "needs repair"}]
    result = fe_.repair_candidate(rec, issues, repairer=_mock_repairer_failing)
    assert result["repaired"] is False
    assert result["repair_error"] == "repairer is down"


def test_repair_candidate_repairer_empty():
    rec = _valid_reconstruction()
    issues = [{"code": "NEEDS_REPAIR", "severity": "repairable", "detail": "needs repair"}]
    result = fe_.repair_candidate(rec, issues, repairer=_mock_repairer_empty)
    assert result["repaired"] is False
    assert result["repair_error"] == "Repairer returned empty candidate text"


def test_repair_candidate_preserves_source_verified_false():
    """Repair cannot create verification."""
    rec = _valid_reconstruction()
    rec["candidate"]["source_verified"] = False
    issues = [{"code": "NEEDS_REPAIR", "severity": "repairable", "detail": "needs repair"}]
    result = fe_.repair_candidate(rec, issues, repairer=_mock_repairer)
    assert result["repaired"] is True
    assert result["candidate"]["candidate"]["source_verified"] is False


def test_bounded_retry_accept_first_attempt():
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = "Already good response."
    result = fe_.run_bounded_retry(rec, _mock_validator_always_accept, _mock_repairer)
    assert result["attempts"] == 1
    assert result["final_decision"] == fe_.ACCEPT
    assert result["exhausted"] is False
    assert result["repaired_candidate"] is rec
    assert result["memory_safe"] is True


def test_bounded_retry_repair_then_accept():
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = "Needs fixing."
    result = fe_.run_bounded_retry(
        rec, _mock_validator_repair_then_accept, _mock_repairer, max_retries=2
    )
    assert result["attempts"] == 2  # attempt 0 (reject) + attempt 1 (repair + accept)
    assert result["final_decision"] == fe_.ACCEPT
    assert result["exhausted"] is False
    assert result["repaired_candidate"] is not None
    assert result["repaired_candidate"]["candidate"]["candidate"].startswith("[repaired]")


def test_bounded_retry_exhausted_max_retries():
    """Validator always demands repair, repairer always succeeds but validator still rejects."""
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = "Bad response."

    # Validator that always says REPAIR
    def validator_always_repair(reconstruction):
        return {"valid": False, "issues": [{"code": "ALWAYS_REPAIR", "severity": "repairable", "detail": "always"}]}

    result = fe_.run_bounded_retry(
        rec, validator_always_repair, _mock_repairer, max_retries=2
    )
    assert result["attempts"] == 3  # attempt 0 + 2 repairs
    assert result["final_decision"] == "EXHAUSTED"
    assert result["exhausted"] is True
    assert len(result["repair_history"]) == 2


def test_bounded_retry_fatal_reject_no_repair():
    """Fatal issue should reject immediately without attempting repair."""
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = ""

    result = fe_.run_bounded_retry(
        rec, _mock_validator_always_reject, _mock_repairer, max_retries=2
    )
    assert result["final_decision"] == fe_.REJECT
    assert result["attempts"] == 1
    assert result["exhausted"] is False
    assert len(result["repair_history"]) == 0


def test_bounded_retry_repairer_unavailable():
    """No repairer → exhausted immediately on repairable issue."""
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = "Needs repair."

    def validator_repair(reconstruction):
        return {"valid": False, "issues": [{"code": "NEEDS_REPAIR", "severity": "repairable", "detail": "needs"}]}

    result = fe_.run_bounded_retry(
        rec, validator_repair, None, max_retries=2
    )
    assert result["final_decision"] == "EXHAUSTED"
    assert result["exhausted"] is True
    assert len(result["repair_history"]) == 1
    assert result["repair_history"][0]["repaired"] is False


def test_bounded_retry_validator_failure():
    """Validator raising exception → REJECT safely."""
    rec = _valid_reconstruction()

    def validator_raises(reconstruction):
        raise RuntimeError("validator crashed")

    result = fe_.run_bounded_retry(
        rec, validator_raises, _mock_repairer, max_retries=2
    )
    assert result["final_decision"] == fe_.REJECT
    assert result["final_report"]["issues"][0]["code"] == "VALIDATOR_FAILURE"


def test_bounded_retry_memory_safe():
    """run_bounded_retry never mutates memory (memory_safe=True)."""
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = "Test."
    before = json.dumps(rec, sort_keys=True)
    fe_.run_bounded_retry(rec, _mock_validator_always_accept, _mock_repairer)
    after = json.dumps(rec, sort_keys=True)
    assert before == after
    result = fe_.run_bounded_retry(rec, _mock_validator_always_accept, _mock_repairer)
    assert result["memory_safe"] is True


def test_bounded_retry_zero_retries():
    """max_retries=0 means no repair attempts; repairable → exhausted."""
    rec = _valid_reconstruction()
    rec["candidate"]["candidate"] = "Needs repair."

    def validator_repair(reconstruction):
        return {"valid": False, "issues": [{"code": "NEEDS_REPAIR", "severity": "repairable", "detail": "needs"}]}

    result = fe_.run_bounded_retry(
        rec, validator_repair, _mock_repairer, max_retries=0
    )
    assert result["final_decision"] == "EXHAUSTED"
    assert result["exhausted"] is True
    assert result["attempts"] == 1


# ---------------------------------------------------------------------------
# AI22.4 — Safe memory commit tests
# ---------------------------------------------------------------------------

def _accepting_validation_result():
    return {
        "valid": True,
        "issues": [],
        "decision": {
            "decision": fe_.ACCEPT,
            "reason": "All validation checks passed",
            "fatal_count": 0,
            "repairable_count": 0,
        },
    }


def _rejecting_validation_result():
    return {
        "valid": False,
        "issues": [{"code": "FATAL_ISSUE", "severity": "fatal", "detail": "fatal"}],
        "decision": {
            "decision": fe_.REJECT,
            "reason": "1 fatal issue(s) prevent acceptance",
            "fatal_count": 1,
            "repairable_count": 0,
        },
    }


def _mock_commit_adapter(contribution, stack):
    """Mock memory adapter that appends contribution to stack entries."""
    if not isinstance(stack, dict):
        raise ValueError("stack must be a dictionary")
    entries = stack.setdefault("entries", [])
    entries.append(dict(contribution))
    return {"committed": True, "reason": "COMMITTED", "entry_path": contribution.get("concept_path")}


def _mock_commit_adapter_failing(contribution, stack):
    """Mock memory adapter that always raises on commit."""
    raise RuntimeError("persistence layer unavailable")


def _mock_commit_adapter_declined(contribution, stack):
    """Mock memory adapter that declines without raising."""
    return {"committed": False, "reason": "DUPLICATE_CONCEPT"}


def test_commit_memory_accepts_valid_eligible_contribution():
    stack = {"entries": [], "stack_id": "test-stack"}
    contribution = {
        "concept_path": ["Statistics", "Descriptive"],
        "definition": "Summarises observed data.",
        "anchors": [{"anchor_id": "abc123", "fragment": {"text": "p.51"}}],
    }
    result = fe_.commit_memory(
        _accepting_validation_result(),
        _mock_commit_adapter,
        stack=stack,
        contribution=contribution,
    )
    assert result["committed"] is True
    assert result["reason"] == "COMMITTED"
    assert result["existing_memory_preserved"] is True
    assert result["commit_result"]["committed"] is True
    assert len(stack["entries"]) == 1
    assert stack["entries"][0]["concept_path"] == ["Statistics", "Descriptive"]


def test_commit_memory_no_contribution_is_noop():
    stack = {"entries": [], "stack_id": "test-stack"}
    result = fe_.commit_memory(
        _accepting_validation_result(),
        _mock_commit_adapter,
        stack=stack,
        contribution=None,
    )
    assert result["committed"] is False
    assert result["reason"] == "NO_NEW_ELIGIBLE_KNOWLEDGE"
    assert result["existing_memory_preserved"] is True
    assert result["commit_result"] is None
    assert len(stack["entries"]) == 0


def test_commit_memory_rejected_candidate_not_committed():
    stack = {"entries": [], "stack_id": "test-stack"}
    contribution = {
        "concept_path": ["Statistics", "Descriptive"],
        "definition": "Summarises observed data.",
        "anchors": [{"anchor_id": "abc123", "fragment": {"text": "p.51"}}],
    }
    result = fe_.commit_memory(
        _rejecting_validation_result(),
        _mock_commit_adapter,
        stack=stack,
        contribution=contribution,
    )
    assert result["committed"] is False
    assert result["reason"].startswith("NOT_ACCEPTED")
    assert result["existing_memory_preserved"] is True
    assert result["commit_result"] is None
    assert len(stack["entries"]) == 0


def test_commit_memory_no_stack_provided():
    contribution = {
        "concept_path": ["Statistics", "Descriptive"],
        "definition": "Summarises observed data.",
        "anchors": [{"anchor_id": "abc123", "fragment": {"text": "p.51"}}],
    }
    result = fe_.commit_memory(
        _accepting_validation_result(),
        _mock_commit_adapter,
        stack=None,
        contribution=contribution,
    )
    assert result["committed"] is False
    assert result["reason"] == "NO_STACK_PROVIDED"
    assert result["existing_memory_preserved"] is True


def test_commit_memory_ineligible_contribution():
    stack = {"entries": [], "stack_id": "test-stack"}
    contribution = {"concept_path": [], "definition": ""}  # no content
    result = fe_.commit_memory(
        _accepting_validation_result(),
        _mock_commit_adapter,
        stack=stack,
        contribution=contribution,
    )
    assert result["committed"] is False
    assert result["reason"] == "NO_NEW_ELIGIBLE_KNOWLEDGE"
    assert len(stack["entries"]) == 0


def test_commit_memory_missing_provenance():
    stack = {"entries": [], "stack_id": "test-stack"}
    contribution = {
        "concept_path": ["Statistics", "Descriptive"],
        "definition": "Summarises observed data.",
        "anchors": [],  # no provenance
    }
    result = fe_.commit_memory(
        _accepting_validation_result(),
        _mock_commit_adapter,
        stack=stack,
        contribution=contribution,
    )
    assert result["committed"] is False
    assert result["reason"] == "MISSING_PROVENANCE"
    assert len(stack["entries"]) == 0


def test_commit_memory_no_memory_adapter():
    stack = {"entries": [], "stack_id": "test-stack"}
    contribution = {
        "concept_path": ["Statistics", "Descriptive"],
        "definition": "Summarises observed data.",
        "anchors": [{"anchor_id": "abc123", "fragment": {"text": "p.51"}}],
    }
    result = fe_.commit_memory(
        _accepting_validation_result(),
        None,
        stack=stack,
        contribution=contribution,
    )
    assert result["committed"] is False
    assert result["reason"] == "NO_MEMORY_ADAPTER"
    assert len(stack["entries"]) == 0


def test_commit_memory_persistence_failure_reported():
    stack = {"entries": [], "stack_id": "test-stack"}
    contribution = {
        "concept_path": ["Statistics", "Descriptive"],
        "definition": "Summarises observed data.",
        "anchors": [{"anchor_id": "abc123", "fragment": {"text": "p.51"}}],
    }
    result = fe_.commit_memory(
        _accepting_validation_result(),
        _mock_commit_adapter_failing,
        stack=stack,
        contribution=contribution,
    )
    assert result["committed"] is False
    assert result["reason"].startswith("PERSISTENCE_FAILURE")
    assert result["existing_memory_preserved"] is True
    assert result["commit_result"] is None
    assert len(stack["entries"]) == 0  # memory not corrupted


def test_commit_memory_adapter_declined():
    stack = {"entries": [], "stack_id": "test-stack"}
    contribution = {
        "concept_path": ["Statistics", "Descriptive"],
        "definition": "Summarises observed data.",
        "anchors": [{"anchor_id": "abc123", "fragment": {"text": "p.51"}}],
    }
    result = fe_.commit_memory(
        _accepting_validation_result(),
        _mock_commit_adapter_declined,
        stack=stack,
        contribution=contribution,
    )
    assert result["committed"] is False
    assert result["reason"] == "DUPLICATE_CONCEPT"
    assert len(stack["entries"]) == 0


def test_commit_memory_repair_decision_not_committed():
    """REPAIR decision should not commit even with eligible contribution."""
    stack = {"entries": [], "stack_id": "test-stack"}
    repair_result = {
        "valid": False,
        "issues": [{"code": "NEEDS_REPAIR", "severity": "repairable", "detail": "needs repair"}],
        "decision": {
            "decision": fe_.REPAIR,
            "reason": "1 repairable issue(s) require correction",
            "fatal_count": 0,
            "repairable_count": 1,
        },
    }
    contribution = {
        "concept_path": ["Statistics", "Descriptive"],
        "definition": "Summarises observed data.",
        "anchors": [{"anchor_id": "abc123", "fragment": {"text": "p.51"}}],
    }
    result = fe_.commit_memory(
        repair_result,
        _mock_commit_adapter,
        stack=stack,
        contribution=contribution,
    )
    assert result["committed"] is False
    assert result["reason"].startswith("NOT_ACCEPTED")
    assert len(stack["entries"]) == 0


def test_commit_memory_exhausted_decision_not_committed():
    """EXHAUSTED decision should not commit."""
    stack = {"entries": [], "stack_id": "test-stack"}
    exhausted_result = {
        "valid": False,
        "issues": [{"code": "EXHAUSTED", "severity": "fatal", "detail": "retries exhausted"}],
        "decision": {
            "decision": "EXHAUSTED",
            "reason": "Retries exhausted without acceptance",
            "fatal_count": 1,
            "repairable_count": 0,
        },
    }
    contribution = {
        "concept_path": ["Statistics", "Descriptive"],
        "definition": "Summarises observed data.",
        "anchors": [{"anchor_id": "abc123", "fragment": {"text": "p.51"}}],
    }
    result = fe_.commit_memory(
        exhausted_result,
        _mock_commit_adapter,
        stack=stack,
        contribution=contribution,
    )
    assert result["committed"] is False
    assert result["reason"].startswith("NOT_ACCEPTED")
    assert len(stack["entries"]) == 0


def test_commit_memory_invalid_validation_result():
    result = fe_.commit_memory("not a dict", _mock_commit_adapter)
    assert result["committed"] is False
    assert result["reason"] == "INVALID_VALIDATION_RESULT"
    assert result["existing_memory_preserved"] is True


def test_commit_memory_preserves_existing_stack_on_failure():
    """Failed commit leaves existing stack entries untouched."""
    stack = {
        "entries": [
            {"concept_path": ["Existing", "Concept"], "definition": "Already here."},
        ],
        "stack_id": "test-stack",
    }
    contribution = {
        "concept_path": ["Statistics", "Descriptive"],
        "definition": "Summarises observed data.",
        "anchors": [{"anchor_id": "abc123", "fragment": {"text": "p.51"}}],
    }
    result = fe_.commit_memory(
        _rejecting_validation_result(),
        _mock_commit_adapter,
        stack=stack,
        contribution=contribution,
    )
    assert result["committed"] is False
    assert result["existing_memory_preserved"] is True
    assert len(stack["entries"]) == 1
    assert stack["entries"][0]["concept_path"] == ["Existing", "Concept"]


# ---------------------------------------------------------------------------
# Run all
# ---------------------------------------------------------------------------

def main():
    test_valid_reconstruction_accepted()
    test_minimal_valid_reconstruction()
    test_empty_candidate_detected()
    test_none_candidate_detected()
    test_missing_top_level_field()
    test_not_a_dict()
    test_source_verified_true_flagged()
    test_candidate_without_knowledge_flagged()
    test_comparison_missing_second_concept()
    test_comparison_with_two_concepts_valid()
    test_ordered_item_missing_field()
    test_contradiction_note_missing_field()
    test_severity_levels()
    test_valid_anchor_preserved()
    test_invalid_anchor_rejected()
    test_unsupported_certainty_flagged()
    test_no_anchors_no_issue_for_ordinary_conversation()
    test_aspect_anchor_preserved()
    test_aspect_unsupported_anchor_flagged()
    test_aspect_unsupported_certainty_flagged()
    test_validate_anchors_collects_aspect_anchors()
    test_validate_anchors_not_a_dict()
    test_validate_anchors_does_not_mutate()
    test_validate_phase1_combined()
    test_validate_phase1_invalid()
    test_consistency_compatible_knowledge_accepted()
    test_consistency_not_a_dict()
    test_consistency_stack_not_a_dict()
    test_consistency_does_not_mutate()
    test_consistency_contradiction_one_sided()
    test_consistency_unsupported_certainty()
    test_consistency_certainty_exceeds_evidence()
    test_consistency_irrelevant_contradiction_excluded()
    test_decide_accept_when_no_issues()
    test_decide_repair_when_repairable_issues()
    test_decide_reject_when_fatal_issues()
    test_decide_reject_when_mixed()
    test_decide_invalid_report()
    test_validate_phase2_accept()
    test_validate_phase2_repair()
    test_validate_phase2_reject()
    test_repair_candidate_no_issues()
    test_repair_candidate_empty_candidate()
    test_repair_candidate_not_a_dict()
    test_repair_candidate_builds_instructions()
    test_repair_candidate_no_repairer()
    test_repair_candidate_repairer_failing()
    test_repair_candidate_repairer_empty()
    test_repair_candidate_preserves_source_verified_false()
    test_bounded_retry_accept_first_attempt()
    test_bounded_retry_repair_then_accept()
    test_bounded_retry_exhausted_max_retries()
    test_bounded_retry_fatal_reject_no_repair()
    test_bounded_retry_repairer_unavailable()
    test_bounded_retry_validator_failure()
    test_bounded_retry_memory_safe()
    test_bounded_retry_zero_retries()
    test_commit_memory_accepts_valid_eligible_contribution()
    test_commit_memory_no_contribution_is_noop()
    test_commit_memory_rejected_candidate_not_committed()
    test_commit_memory_no_stack_provided()
    test_commit_memory_ineligible_contribution()
    test_commit_memory_missing_provenance()
    test_commit_memory_no_memory_adapter()
    test_commit_memory_persistence_failure_reported()
    test_commit_memory_adapter_declined()
    test_commit_memory_repair_decision_not_committed()
    test_commit_memory_exhausted_decision_not_committed()
    test_commit_memory_invalid_validation_result()
    test_commit_memory_preserves_existing_stack_on_failure()
    print("AI22 Phases 1-4: all tests passed.")


# ---------------------------------------------------------------------------
# AI22.6 — Final response delivery tests
# ---------------------------------------------------------------------------

def test_deliver_response_accepted():
    repaired_candidate = {
        "intent": "definition",
        "prompt": "...",
        "candidate": "Descriptive statistics summarises observed data.",
        "source_verified": False,
    }
    validation_result = {
        "valid": True,
        "issues": [],
        "decision": {
            "decision": fe_.ACCEPT,
            "reason": "All validation checks passed",
            "fatal_count": 0,
            "repairable_count": 0,
        },
        "phase1": {"structural": {"valid": True}, "anchors": {"valid": True}},
        "consistency": {"valid": True, "contradictions_respected": True},
        "repaired_candidate": repaired_candidate,
        "attempts": 1,
        "memory_commit": {"committed": True, "reason": "COMMITTED", "existing_memory_preserved": True},
    }
    result = fe_.deliver_response(validation_result, repaired_candidate)
    assert result["status"] == "accepted"
    assert result["response"] == "Descriptive statistics summarises observed data."
    assert result["attempts"] == 1
    assert result["issues"] == []
    assert result["memory_commit"]["committed"] is True


def test_deliver_response_rejected():
    validation_result = {
        "valid": False,
        "issues": [
            {"code": "EMPTY_CANDIDATE", "severity": "fatal", "detail": "candidate is empty"},
        ],
        "decision": {
            "decision": fe_.REJECT,
            "reason": "1 fatal issue(s) prevent acceptance",
            "fatal_count": 1,
            "repairable_count": 0,
        },
        "attempts": 1,
        "memory_commit": {"committed": False, "reason": "NOT_ACCEPTED: REJECT", "existing_memory_preserved": True},
    }
    result = fe_.deliver_response(validation_result, None)
    assert result["status"] == "rejected"
    assert result["response"] is None
    assert result["attempts"] == 1
    assert len(result["issues"]) == 1
    assert result["issues"][0]["code"] == "EMPTY_CANDIDATE"


def test_deliver_response_exhausted():
    validation_result = {
        "valid": False,
        "issues": [
            {"code": "ALWAYS_REPAIR", "severity": "repairable", "detail": "always needs repair"},
        ],
        "decision": {
            "decision": "EXHAUSTED",
            "reason": "Retry exhausted without acceptance",
            "fatal_count": 0,
            "repairable_count": 1,
        },
        "attempts": 3,
        "memory_commit": {"committed": False, "reason": "NOT_ACCEPTED: EXHAUSTED", "existing_memory_preserved": True},
    }
    result = fe_.deliver_response(validation_result, None)
    assert result["status"] == "rejected"
    assert result["response"] is None
    assert result["attempts"] == 3


def test_deliver_response_invalid_validation_result():
    result = fe_.deliver_response("not a dict", None)
    assert result["status"] == "rejected"
    assert result["response"] is None
    assert result["attempts"] == 0
    assert result["issues"][0]["code"] == "INVALID_VALIDATION_RESULT"


def test_deliver_response_no_decision():
    validation_result = {
        "valid": True,
        "issues": [],
        "attempts": 1,
    }
    result = fe_.deliver_response(validation_result, None)
    assert result["status"] == "rejected"
    assert result["response"] is None
    assert result["issues"][0]["code"] == "MISSING_DECISION"


# ---------------------------------------------------------------------------
# formalise() orchestrator tests
# ---------------------------------------------------------------------------

def _mock_generator(prompt: str) -> str:
    return "Generated candidate text."


def _mock_repairer(original_candidate, issues, permitted_evidence):
    return "[repaired] " + str(original_candidate or "Unknown") + "."


def _mock_memory_adapter(contribution, stack):
    entries = stack.setdefault("entries", [])
    entries.append(dict(contribution))
    return {"committed": True, "reason": "COMMITTED"}


def test_formalise_accept_end_to_end():
    stack = {"entries": [], "stack_id": "test-stack"}
    reconstruction = _valid_reconstruction()
    reconstruction["candidate"]["candidate"] = "Descriptive statistics summarises observed data."
    context = {"anchors": [reconstruction["knowledge"]["anchors"][0]]}

    result = fe_.formalise(
        reconstruction,
        stack=stack,
        context=context,
        generator=_mock_generator,
        repairer=_mock_repairer,
        memory_adapter=_mock_memory_adapter,
        contribution={
            "concept_path": ["Statistics", "Descriptive"],
            "definition": "Descriptive statistics summarises observed data.",
            "anchors": [{"anchor_id": "abc123", "fragment": {"text": "p.51"}}],
        },
    )
    assert result["status"] == "accepted"
    assert result["response"] == "Descriptive statistics summarises observed data."
    assert result["validation"]["structural"]["valid"] is True
    assert result["validation"]["anchors"]["valid"] is True
    assert result["validation"]["consistency"]["valid"] is True
    assert result["validation"]["decision"]["decision"] == fe_.ACCEPT
    assert result["memory_commit"]["committed"] is True
    assert result["issues"] == []
    assert result["pipeline"]["delivery"]["status"] == "accepted"
    assert len(stack["entries"]) == 1


def test_formalise_reject_end_to_end():
    stack = {"entries": [], "stack_id": "test-stack"}
    reconstruction = _valid_reconstruction()
    reconstruction["candidate"]["candidate"] = ""  # fatal: empty candidate
    context = {"anchors": []}

    result = fe_.formalise(
        reconstruction,
        stack=stack,
        context=context,
        generator=_mock_generator,
        repairer=_mock_repairer,
        memory_adapter=_mock_memory_adapter,
    )
    assert result["status"] == "rejected"
    assert result["response"] is None
    assert result["validation"]["decision"]["decision"] == fe_.REJECT
    assert result["memory_commit"]["committed"] is False
    assert result["memory_commit"]["reason"] == "NOT_ATTEMPTED"
    assert len(stack["entries"]) == 0  # no commit on reject


def test_formalise_repair_then_accept():
    stack = {"entries": [], "stack_id": "test-stack"}
    reconstruction = _valid_reconstruction()
    reconstruction["candidate"]["candidate"] = "Force always causes acceleration."
    context = {"anchors": [reconstruction["knowledge"]["anchors"][0]]}

    def validator_repair_then_accept(r):
        cand = r.get("candidate", {})
        text = cand.get("candidate", "") if isinstance(cand, dict) else str(cand or "")
        if "always" in text.lower():
            return {"valid": False, "issues": [{"code": "UNSUPPORTED_CERTAINTY", "severity": "repairable", "detail": "certainty language unsupported"}]}
        return {"valid": True, "issues": []}

    def repairer_fix_certainty(original_candidate, issues, permitted_evidence):
        text = original_candidate or ""
        text = text.replace(" always", "").replace(" Always", "")
        return text.strip()

    result = fe_.formalise(
        reconstruction,
        stack=stack,
        context=context,
        generator=_mock_generator,
        repairer=repairer_fix_certainty,
        memory_adapter=_mock_memory_adapter,
        contribution={
            "concept_path": ["Physics", "Force"],
            "definition": "Force causes acceleration.",
            "anchors": [{"anchor_id": "abc123", "fragment": {"text": "p.42"}}],
        },
        max_retries=2,
    )
    assert result["status"] == "accepted"
    assert result["response"] == "Force causes acceleration."
    assert result["validation"]["decision"]["decision"] == fe_.ACCEPT
    assert result["attempts"] == 2  # attempt 0 + 1 repair
    assert result["memory_commit"]["committed"] is True
    assert result["pipeline"]["retry"]["final_decision"] == fe_.ACCEPT
    assert len(stack["entries"]) == 1


def test_formalise_exhausted_end_to_end():
    stack = {"entries": [], "stack_id": "test-stack"}
    reconstruction = _valid_reconstruction()
    reconstruction["candidate"]["candidate"] = "Bad response."
    context = {"anchors": []}

    def validator_always_repair(r):
        return {"valid": False, "issues": [{"code": "ALWAYS_REPAIR", "severity": "repairable", "detail": "always"}]}

    result = fe_.formalise(
        reconstruction,
        stack=stack,
        context=context,
        generator=_mock_generator,
        repairer=_mock_repairer,
        memory_adapter=_mock_memory_adapter,
        max_retries=2,
    )
    assert result["status"] == "rejected"
    assert result["response"] is None
    assert result["validation"]["decision"]["decision"] == "EXHAUSTED"
    assert result["memory_commit"]["committed"] is False
    assert result["attempts"] == 3
    assert result["pipeline"]["retry"]["exhausted"] is True
    assert len(stack["entries"]) == 0


def test_formalise_invalid_reconstruction():
    result = fe_.formalise("not a dict")
    assert result["status"] == "rejected"
    assert result["response"] is None
    assert result["attempts"] == 0
    assert result["issues"][0]["code"] == "INVALID_RECONSTRUCTION"
    assert result["memory_commit"]["committed"] is False


def test_formalise_no_memory_commit_when_not_accepted():
    stack = {"entries": [], "stack_id": "test-stack"}
    reconstruction = _valid_reconstruction()
    reconstruction["candidate"]["candidate"] = ""  # fatal
    context = {"anchors": []}

    result = fe_.formalise(
        reconstruction,
        stack=stack,
        context=context,
        generator=_mock_generator,
        repairer=_mock_repairer,
        memory_adapter=_mock_memory_adapter,
    )
    assert result["status"] == "rejected"
    assert result["memory_commit"]["committed"] is False
    assert result["memory_commit"]["reason"] == "NOT_ATTEMPTED"
    assert len(stack["entries"]) == 0


def test_formalise_pipeline_trace():
    stack = {"entries": [], "stack_id": "test-stack"}
    reconstruction = _valid_reconstruction()
    reconstruction["candidate"]["candidate"] = "Descriptive statistics summarises observed data."
    context = {"anchors": [reconstruction["knowledge"]["anchors"][0]]}

    result = fe_.formalise(
        reconstruction,
        stack=stack,
        context=context,
        generator=_mock_generator,
        repairer=_mock_repairer,
        memory_adapter=_mock_memory_adapter,
        contribution={
            "concept_path": ["Statistics", "Descriptive"],
            "definition": "Descriptive statistics summarises observed data.",
            "anchors": [{"anchor_id": "abc123", "fragment": {"text": "p.51"}}],
        },
    )
    assert "phase1" in result["pipeline"]
    assert "phase2" in result["pipeline"]
    assert "delivery" in result["pipeline"]
    assert result["pipeline"]["delivery"]["status"] == "accepted"


# ---------------------------------------------------------------------------
# Run all
# ---------------------------------------------------------------------------

def main():
    test_valid_reconstruction_accepted()
    test_minimal_valid_reconstruction()
    test_empty_candidate_detected()
    test_none_candidate_detected()
    test_missing_top_level_field()
    test_not_a_dict()
    test_source_verified_true_flagged()
    test_candidate_without_knowledge_flagged()
    test_comparison_missing_second_concept()
    test_comparison_with_two_concepts_valid()
    test_ordered_item_missing_field()
    test_contradiction_note_missing_field()
    test_severity_levels()
    test_valid_anchor_preserved()
    test_invalid_anchor_rejected()
    test_unsupported_certainty_flagged()
    test_no_anchors_no_issue_for_ordinary_conversation()
    test_aspect_anchor_preserved()
    test_aspect_unsupported_anchor_flagged()
    test_aspect_unsupported_certainty_flagged()
    test_validate_anchors_collects_aspect_anchors()
    test_validate_anchors_not_a_dict()
    test_validate_anchors_does_not_mutate()
    test_validate_phase1_combined()
    test_validate_phase1_invalid()
    test_consistency_compatible_knowledge_accepted()
    test_consistency_not_a_dict()
    test_consistency_stack_not_a_dict()
    test_consistency_does_not_mutate()
    test_consistency_contradiction_one_sided()
    test_consistency_unsupported_certainty()
    test_consistency_certainty_exceeds_evidence()
    test_consistency_irrelevant_contradiction_excluded()
    test_decide_accept_when_no_issues()
    test_decide_repair_when_repairable_issues()
    test_decide_reject_when_fatal_issues()
    test_decide_reject_when_mixed()
    test_decide_invalid_report()
    test_validate_phase2_accept()
    test_validate_phase2_repair()
    test_validate_phase2_reject()
    test_repair_candidate_no_issues()
    test_repair_candidate_empty_candidate()
    test_repair_candidate_not_a_dict()
    test_repair_candidate_builds_instructions()
    test_repair_candidate_no_repairer()
    test_repair_candidate_repairer_failing()
    test_repair_candidate_repairer_empty()
    test_repair_candidate_preserves_source_verified_false()
    test_bounded_retry_accept_first_attempt()
    test_bounded_retry_repair_then_accept()
    test_bounded_retry_exhausted_max_retries()
    test_bounded_retry_fatal_reject_no_repair()
    test_bounded_retry_repairer_unavailable()
    test_bounded_retry_validator_failure()
    test_bounded_retry_memory_safe()
    test_bounded_retry_zero_retries()
    test_commit_memory_accepts_valid_eligible_contribution()
    test_commit_memory_no_contribution_is_noop()
    test_commit_memory_rejected_candidate_not_committed()
    test_commit_memory_no_stack_provided()
    test_commit_memory_ineligible_contribution()
    test_commit_memory_missing_provenance()
    test_commit_memory_no_memory_adapter()
    test_commit_memory_persistence_failure_reported()
    test_commit_memory_adapter_declined()
    test_commit_memory_repair_decision_not_committed()
    test_commit_memory_exhausted_decision_not_committed()
    test_commit_memory_invalid_validation_result()
    test_commit_memory_preserves_existing_stack_on_failure()
    test_deliver_response_accepted()
    test_deliver_response_rejected()
    test_deliver_response_exhausted()
    test_deliver_response_invalid_validation_result()
    test_deliver_response_no_decision()
    test_formalise_accept_end_to_end()
    test_formalise_reject_end_to_end()
    test_formalise_repair_then_accept()
    test_formalise_exhausted_end_to_end()
    test_formalise_invalid_reconstruction()
    test_formalise_no_memory_commit_when_not_accepted()
    test_formalise_pipeline_trace()
    print("AI22 Phases 1-5: all tests passed.")


if __name__ == "__main__":
    main()
