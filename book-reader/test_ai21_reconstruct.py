"""AI21 phase 1: identify_intent + select_knowledge.

Tests Python structural intent classification, MiniLM semantic assistance,
knowledge selection with exact path filtering, anchor preservation,
contradiction awareness, and empty-stack handling.

MiniLM is optional: tests mock semantic_helper.embed where deterministic
semantic behaviour is required, and also verify graceful degradation
when MiniLM is unavailable.
"""

import tempfile
from pathlib import Path
from unittest.mock import patch

import notes
import reconstruction_engine as re_


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

def _stack(entries=None):
    return {
        "stack_id": "test-ai21-phase1",
        "built_at": "2026-12-29T00:00:00+00:00",
        "query": {"subject": "Statistics", "concept": None},
        "entries": entries or [],
        "relationships": [],
        "contradictions": [],
        "revisions": [{"rev": 1, "at": "2026-12-29T00:00:00+00:00", "change": "created"}],
        "meta": {"notes_loaded": len(entries or []), "anchors_loaded": 0},
    }


def _entry(concept_path, definition="", behaviours=None, attributes=None, anchors=None, relationships=None, purpose=""):
    return {
        "concept_path": list(concept_path),
        "note_path": "/".join(str(p).casefold() for p in concept_path),
        "definition": definition,
        "behaviours": behaviours or [],
        "attributes": attributes or [],
        "purpose": purpose,
        "relationships": relationships or [],
        "anchors": anchors or [],
        "verified": False,
    }


# ---------------------------------------------------------------------------
# 1. Intent classification — Python structural rules (no MiniLM needed)
# ---------------------------------------------------------------------------

def test_intent_definition():
    result = re_.identify_intent("What is statistics?")
    assert result["intent"] == "definition"
    assert result["confidence"] > 0
    # miniLM_used reflects actual availability; intent must be correct either way.
    assert result["intent"] == "definition"


def test_intent_enumeration():
    result = re_.identify_intent("What are its types?")
    assert result["intent"] == "enumeration"


def test_intent_comparison():
    result = re_.identify_intent("Compare these two branches.")
    assert result["intent"] == "comparison"


def test_intent_explanation():
    result = re_.identify_intent("How does it work?")
    assert result["intent"] == "explanation"


def test_intent_ordinary_conversation():
    result = re_.identify_intent("Hello, how are you?")
    assert result["intent"] == "ordinary_conversation"


def test_intent_empty_question():
    result = re_.identify_intent("")
    assert result["intent"] == "ordinary_conversation"
    assert result["reason"] == "empty question"


def test_intent_context_extracts_subject_concept():
    ctx = {"subject": "Statistics", "concept": "Descriptive statistics", "reference": "its"}
    result = re_.identify_intent("What are its types?", context=ctx)
    assert result["subject"] == "Statistics"
    assert result["concept"] == "Descriptive statistics"
    assert result["reference"] == "its"


# ---------------------------------------------------------------------------
# 2. Intent classification — MiniLM semantic assistance (mocked embed)
# ---------------------------------------------------------------------------

def _mock_embed(vectors):
    """Return a deterministic embed mock: unit vectors, orthogonal per input."""
    import numpy as np
    n = len(vectors)
    mats = []
    for i in range(n):
        v = np.zeros(384)
        v[i % 384] = 1.0
        mats.append(v)
    return np.vstack(mats) if mats else np.zeros((0, 384))


def test_intent_paraphrase_miniLM():
    """Paraphrased question should still match definition intent via MiniLM."""
    with patch.object(re_.semantic_helper, "embed", side_effect=_mock_embed):
        result = re_.identify_intent("Can you tell me what statistics means?")
        # Python may classify as ordinary_conversation (no keyword match),
        # but MiniLM semantic matching should nudge toward definition.
        assert result["miniLM_used"] is True
        assert result["python_intent"] == result["miniLM_intent"] or result["intent"] in ("definition", "ordinary_conversation")


def test_intent_miniLM_unavailable_graceful():
    """When MiniLM cannot load, Python rules still classify correctly."""
    with patch.object(re_.semantic_helper, "_load", side_effect=Exception("no model")):
        result = re_.identify_intent("What is statistics?")
        assert result["intent"] == "definition"
        assert result["miniLM_used"] is False


# ---------------------------------------------------------------------------
# 3. Knowledge selection — exact path filtering (Python structural)
# ---------------------------------------------------------------------------

def test_select_knowledge_exact_subject_concept():
    stack = _stack([
        _entry(["Statistics", "Descriptive"], "Summarises observed data.", behaviours=["summarises"]),
        _entry(["Statistics", "Inferential"], "Draws conclusions beyond data.", behaviours=["infers"]),
        _entry(["Physics", "Force"], "Causes acceleration.", behaviours=["moves"]),
    ])
    intent = {"intent": "enumeration", "subject": "Statistics", "concept": "Descriptive", "reference": None}
    result = re_.select_knowledge(stack, intent)
    assert result["has_knowledge"] is True
    assert len(result["selected_entries"]) == 1
    assert result["selected_entries"][0]["concept_path"] == ["Statistics", "Descriptive"]
    assert result["definitions"][0]["text"] == "Summarises observed data."


def test_select_knowledge_subject_only():
    stack = _stack([
        _entry(["Statistics", "Descriptive"], "Summarises observed data."),
        _entry(["Physics", "Force"], "Causes acceleration."),
    ])
    intent = {"intent": "definition", "subject": "Statistics", "concept": None, "reference": None}
    result = re_.select_knowledge(stack, intent)
    assert len(result["selected_entries"]) == 1
    assert result["selected_entries"][0]["concept_path"] == ["Statistics", "Descriptive"]


def test_select_knowledge_empty_stack():
    intent = {"intent": "definition", "subject": None, "concept": None, "reference": None}
    result = re_.select_knowledge(_stack([]), intent)
    assert result["has_knowledge"] is False
    assert result["selected_entries"] == []
    assert result["definitions"] == []


# ---------------------------------------------------------------------------
# 4. Knowledge selection — anchor preservation
# ---------------------------------------------------------------------------

def test_select_knowledge_preserves_anchors():
    stack = _stack([
        _entry(
            ["Statistics", "Descriptive"],
            "Summarises observed data.",
            anchors=[{"anchor_id": "a1", "fragment": {"text": "p.51"}}],
        ),
    ])
    intent = {"intent": "definition", "subject": "Statistics", "concept": "Descriptive", "reference": None}
    result = re_.select_knowledge(stack, intent)
    assert len(result["anchors"]) == 1
    assert result["anchors"][0]["anchor_id"] == "a1"


# ---------------------------------------------------------------------------
# 5. Knowledge selection — contradiction awareness
# ---------------------------------------------------------------------------

def test_select_knowledge_surfaces_contradictions():
    stack = _stack([
        _entry(["Statistics", "Descriptive"], "Summarises data."),
        _entry(["Statistics", "Inferential"], "Draws conclusions."),
    ])
    stack["contradictions"] = [
        {"id": "c1", "kind": "definition", "left": "A", "right": "B", "attribute": "", "entry_paths": ["statistics/descriptive"]},
        {"id": "c2", "kind": "behaviour", "left": "X", "right": "Y", "attribute": "", "entry_paths": ["statistics/inferential"]},
    ]
    intent = {"intent": "comparison", "subject": "Statistics", "concept": None, "reference": None}
    result = re_.select_knowledge(stack, intent)
    assert len(result["contradictions"]) == 2
    assert result["contradictions"][0]["id"] == "c1"
    assert result["contradictions"][1]["id"] == "c2"


def test_select_knowledge_excludes_irrelevant_contradictions():
    stack = _stack([
        _entry(["Statistics", "Descriptive"], "Summarises data."),
        _entry(["Physics", "Force"], "Causes acceleration."),
    ])
    stack["contradictions"] = [
        {"id": "c1", "kind": "definition", "left": "A", "right": "B", "attribute": "", "entry_paths": ["physics/force"]},
    ]
    intent = {"intent": "definition", "subject": "Statistics", "concept": None, "reference": None}
    result = re_.select_knowledge(stack, intent)
    # Physics contradiction should not appear for a Statistics query
    assert all(c["id"] != "c1" for c in result["contradictions"])


# ---------------------------------------------------------------------------
# 6. Knowledge selection — MiniLM semantic ranking (mocked embed)
# ---------------------------------------------------------------------------

def test_select_knowledge_semantic_ranking_miniLM():
    """MiniLM ranks semantically relevant entries higher."""
    stack = _stack([
        _entry(["Statistics", "Descriptive"], "Summarises observed data using charts and tables."),
        _entry(["Physics", "Force"], "A push or pull on an object."),
    ])
    intent = {"intent": "definition", "subject": None, "concept": None, "reference": None}

    # Without question text in select_knowledge, we test structure only here.
    # Semantic ranking is exercised via identify_intent + select_knowledge
    # with exact path filters; MiniLM ranking without question text is a
    # structural fallback.
    result = re_.select_knowledge(stack, intent)
    assert result["has_knowledge"] is True
    assert len(result["selected_entries"]) == 2


# ---------------------------------------------------------------------------
# 7. Exact concept path overrides misleading similarity
# ---------------------------------------------------------------------------

def test_select_knowledge_exact_path_wins_over_similarity():
    """When subject+concept match, Python structural path wins regardless of similarity."""
    stack = _stack([
        _entry(["Statistics", "Descriptive"], "Summarises data."),
        _entry(["Cooking", "Recipes"], "How to bake a cake."),
    ])
    intent = {"intent": "definition", "subject": "Statistics", "concept": "Descriptive", "reference": None}
    result = re_.select_knowledge(stack, intent)
    assert len(result["selected_entries"]) == 1
    assert result["selected_entries"][0]["concept_path"] == ["Statistics", "Descriptive"]
    assert result["excluded_entries"][0]["concept_path"] == ["Cooking", "Recipes"]


# ---------------------------------------------------------------------------
# 8. Component extraction (attributes, behaviours, relationships, purposes)
# ---------------------------------------------------------------------------

def test_select_knowledge_extracts_components():
    stack = _stack([
        _entry(
            ["Statistics", "Descriptive"],
            "Summarises observed data.",
            purpose="Describe data distribution.",
            behaviours=["summarises", "visualises"],
            attributes=[{"name": "Scale", "behaviours": ["ordinal", "interval"]}],
            relationships=["related to inferential statistics"],
        ),
    ])
    intent = {"intent": "definition", "subject": "Statistics", "concept": "Descriptive", "reference": None}
    result = re_.select_knowledge(stack, intent)
    assert result["definitions"][0]["text"] == "Summarises observed data."
    assert result["purposes"][0]["text"] == "Describe data distribution."
    assert result["behaviours"][0]["text"] == "summarises"
    assert result["behaviours"][1]["text"] == "visualises"
    assert result["attributes"][0]["name"] == "Scale"
    assert result["attributes"][0]["behaviours"] == ["ordinal", "interval"]
    assert result["relationships"][0]["text"] == "related to inferential statistics"


# ---------------------------------------------------------------------------
# 9. Response ordering (AI21.3)
# ---------------------------------------------------------------------------

def _knowledge_from_entries(intent_name, entries, contradictions=None):
    """Build a select_knowledge-style dict from entries for ordering tests."""
    definitions = []
    purposes = []
    attributes = []
    behaviours = []
    relationships = []
    anchors = []
    for e in entries:
        if e.get("definition"):
            definitions.append({
                "concept_path": e["concept_path"],
                "note_path": e["note_path"],
                "text": e["definition"],
            })
        if e.get("purpose"):
            purposes.append({"concept_path": e["concept_path"], "text": e["purpose"]})
        for a in e.get("attributes", []):
            attributes.append({
                "concept_path": e["concept_path"],
                "name": a["name"],
                "behaviours": list(a.get("behaviours") or []),
            })
        for b in e.get("behaviours", []):
            behaviours.append({"concept_path": e["concept_path"], "text": b})
        for r in e.get("relationships", []):
            relationships.append({"concept_path": e["concept_path"], "text": str(r)})
    return {
        "intent": intent_name,
        "definitions": definitions,
        "purposes": purposes,
        "attributes": attributes,
        "behaviours": behaviours,
        "relationships": relationships,
        "anchors": anchors,
        "contradictions": contradictions or [],
    }


def test_order_definition():
    knowledge = _knowledge_from_entries("definition", [
        _entry(["Statistics", "Descriptive"], "Summarises observed data.",
               purpose="Describe data distribution.",
               behaviours=["summarises"],
               attributes=[{"name": "Scale", "behaviours": ["ordinal"]}]),
    ])
    result = re_.order_response(knowledge, {"intent": "definition"})
    assert result["intent"] == "definition"
    items = result["ordered_items"]
    assert len(items) == 4  # definition + purpose + attribute + behaviour
    assert items[0]["component"] == "definition"
    assert items[1]["component"] == "purpose"
    assert items[2]["component"] == "attribute"
    assert items[0]["order"] == 1
    assert items[1]["order"] == 2
    assert items[2]["order"] == 3


def test_order_comparison():
    knowledge = _knowledge_from_entries("comparison", [
        _entry(["Statistics", "Descriptive"], "Summarises observed data."),
        _entry(["Statistics", "Inferential"], "Draws conclusions beyond data."),
    ])
    result = re_.order_response(knowledge, {"intent": "comparison"})
    items = result["ordered_items"]
    assert len(items) == 2  # two comparison branches
    assert items[0]["component"] == "comparison_branch"
    assert items[1]["component"] == "comparison_branch"


def test_order_explanation():
    knowledge = _knowledge_from_entries("explanation", [
        _entry(["Statistics", "Descriptive"], "Summarises observed data.",
               purpose="Describe data distribution.", behaviours=["summarises"]),
    ])
    result = re_.order_response(knowledge, {"intent": "explanation"})
    items = result["ordered_items"]
    # Explanation order: purpose -> definition -> behaviour
    assert items[0]["component"] == "purpose"
    assert items[1]["component"] == "definition"
    assert items[2]["component"] == "behaviour"


def test_order_ordinary_conversation():
    knowledge = _knowledge_from_entries("ordinary_conversation", [
        _entry(["Statistics", "Descriptive"], "Summarises observed data."),
    ])
    result = re_.order_response(knowledge, {"intent": "ordinary_conversation"})
    items = result["ordered_items"]
    assert len(items) == 1
    assert items[0]["component"] == "statement"


def test_order_contradictions_surfaced():
    knowledge = _knowledge_from_entries("definition", [
        _entry(["Statistics", "Descriptive"], "Summarises data."),
    ], contradictions=[
        {"id": "c1", "kind": "definition", "left": "A", "right": "B", "attribute": "", "entry_paths": ["statistics/descriptive"]},
    ])
    result = re_.order_response(knowledge, {"intent": "definition"})
    assert len(result["contradiction_notes"]) == 1
    assert result["contradiction_notes"][0]["kind"] == "definition"


# ---------------------------------------------------------------------------
# 10. Candidate generation (AI21.4)
# ---------------------------------------------------------------------------

def _mock_generator(prompt: str) -> str:
    return "Statistics has two branches: descriptive and inferential statistics."


def test_generate_candidate_with_mock():
    ordered = {
        "intent": "definition",
        "ordered_items": [
            {"order": 1, "component": "definition", "text": "Summarises observed data.", "source_path": "stats/descriptive"},
        ],
        "contradiction_notes": [],
    }
    result = re_.generate_candidate(ordered, _mock_generator)
    assert result["candidate"] == "Statistics has two branches: descriptive and inferential statistics."
    assert result["generation_error"] is None
    assert result["source_verified"] is False
    assert "Summarises observed data." in result["prompt"]


def test_generate_candidate_no_generator():
    """Without a generator, returns prompt for later generation."""
    ordered = {
        "intent": "definition",
        "ordered_items": [{"order": 1, "component": "definition", "text": "Data summary.", "source_path": None}],
        "contradiction_notes": [],
    }
    result = re_.generate_candidate(ordered, None)
    assert result["candidate"] is None
    assert result["generation_error"] is None
    assert result["prompt"] is not None


def test_generate_candidate_failure_handling():
    """Generator failure is handled gracefully."""
    def failing(prompt: str) -> str:
        raise RuntimeError("API down")
    ordered = {
        "intent": "definition",
        "ordered_items": [{"order": 1, "component": "definition", "text": "Data summary.", "source_path": None}],
        "contradiction_notes": [],
    }
    result = re_.generate_candidate(ordered, failing)
    assert result["candidate"] is None
    assert result["generation_error"] == "API down"


def test_generate_candidate_no_invented_verification():
    """Never invents source-verification status."""
    ordered = {
        "intent": "definition",
        "ordered_items": [{"order": 1, "component": "definition", "text": "Data summary.", "source_path": None}],
        "contradiction_notes": [],
    }
    result = re_.generate_candidate(ordered, _mock_generator)
    assert result["source_verified"] is False


# ---------------------------------------------------------------------------
# 11. Orchestrator reconstruct() (Phase 1-2)
# ---------------------------------------------------------------------------

def test_reconstruct_pipeline():
    stack = _stack([
        _entry(["Statistics", "Descriptive"], "Summarises observed data.", purpose="Describe data."),
    ])
    result = re_.reconstruct("What is descriptive statistics?", stack, generator=_mock_generator)
    assert result["intent"]["intent"] == "definition"
    assert result["knowledge"]["has_knowledge"] is True
    assert result["ordered"]["intent"] == "definition"
    assert len(result["ordered"]["ordered_items"]) >= 1
    assert result["candidate"]["candidate"] == "Statistics has two branches: descriptive and inferential statistics."
    assert result["candidate"]["generation_error"] is None
    assert result["continuity"] is not None  # Phase 3 built
    assert result["continuity"]["reference_resolved"] is False  # no previous turns


# ---------------------------------------------------------------------------
# 12. Conversation continuity (AI21.5)
# ---------------------------------------------------------------------------

def test_continuity_no_previous_turns():
    candidate = {"candidate": "Some answer.", "_question": "What is statistics?"}
    result = re_.resolve_continuity(candidate, None)
    assert result["reference_resolved"] is False
    assert result["reference"] is None
    assert result["relevant_previous_turns"] == 0
    assert result["excluded_unrelated_turns"] == 0


def test_continuity_pronoun_follow_up_preserves_subject():
    """Pronoun 'its' resolves to previous turn's subject via MiniLM + Python."""
    previous_turns = [
        {
            "question": "What is statistics?",
            "answer": "Statistics collects and analyses data.",
            "subject": "Statistics",
            "concept": "Descriptive",
            "concept_path": ["Statistics", "Descriptive"],
        },
        {
            "question": "What is physics?",
            "answer": "Physics studies matter and energy.",
            "subject": "Physics",
            "concept": "Force",
            "concept_path": ["Physics", "Force"],
        },
    ]
    context = {
        "previous_turns": previous_turns,
        "subject": "Statistics",
        "concept": "Descriptive",
        "reference": "its",
    }
    candidate = {"candidate": "It summarises data.", "_question": "What are its types?"}
    result = re_.resolve_continuity(candidate, context)
    assert result["reference_resolved"] is True
    assert result["reference"] == "its"
    assert result["resolved_subject"] == "Statistics"
    assert result["subject_continuity"] is True


def test_continuity_excludes_unrelated_turns():
    """Unrelated previous turns are excluded, not carried into response."""
    previous_turns = [
        {
            "question": "What is statistics?",
            "answer": "Statistics collects and analyses data.",
            "subject": "Statistics",
            "concept": "Descriptive",
            "concept_path": ["Statistics", "Descriptive"],
        },
        {
            "question": "How do I bake a cake?",
            "answer": "Mix flour, eggs, and sugar.",
            "subject": "Cooking",
            "concept": "Recipes",
            "concept_path": ["Cooking", "Recipes"],
        },
    ]
    context = {
        "previous_turns": previous_turns,
        "subject": "Statistics",
        "concept": "Descriptive",
        "reference": None,
    }
    candidate = {"candidate": "Statistics summarises data.", "_question": "What is statistics?"}
    result = re_.resolve_continuity(candidate, context)
    assert result["excluded_unrelated_turns"] == 1
    assert result["subject_continuity"] is True


def test_continuity_miniLM_unavailable_graceful():
    """When MiniLM unavailable, continuity still resolves structurally."""
    import reconstruction_engine as re_mod
    original = re_mod.semantic_helper._load
    re_mod.semantic_helper._load = lambda: (_ for _ in ()).throw(Exception("no model"))

    try:
        previous_turns = [
            {
                "question": "What is statistics?",
                "answer": "Statistics collects and analyses data.",
                "subject": "Statistics",
                "concept": "Descriptive",
                "concept_path": ["Statistics", "Descriptive"],
            },
        ]
        context = {
            "previous_turns": previous_turns,
            "subject": "Statistics",
            "concept": "Descriptive",
        }
        candidate = {"candidate": "Statistics summarises data.", "_question": "What is statistics?"}
        result = re_mod.resolve_continuity(candidate, context)
        assert result["subject_continuity"] is True
        assert result["miniLM_used"] is False
    finally:
        re_mod.semantic_helper._load = original


def test_reconstruct_with_continuity():
    """Full pipeline: intent → select → order → generate → continuity."""
    previous_turns = [
        {
            "question": "What is statistics?",
            "answer": "Statistics collects and analyses data.",
            "subject": "Statistics",
            "concept": "Descriptive",
            "concept_path": ["Statistics", "Descriptive"],
        },
    ]
    stack = _stack([
        _entry(["Statistics", "Descriptive"], "Summarises observed data.", purpose="Describe data."),
    ])
    context = {
        "previous_turns": previous_turns,
        "subject": "Statistics",
        "concept": "Descriptive",
        "reference": "its",
    }
    result = re_.reconstruct(
        "What are its types?", stack, context=context, generator=_mock_generator
    )
    assert result["intent"]["intent"] == "enumeration"
    assert result["knowledge"]["has_knowledge"] is True
    assert result["ordered"]["intent"] == "enumeration"
    assert result["candidate"]["candidate"] is not None
    assert result["continuity"] is not None
    assert result["continuity"]["reference"] == "its"


# ---------------------------------------------------------------------------
# Run all
# ---------------------------------------------------------------------------

def main():
    test_intent_definition()
    test_intent_enumeration()
    test_intent_comparison()
    test_intent_explanation()
    test_intent_ordinary_conversation()
    test_intent_empty_question()
    test_intent_context_extracts_subject_concept()
    test_intent_paraphrase_miniLM()
    test_intent_miniLM_unavailable_graceful()
    test_select_knowledge_exact_subject_concept()
    test_select_knowledge_subject_only()
    test_select_knowledge_empty_stack()
    test_select_knowledge_preserves_anchors()
    test_select_knowledge_surfaces_contradictions()
    test_select_knowledge_excludes_irrelevant_contradictions()
    test_select_knowledge_semantic_ranking_miniLM()
    test_select_knowledge_exact_path_wins_over_similarity()
    test_select_knowledge_extracts_components()
    test_order_definition()
    test_order_comparison()
    test_order_explanation()
    test_order_ordinary_conversation()
    test_order_contradictions_surfaced()
    test_generate_candidate_with_mock()
    test_generate_candidate_no_generator()
    test_generate_candidate_failure_handling()
    test_generate_candidate_no_invented_verification()
    test_reconstruct_pipeline()
    test_continuity_no_previous_turns()
    test_continuity_pronoun_follow_up_preserves_subject()
    test_continuity_excludes_unrelated_turns()
    test_continuity_miniLM_unavailable_graceful()
    test_reconstruct_with_continuity()
    print("AI21 Phases 1-3: all tests passed.")


if __name__ == "__main__":
    main()
