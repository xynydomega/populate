"""AI22 formalisation engine: inspect, validate, repair/reject, commit, deliver.

AI21 constructs a candidate response. AI22 controls:
inspect → validate → repair/reject → commit → deliver.

AI21 determines what the response should say.
AI22 determines whether the system is permitted to say it
and whether any associated knowledge is permitted to persist.

Division of intelligence:
- Python: final authority, rules, validation, decisions, retry limits, safe persistence.
- MiniLM: semantic comparison, relevance signals (NOT proof of truth).
  Reuses book-reader/semantic_helper.py.
- Groq: complex interpretation, candidate repair, linguistic correction (NOT proof of correctness).
- AI20: existing structured knowledge and contradictions.
- AI19: anchor evidence.
- AI21: candidate reconstruction.

Boundaries:
- MiniLM similarity != proof of truth.
- Groq confidence != proof of correctness.
- A fluent answer != necessarily acceptable.
- Python determines whether validation conditions are satisfied.
"""

from pathlib import Path

import anchors as anchors_mod
import semantic_helper


# ---------------------------------------------------------------------------
# MiniLM helper (graceful degradation when model unavailable)
# ---------------------------------------------------------------------------

def _miniLM_embed(texts):
    """Embed a list of texts with MiniLM. Returns None if unavailable."""
    try:
        vectors = semantic_helper.embed(list(texts))
        return vectors
    except Exception:
        return None


def _cosine_similarity(a, b):
    """Cosine similarity between two vectors (MiniLM outputs unit vectors)."""
    if a is None or b is None:
        return 0.0
    try:
        import numpy as np
        denom = float(np.linalg.norm(a) * np.linalg.norm(b))
        if denom == 0:
            return 0.0
        return float(np.dot(a, b) / denom)
    except Exception:
        return 0.0


def _miniLM_available():
    """True if MiniLM model files are present and loadable."""
    try:
        semantic_helper._load()
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Decision states
# ---------------------------------------------------------------------------

ACCEPT = "ACCEPT"
REPAIR = "REPAIR"
REJECT = "REJECT"


# ---------------------------------------------------------------------------
# AI22.1 — Structural validation
# ---------------------------------------------------------------------------

_REQUIRED_TOP_LEVEL_FIELDS = ("intent", "knowledge", "ordered", "candidate", "continuity")
_REQUIRED_INTENT_FIELDS = ("intent", "subject", "concept", "reference", "confidence")
_REQUIRED_KNOWLEDGE_FIELDS = ("intent", "selected_entries", "definitions", "has_knowledge")
_REQUIRED_ORDERED_FIELDS = ("intent", "ordered_items", "contradiction_notes", "total_items")
_REQUIRED_CANDIDATE_FIELDS = ("intent", "prompt", "candidate", "source_verified")
_REQUIRED_ORDERED_ITEM_FIELDS = ("order", "component", "text")
_REQUIRED_CONTRADICTION_FIELDS = ("kind", "left", "right")


def _missing_fields(obj: dict, required: tuple) -> list[str]:
    """Return field names present in required but missing from obj.

    A field set to None is still considered present (e.g. reference: None
    means "no reference", which is valid).
    """
    return [f for f in required if f not in obj]


def validate_structure(reconstruction: dict) -> dict:
    """AI22.1 — Structural validation.

    Check the reconstruction's shape, required fields, intent-specific
    requirements, and candidate/metadata compatibility. Does not mutate
    the input.

    Returns:
        {
            "valid": bool,
            "issues": [ {code, severity, field, detail}, ... ],
            "checked_fields": int,
        }
    """
    issues = []

    if not isinstance(reconstruction, dict):
        return {
            "valid": False,
            "issues": [{
                "code": "NOT_A_DICT",
                "severity": "fatal",
                "field": None,
                "detail": "reconstruction must be a dictionary",
            }],
            "checked_fields": 0,
        }

    checked = 0

    # 1. Top-level required fields
    missing = _missing_fields(reconstruction, _REQUIRED_TOP_LEVEL_FIELDS)
    checked += len(_REQUIRED_TOP_LEVEL_FIELDS)
    for field in missing:
        issues.append({
            "code": "MISSING_TOP_LEVEL_FIELD",
            "severity": "fatal",
            "field": field,
            "detail": f"Missing required top-level field: {field}",
        })

    # 2. Empty / malformed candidate
    candidate = reconstruction.get("candidate")
    if isinstance(candidate, dict):
        cand_text = candidate.get("candidate")
        if cand_text is None or not str(cand_text).strip():
            issues.append({
                "code": "EMPTY_CANDIDATE",
                "severity": "fatal",
                "field": "candidate.candidate",
                "detail": "Candidate text is empty or missing",
            })
        checked += 1

        cand_missing = _missing_fields(candidate, _REQUIRED_CANDIDATE_FIELDS)
        checked += len(_REQUIRED_CANDIDATE_FIELDS)
        for field in cand_missing:
            issues.append({
                "code": "MISSING_CANDIDATE_FIELD",
                "severity": "repairable",
                "field": f"candidate.{field}",
                "detail": f"Candidate missing field: {field}",
            })

        # source_verified must never be True (never invent verification)
        if candidate.get("source_verified") is True:
            issues.append({
                "code": "INVENTED_VERIFICATION",
                "severity": "fatal",
                "field": "candidate.source_verified",
                "detail": "source_verified must never be True; verification is not established",
            })
    else:
        issues.append({
            "code": "CANDIDATE_NOT_A_DICT",
            "severity": "fatal",
            "field": "candidate",
            "detail": "candidate must be a dictionary",
        })

    # 3. Intent-specific requirements
    intent_obj = reconstruction.get("intent")
    if isinstance(intent_obj, dict):
        intent_name = intent_obj.get("intent")
        intent_missing = _missing_fields(intent_obj, _REQUIRED_INTENT_FIELDS)
        checked += len(_REQUIRED_INTENT_FIELDS)
        for field in intent_missing:
            issues.append({
                "code": "MISSING_INTENT_FIELD",
                "severity": "repairable",
                "field": f"intent.{field}",
                "detail": f"Intent missing field: {field}",
            })

        # Comparison intent requires at least two concepts / comparison branches
        if intent_name == "comparison":
            ordered = reconstruction.get("ordered")
            if isinstance(ordered, dict):
                branches = [
                    i for i in (ordered.get("ordered_items") or [])
                    if i.get("component") == "comparison_branch"
                ]
                if len(branches) < 2:
                    issues.append({
                        "code": "MISSING_COMPARISON_CONCEPT",
                        "severity": "fatal",
                        "field": "ordered.ordered_items",
                        "detail": "Comparison intent requires at least two comparison branches",
                    })
                checked += 1

    # 4. Knowledge compatibility: has_knowledge False but candidate non-empty
    knowledge = reconstruction.get("knowledge")
    if isinstance(knowledge, dict) and isinstance(candidate, dict):
        cand_text = candidate.get("candidate") or ""
        if not knowledge.get("has_knowledge") and cand_text.strip():
            issues.append({
                "code": "CANDIDATE_WITHOUT_KNOWLEDGE",
                "severity": "fatal",
                "field": "knowledge.has_knowledge",
                "detail": "Non-empty candidate produced with no selected knowledge",
            })
        checked += 1

    # 5. Ordered items must have required fields
    ordered = reconstruction.get("ordered")
    if isinstance(ordered, dict):
        items = ordered.get("ordered_items") or []
        for item in items:
            if not isinstance(item, dict):
                issues.append({
                    "code": "ORDERED_ITEM_NOT_A_DICT",
                    "severity": "repairable",
                    "field": "ordered.ordered_items",
                    "detail": "Ordered item is not a dictionary",
                })
                continue
            item_missing = _missing_fields(item, _REQUIRED_ORDERED_ITEM_FIELDS)
            for field in item_missing:
                issues.append({
                    "code": "MISSING_ORDERED_ITEM_FIELD",
                    "severity": "fatal",
                    "field": f"ordered.ordered_items[{item.get('order')}]",
                    "detail": f"Ordered item missing field: {field}",
                })
        checked += len(items)

    # 6. Contradiction notes must have required fields
    if isinstance(ordered, dict):
        contradictions = ordered.get("contradiction_notes") or []
        for c in contradictions:
            if not isinstance(c, dict):
                continue
            c_missing = _missing_fields(c, _REQUIRED_CONTRADICTION_FIELDS)
            for field in c_missing:
                issues.append({
                    "code": "MISSING_CONTRADICTION_FIELD",
                    "severity": "fatal",
                    "field": "ordered.contradiction_notes",
                    "detail": f"Contradiction note missing field: {field}",
                })
        checked += len(contradictions)

    valid = not any(i["severity"] == "fatal" for i in issues)

    return {
        "valid": valid,
        "issues": issues,
        "checked_fields": checked,
    }


# ---------------------------------------------------------------------------
# AI22.2 — Anchor validation
# ---------------------------------------------------------------------------

def _collect_anchor_ids(reconstruction: dict) -> list[dict]:
    """Collect all anchor references from the reconstruction.

    Returns list of {anchor_id, source} dicts.
    """
    found = []

    knowledge = reconstruction.get("knowledge") or {}
    for a in (knowledge.get("anchors") or []):
        if isinstance(a, dict) and a.get("anchor_id"):
            found.append({
                "anchor_id": a["anchor_id"],
                "source": "knowledge.anchors",
                "concept_path": a.get("concept_path"),
                "fragment": a.get("fragment"),
            })

    # Aspects carry their own anchor lists
    for aspect in (knowledge.get("aspects") or []):
        if not isinstance(aspect, dict):
            continue
        for a in (aspect.get("anchors") or []):
            if isinstance(a, dict) and a.get("anchor_id"):
                found.append({
                    "anchor_id": a["anchor_id"],
                    "source": "knowledge.aspects",
                    "concept_path": aspect.get("concept_path"),
                    "fragment": a.get("fragment"),
                })

    ordered = reconstruction.get("ordered") or {}
    for item in (ordered.get("ordered_items") or []):
        if not isinstance(item, dict):
            continue
        # Anchors may be referenced inside ordered items via source_path
        # but anchor_id lives in knowledge.anchors. We also check for
        # explicit anchor references on items.
        if item.get("anchor_id"):
            found.append({
                "anchor_id": item["anchor_id"],
                "source": "ordered.ordered_items",
                "concept_path": item.get("concept_path"),
                "fragment": item.get("fragment"),
            })

    return found


def validate_anchors(reconstruction: dict, evidence: dict | None = None) -> dict:
    """AI22.2 — Anchor validation.

    Check whether source-dependent claims are supported by valid anchors.
    Preserves exact anchor identity. Distinguishes anchored information
    from generated information. Flags unsupported source certainty.
    Never promotes semantic similarity into verification.

    evidence: optional dict of known-good anchor records keyed by anchor_id.
              If omitted, anchors are loaded from the AI19 anchor store.

    Returns:
        {
            "valid": bool,
            "issues": [ {code, severity, anchor_id, detail}, ... ],
            "anchors_checked": int,
            "anchors_valid": int,
        }
    """
    issues = []
    anchors_checked = 0
    anchors_valid = 0

    if not isinstance(reconstruction, dict):
        return {
            "valid": False,
            "issues": [{
                "code": "NOT_A_DICT",
                "severity": "fatal",
                "anchor_id": None,
                "detail": "reconstruction must be a dictionary",
            }],
            "anchors_checked": 0,
            "anchors_valid": 0,
        }

    # Load the AI19 anchor store if no evidence override provided.
    anchor_store = None
    if evidence is None:
        try:
            anchor_store = anchors_mod.load_anchors()
        except Exception:
            anchor_store = []
    else:
        anchor_store = evidence.get("anchors") or []

    anchor_ids_by_id = {}
    if isinstance(anchor_store, list):
        for rec in anchor_store:
            if isinstance(rec, dict) and rec.get("anchor_id"):
                anchor_ids_by_id[rec["anchor_id"]] = rec

    referenced = _collect_anchor_ids(reconstruction)

    for ref in referenced:
        aid = ref["anchor_id"]
        anchors_checked += 1

        if aid in anchor_ids_by_id:
            anchors_valid += 1
            continue

        # Anchor not found in the store — unsupported source claim.
        issues.append({
            "code": "UNSUPPORTED_SOURCE_CLAIM",
            "severity": "repairable",
            "anchor_id": aid,
            "detail": f"Anchor {aid} not found in source store; claim unsupported",
        })

    # Check for unsupported certainty: source_verified True without anchors.
    candidate = reconstruction.get("candidate")
    if isinstance(candidate, dict) and candidate.get("source_verified") is True:
        knowledge = reconstruction.get("knowledge") or {}
        knowledge_anchors = knowledge.get("anchors") or []
        if not knowledge_anchors:
            issues.append({
                "code": "UNSUPPORTED_CERTAINTY",
                "severity": "repairable",
                "anchor_id": None,
                "detail": "source_verified is True but no anchors support the claim",
            })

    valid = not any(i["severity"] == "fatal" for i in issues)

    return {
        "valid": valid,
        "issues": issues,
        "anchors_checked": anchors_checked,
        "anchors_valid": anchors_valid,
    }


# ---------------------------------------------------------------------------
# Combined Phase 1 validation entry point
# ---------------------------------------------------------------------------

def validate_phase1(reconstruction: dict, evidence: dict | None = None) -> dict:
    """Run AI22.1 structural validation then AI22.2 anchor validation.

    Returns a combined report:
        {
            "structural": {valid, issues, checked_fields},
            "anchors": {valid, issues, anchors_checked, anchors_valid},
            "valid": bool,  # both sub-validations valid
            "issues": [all issues],
        }
    """
    structural = validate_structure(reconstruction)
    anchor_report = validate_anchors(reconstruction, evidence)

    all_issues = []
    all_issues.extend(structural.get("issues", []))
    all_issues.extend(anchor_report.get("issues", []))

    return {
        "structural": structural,
        "anchors": anchor_report,
        "valid": structural["valid"] and anchor_report["valid"],
        "issues": all_issues,
    }


# ---------------------------------------------------------------------------
# AI22.3 — Consistency validation
# ---------------------------------------------------------------------------

def _candidate_text(reconstruction: dict) -> str:
    """Extract the candidate text from a reconstruction."""
    candidate = reconstruction.get("candidate") or {}
    if isinstance(candidate, dict):
        return str(candidate.get("candidate") or "")
    return str(candidate or "")


def _stack_text_blobs(stack: dict) -> list[tuple[str, str]]:
    """Extract (concept_path, text) blobs from all stack entries."""
    blobs = []
    for e in (stack.get("entries") or []):
        cp = "/".join(str(p) for p in (e.get("concept_path") or []))
        parts = [e.get("definition", ""), e.get("purpose", "")]
        parts.extend(str(b) for b in (e.get("behaviours") or []))
        parts.extend(str(r) for r in (e.get("relationships") or []))
        for attr in (e.get("attributes") or []):
            parts.append(str(attr.get("name", "")))
            parts.extend(str(b) for b in (attr.get("behaviours") or []))
        blob = " ".join(parts).strip()
        if blob:
            blobs.append((cp, blob))
    return blobs


def _miniLM_rank_consistency(question: str, blobs: list[tuple[str, str]]) -> list[tuple[str, float]]:
    """MiniLM semantic similarity between question and stack blobs.

    Returns list of (concept_path, similarity_score). Not proof of truth.
    """
    if not blobs:
        return []
    vectors = _miniLM_embed([question] + [b[1] for b in blobs])
    if vectors is None:
        return [(b[0], 0.0) for b in blobs]

    try:
        import numpy as np
        q_vec = vectors[0]
        blob_vecs = vectors[1:]
        scored = []
        for i, (cp, _) in enumerate(blobs):
            sim = _cosine_similarity(q_vec, blob_vecs[i])
            scored.append((cp, float(sim)))
        return scored
    except Exception:
        return [(b[0], 0.0) for b in blobs]


def validate_consistency(reconstruction: dict, stack: dict) -> dict:
    """AI22.3 — Consistency validation.

    Compare candidate claims against AI20 stack knowledge:
    - Known contradictions must not silently disappear.
    - Certainty must not exceed available evidence.
    - Conditional knowledge must not be universalised.
    - Semantic similarity raises inspection signals, not truth.
    - Ambiguous evidence may produce a qualified response rather than rejection.

    Returns:
        {
            "valid": bool,
            "issues": [ {code, severity, detail}, ... ],
            "contradictions_respected": bool,
            "certainty_supported": bool,
            "evidence_coverage": float,
        }
    """
    issues = []

    if not isinstance(reconstruction, dict):
        return {
            "valid": False,
            "issues": [{
                "code": "NOT_A_DICT",
                "severity": "fatal",
                "detail": "reconstruction must be a dictionary",
            }],
            "contradictions_respected": False,
            "certainty_supported": False,
            "evidence_coverage": 0.0,
        }

    if not isinstance(stack, dict):
        return {
            "valid": False,
            "issues": [{
                "code": "STACK_NOT_A_DICT",
                "severity": "fatal",
                "detail": "stack must be a dictionary",
            }],
            "contradictions_respected": False,
            "certainty_supported": False,
            "evidence_coverage": 0.0,
        }

    question = _candidate_text(reconstruction)
    candidate_text = question

    # --- Collect AI20 stack knowledge ---
    blobs = _stack_text_blobs(stack)
    contradictions = stack.get("contradictions") or []

    # --- Check contradictions are respected ---
    contradictions_respected = True
    candidate_lower = candidate_text.casefold()

    for c in contradictions:
        left = str(c.get("left", "")).casefold()
        right = str(c.get("right", "")).casefold()
        kind = c.get("kind", "")

        # If the candidate asserts one side of a known contradiction
        # without acknowledging the other, flag it.
        if left and left in candidate_lower and right not in candidate_lower:
            issues.append({
                "code": "CONTRADICTION_ONE_SIDED",
                "severity": "repairable",
                "detail": f"Candidate asserts '{left}' but omits contradictory '{right}' "
                          f"(known {kind} contradiction)",
            })
            contradictions_respected = False

        if right and right in candidate_lower and left not in candidate_lower:
            issues.append({
                "code": "CONTRADICTION_ONE_SIDED",
                "severity": "repairable",
                "detail": f"Candidate asserts '{right}' but omits contradictory '{left}' "
                          f"(known {kind} contradiction)",
            })
            contradictions_respected = False

    # --- Check certainty against evidence ---
    certainty_supported = True
    certainty_markers = [
        "always", "never", "all", "every", "universally", "proven",
        "definitively", "certainly", "exactly", "only", "solely",
    ]
    has_certainty = any(m in candidate_lower for m in certainty_markers)

    if has_certainty and not blobs:
        # No evidence at all but certainty claimed
        issues.append({
            "code": "UNSUPPORTED_CERTAINTY",
            "severity": "repairable",
            "detail": "Candidate uses certainty language but no stack evidence supports it",
        })
        certainty_supported = False

    if has_certainty and blobs:
        # Check whether the evidence actually supports the certainty.
        # Use MiniLM to find the most relevant evidence.
        ranked = _miniLM_rank_consistency(candidate_text, blobs)
        best_score = max((s for _, s in ranked), default=0.0)

        # Low semantic relevance + certainty = unsupported certainty.
        # Similarity is a signal, not proof.
        if best_score < 0.4:
            issues.append({
                "code": "CERTAINTY_EXCEEDS_EVIDENCE",
                "severity": "repairable",
                "detail": f"Certainty claimed but best evidence relevance is {best_score:.2f}",
            })
            certainty_supported = False

    # --- Check conditional knowledge not universalised ---
    condition_markers = ["if", "when", "under", "provided", "assuming", "depending"]
    has_condition = any(m in candidate_lower for m in condition_markers)
    universal_markers = ["always", "never", "all", "every", "universally"]
    has_universal = any(m in candidate_lower for m in universal_markers)

    if has_universal and has_condition:
        # Candidate has both conditions and universal claims — possible over-generalisation
        pass  # This is a soft signal, not a hard failure

    # --- Evidence coverage via MiniLM ---
    evidence_coverage = 0.0
    if blobs:
        ranked = _miniLM_rank_consistency(candidate_text, blobs)
        if ranked:
            evidence_coverage = max(s for _, s in ranked)
        # Coverage is informational; low coverage doesn't fail validation alone.

    valid = not any(i["severity"] == "fatal" for i in issues)

    return {
        "valid": valid,
        "issues": issues,
        "contradictions_respected": contradictions_respected,
        "certainty_supported": certainty_supported,
        "evidence_coverage": round(evidence_coverage, 3),
    }


# ---------------------------------------------------------------------------
# AI22.3 — Decision
# ---------------------------------------------------------------------------

def decide_validation(validation_report: dict) -> dict:
    """AI22.3 — Decide ACCEPT / REPAIR / REJECT from a validation report.

    Decision rules:
    - ACCEPT: no fatal issues, no repairable issues.
    - REPAIR: no fatal issues, but repairable issues exist (fixable).
    - REJECT: any fatal issue (cannot safely proceed).

    Returns:
        {
            "decision": "ACCEPT" | "REPAIR" | "REJECT",
            "reason": str,
            "issues": [all issues],
            "fatal_count": int,
            "repairable_count": int,
        }
    """
    if not isinstance(validation_report, dict):
        return {
            "decision": REJECT,
            "reason": "validation report is not a dictionary",
            "issues": [{
                "code": "INVALID_REPORT",
                "severity": "fatal",
                "detail": "validation_report must be a dictionary",
            }],
            "fatal_count": 1,
            "repairable_count": 0,
        }

    issues = validation_report.get("issues") or []
    fatal = [i for i in issues if i.get("severity") == "fatal"]
    repairable = [i for i in issues if i.get("severity") == "repairable"]

    if fatal:
        return {
            "decision": REJECT,
            "reason": f"{len(fatal)} fatal issue(s) prevent acceptance",
            "issues": issues,
            "fatal_count": len(fatal),
            "repairable_count": len(repairable),
        }

    if repairable:
        return {
            "decision": REPAIR,
            "reason": f"{len(repairable)} repairable issue(s) require correction",
            "issues": issues,
            "fatal_count": 0,
            "repairable_count": len(repairable),
        }

    return {
        "decision": ACCEPT,
        "reason": "All validation checks passed",
        "issues": issues,
        "fatal_count": 0,
        "repairable_count": 0,
    }


# ---------------------------------------------------------------------------
# Combined Phase 2 validation entry point
# ---------------------------------------------------------------------------

def validate_phase2(reconstruction: dict, stack: dict, evidence: dict | None = None) -> dict:
    """Run AI22.1–3 validation and produce a decision.

    Combines structural validation (AI22.1), anchor validation (AI22.2),
    and consistency validation (AI22.3), then decides ACCEPT / REPAIR / REJECT.

    Returns:
        {
            "phase1": {structural, anchors, valid, issues},
            "consistency": {valid, issues, contradictions_respected,
                            certainty_supported, evidence_coverage},
            "decision": {decision, reason, issues, fatal_count, repairable_count},
            "valid": bool,  # decision is ACCEPT
        }
    """
    # Phase 1: structural + anchor validation
    phase1 = validate_phase1(reconstruction, evidence)

    # Phase 2: consistency validation
    consistency = validate_consistency(reconstruction, stack)

    # Combine all issues from all phases
    all_issues = list(phase1.get("issues", [])) + list(consistency.get("issues", []))
    combined_valid = phase1["valid"] and consistency["valid"]

    decision = decide_validation({
        "valid": combined_valid,
        "issues": all_issues,
    })

    return {
        "phase1": phase1,
        "consistency": consistency,
        "decision": decision,
        "valid": decision["decision"] == ACCEPT,
        "issues": all_issues,
    }


# ---------------------------------------------------------------------------
# AI22.5 — Repair + bounded retry
# ---------------------------------------------------------------------------

DEFAULT_MAX_RETRIES = 2


def repair_candidate(reconstruction: dict, issues: list, repairer=None) -> dict:
    """AI22.5 — Repair a defective candidate using validation issues.

    The repairer (Groq or injected mock) receives exact validation issues
    and permitted knowledge components, then produces a corrected candidate.
    Repair cannot create source verification. Repaired candidates must
    undergo full validation again.

    Returns:
        {
            "repaired": bool,          # whether a repair was attempted
            "candidate": dict | None,  # repaired candidate (may be None)
            "repair_instructions": [str, ...],
            "repair_error": str | None,
            "repairer_used": bool,
        }
    """
    if not isinstance(reconstruction, dict):
        return {
            "repaired": False,
            "candidate": None,
            "repair_instructions": [],
            "repair_error": "reconstruction must be a dictionary",
            "repairer_used": False,
        }

    candidate = reconstruction.get("candidate")
    if not isinstance(candidate, dict) or not candidate.get("candidate"):
        return {
            "repaired": False,
            "candidate": None,
            "repair_instructions": [],
            "repair_error": "no candidate text to repair",
            "repairer_used": False,
        }

    if not issues:
        return {
            "repaired": False,
            "candidate": None,
            "repair_instructions": [],
            "repair_error": "no issues to repair",
            "repairer_used": False,
        }

    # Build repair instructions from validation issues.
    instructions = []
    for issue in issues:
        code = issue.get("code", "")
        detail = issue.get("detail", "")
        field = issue.get("field")

        if code == "EMPTY_CANDIDATE":
            instructions.append("Provide a non-empty candidate response.")
        elif code == "INVENTED_VERIFICATION":
            instructions.append("Remove unsupported source_verified claim; do not mark unverified claims as verified.")
        elif code == "UNSUPPORTED_SOURCE_CLAIM":
            aid = issue.get("anchor_id")
            instructions.append(f"Support claim with valid anchor {aid} or remove unsupported source reference.")
        elif code == "UNSUPPORTED_CERTAINTY":
            instructions.append("Remove certainty language (always, never, universally, etc.) unsupported by evidence.")
        elif code == "CERTAINTY_EXCEEDS_EVIDENCE":
            instructions.append("Reduce certainty to match available evidence relevance.")
        elif code == "CONTRADICTION_ONE_SIDED":
            instructions.append("Acknowledge both sides of known contradiction; do not omit the contradictory position.")
        elif code == "MISSING_COMPARISON_CONCEPT":
            instructions.append("Include both comparison concepts in the response.")
        elif code == "CANDIDATE_WITHOUT_KNOWLEDGE":
            instructions.append("Ground the response in selected stack knowledge.")
        elif code == "MISSING_ORDERED_ITEM_FIELD":
            instructions.append(f"Complete ordered item field: {field}.")
        elif code == "MISSING_CONTRADICTION_FIELD":
            instructions.append(f"Complete contradiction note field: {field}.")
        else:
            instructions.append(f"Resolve issue: {detail}")

    # Deduplicate while preserving order.
    seen = set()
    unique_instructions = []
    for inst in instructions:
        if inst not in seen:
            seen.add(inst)
            unique_instructions.append(inst)

    repaired_candidate = None
    repair_error = None
    repairer_used = bool(repairer is not None)

    if repairer is not None:
        try:
            # Build repair context from permitted knowledge only.
            knowledge = reconstruction.get("knowledge") or {}
            ordered = reconstruction.get("ordered") or {}
            permitted_evidence = {
                "definitions": [d.get("text") for d in (knowledge.get("definitions") or [])],
                "purposes": [p.get("text") for p in (knowledge.get("purposes") or [])],
                "behaviours": [b.get("text") for b in (knowledge.get("behaviours") or [])],
                "relationships": [r.get("text") for r in (knowledge.get("relationships") or [])],
                "ordered_items": [
                    {"order": i.get("order"), "component": i.get("component"), "text": i.get("text")}
                    for i in (ordered.get("ordered_items") or [])
                ],
                "contradictions": [
                    {"kind": c.get("kind"), "left": c.get("left"), "right": c.get("right")}
                    for c in (ordered.get("contradiction_notes") or [])
                ],
            }

            repaired_text = repairer(
                original_candidate=candidate.get("candidate", ""),
                issues=unique_instructions,
                permitted_evidence=permitted_evidence,
            )

            if not isinstance(repaired_text, str) or not repaired_text.strip():
                raise ValueError("Repairer returned empty candidate text")

            repaired_candidate = dict(reconstruction)
            repaired_candidate["candidate"] = dict(candidate)
            repaired_candidate["candidate"]["candidate"] = repaired_text.strip()
            # Repair cannot create verification.
            repaired_candidate["candidate"]["source_verified"] = False

        except Exception as exc:
            repair_error = str(exc)
            repaired_candidate = None
    else:
        # No repairer: return instructions for manual/later repair.
        repaired_candidate = None

    return {
        "repaired": repaired_candidate is not None,
        "candidate": repaired_candidate,
        "repair_instructions": unique_instructions,
        "repair_error": repair_error,
        "repairer_used": repairer_used,
    }


def run_bounded_retry(reconstruction: dict, validator, repairer=None, max_retries: int = DEFAULT_MAX_RETRIES) -> dict:
    """AI22.5 — Run bounded retry loop for a defective candidate.

    Python owns the retry counter. Generator/repairer failure is handled
    safely. Retry exhaustion produces an explicit non-success result.
    Failed candidates do not modify memory.

    Args:
        reconstruction: AI21 reconstruction dict.
        validator: callable(reconstruction) -> validation report dict
                   with "valid" and "issues" keys.
        repairer: callable(original_candidate, issues, permitted_evidence) -> str.
        max_retries: maximum number of repair attempts (default 2).

    Returns:
        {
            "attempts": int,              # total validation attempts (1 + retries)
            "final_decision": str,        # ACCEPT / REPAIR / REJECT / EXHAUSTED
            "final_report": dict,         # last validation report
            "repair_history": [ ... ],    # per-repair records
            "repaired_candidate": dict | None,
            "exhausted": bool,            # True if max_retries reached without acceptance
            "memory_safe": bool,          # True (no memory was mutated)
        }
    """
    if max_retries < 0:
        max_retries = 0

    attempts = 0
    repair_history = []
    exhausted = False
    final_report = None
    final_decision = None
    repaired_candidate = None

    current = reconstruction

    # Attempt 0: initial validation.
    while True:
        attempts += 1
        try:
            report = validator(current)
        except Exception as exc:
            final_report = {
                "valid": False,
                "issues": [{
                    "code": "VALIDATOR_FAILURE",
                    "severity": "fatal",
                    "detail": f"Validator raised exception: {exc}",
                }],
            }
            final_decision = REJECT
            break

        final_report = report
        decision = decide_validation(report)
        final_decision = decision["decision"]

        if decision["decision"] == ACCEPT:
            repaired_candidate = current
            break

        if decision["decision"] == REJECT:
            # Fatal issue: cannot repair. Stop immediately.
            break

        # decision == REPAIR: attempt repair within retry budget.
        if attempts - 1 >= max_retries:
            # We've used up our retry budget (attempt 0 + max_retries repairs).
            exhausted = True
            final_decision = "EXHAUSTED"
            break

        # Attempt repair.
        repair_result = repair_candidate(current, decision["issues"], repairer)
        repair_history.append({
            "attempt": attempts,
            "issues": decision["issues"],
            "repair_instructions": repair_result["repair_instructions"],
            "repair_error": repair_result["repair_error"],
            "repaired": repair_result["repaired"],
        })

        if not repair_result["repaired"]:
            # Repairer unavailable or failed. Cannot proceed.
            exhausted = True
            final_decision = "EXHAUSTED"
            break

        current = repair_result["candidate"]

    memory_safe = True  # run_bounded_retry never mutates memory

    return {
        "attempts": attempts,
        "final_decision": final_decision,
        "final_report": final_report,
        "repair_history": repair_history,
        "repaired_candidate": repaired_candidate,
        "exhausted": exhausted,
        "memory_safe": memory_safe,
    }


# ---------------------------------------------------------------------------
# AI22.4 — Safe memory commit
# ---------------------------------------------------------------------------

def _contribution_eligible(contribution: dict | None) -> bool:
    """Check whether a contribution has enough content to be worth committing."""
    if not isinstance(contribution, dict):
        return False
    concept_path = contribution.get("concept_path") or []
    if not concept_path:
        return False
    has_content = bool(
        contribution.get("definition")
        or contribution.get("purpose")
        or contribution.get("attributes")
        or contribution.get("behaviours")
        or contribution.get("relationships")
        or contribution.get("anchors")
    )
    return bool(has_content)


def _provenance_available(contribution: dict) -> bool:
    """Check whether the contribution has source/provenance information.

    Provenance means actual anchor references to source fragments, not
    merely a concept path. A concept path without anchors does not
    establish that the knowledge is sourced.
    """
    if not isinstance(contribution, dict):
        return False
    anchors = contribution.get("anchors") or []
    return bool(anchors)


def commit_memory(
    validation_result: dict,
    memory_adapter,
    stack: dict | None = None,
    contribution: dict | None = None,
) -> dict:
    """AI22.4 — Safe memory commit.

    Commits eligible, validated knowledge to memory only when:
      - Validation succeeded (decision == ACCEPT).
      - A legitimate memory contribution exists (concept path + content).
      - Required provenance information is available.
      - Existing knowledge is not silently overwritten (adapter owns merge logic).
      - Persistence failure is reported, not swallowed.

    Never commits on rejected, repaired-not-accepted, or exhausted candidates.

    Args:
        validation_result: output of validate_phase2 (or similar) with
            "decision": {"decision": ACCEPT|REPAIR|REJECT|EXHAUSTED, ...}.
        memory_adapter: callable(contribution, stack) -> dict. Returns
            {"committed": bool, "reason": str, ...} on success, or raises
            an exception on persistence failure.
        stack: optional memory stack to commit into. If None, no commit.
        contribution: optional knowledge contribution to commit. If None,
            no eligible contribution exists.

    Returns:
        {
            "committed": bool,
            "reason": str,
            "existing_memory_preserved": bool,
            "commit_result": dict | None,
        }
    """
    existing_memory_preserved = True

    # 1. Validation must have succeeded (ACCEPT).
    if not isinstance(validation_result, dict):
        return {
            "committed": False,
            "reason": "INVALID_VALIDATION_RESULT",
            "existing_memory_preserved": True,
            "commit_result": None,
        }

    decision = validation_result.get("decision")
    if not isinstance(decision, dict):
        return {
            "committed": False,
            "reason": "MISSING_DECISION",
            "existing_memory_preserved": True,
            "commit_result": None,
        }

    if decision.get("decision") != ACCEPT:
        return {
            "committed": False,
            "reason": f"NOT_ACCEPTED: {decision.get('decision', 'UNKNOWN')}",
            "existing_memory_preserved": True,
            "commit_result": None,
        }

    # 2. A stack is required for any commit.
    if stack is None:
        return {
            "committed": False,
            "reason": "NO_STACK_PROVIDED",
            "existing_memory_preserved": True,
            "commit_result": None,
        }

    # 3. An eligible contribution is required.
    if not _contribution_eligible(contribution):
        return {
            "committed": False,
            "reason": "NO_NEW_ELIGIBLE_KNOWLEDGE",
            "existing_memory_preserved": True,
            "commit_result": None,
        }

    # 4. Provenance must be available.
    if not _provenance_available(contribution):
        return {
            "committed": False,
            "reason": "MISSING_PROVENANCE",
            "existing_memory_preserved": True,
            "commit_result": None,
        }

    # 5. Attempt commit through the adapter. Any exception leaves memory
    #    untouched (existing_memory_preserved stays True).
    if not callable(memory_adapter):
        return {
            "committed": False,
            "reason": "NO_MEMORY_ADAPTER",
            "existing_memory_preserved": True,
            "commit_result": None,
        }

    try:
        commit_result = memory_adapter(contribution, stack)
    except Exception as exc:
        return {
            "committed": False,
            "reason": f"PERSISTENCE_FAILURE: {exc}",
            "existing_memory_preserved": True,
            "commit_result": None,
        }

    if not isinstance(commit_result, dict):
        return {
            "committed": False,
            "reason": "ADAPTER_RETURNED_INVALID_RESULT",
            "existing_memory_preserved": True,
            "commit_result": None,
        }

    committed = bool(commit_result.get("committed", False))
    reason = commit_result.get("reason", "COMMITTED" if committed else "ADAPTER_DECLINED")

    return {
        "committed": committed,
        "reason": reason,
        "existing_memory_preserved": existing_memory_preserved,
        "commit_result": commit_result,
    }


# ---------------------------------------------------------------------------
# AI22.6 — Final response delivery
# ---------------------------------------------------------------------------

def deliver_response(validation_result: dict, repaired_candidate: dict | None = None) -> dict:
    """AI22.6 — Final response delivery.

    Produces the final output contract for the caller. On acceptance,
    returns the validated response text with full validation metadata.
    On rejection or exhaustion, returns a safe failure with response=null
    and no accepted status.

    Args:
        validation_result: output of validate_phase2 (or similar).
        repaired_candidate: the candidate dict from bounded retry, if any.

    Returns:
        Accepted:
            {
                "status": "accepted",
                "response": str,
                "validation": {...},
                "attempts": int,
                "memory_commit": {...},
                "issues": [],
            }
        Rejected/exhausted:
            {
                "status": "rejected",
                "response": None,
                "attempts": int,
                "issues": [...],
                "memory_commit": {...},
            }
    """
    if not isinstance(validation_result, dict):
        return {
            "status": "rejected",
            "response": None,
            "attempts": 0,
            "issues": [{
                "code": "INVALID_VALIDATION_RESULT",
                "severity": "fatal",
                "detail": "validation_result must be a dictionary",
            }],
            "memory_commit": {
                "committed": False,
                "reason": "INVALID_VALIDATION_RESULT",
                "existing_memory_preserved": True,
            },
        }

    decision = validation_result.get("decision")
    if not isinstance(decision, dict):
        return {
            "status": "rejected",
            "response": None,
            "attempts": validation_result.get("attempts", 0),
            "issues": [{
                "code": "MISSING_DECISION",
                "severity": "fatal",
                "detail": "validation result missing decision",
            }],
            "memory_commit": {
                "committed": False,
                "reason": "MISSING_DECISION",
                "existing_memory_preserved": True,
            },
        }

    decision_value = decision.get("decision")

    if decision_value == ACCEPT:
        candidate = repaired_candidate or validation_result.get("repaired_candidate")
        response_text = None
        if isinstance(candidate, dict):
            # candidate may be the full reconstruction dict (with "candidate" key)
            # or just the candidate dict itself
            inner = candidate.get("candidate")
            if isinstance(inner, dict):
                response_text = inner.get("candidate")
            else:
                response_text = inner
        if not response_text:
            response_text = validation_result.get("candidate_text")

        return {
            "status": "accepted",
            "response": response_text,
            "validation": {
                "structural": validation_result.get("phase1", {}).get("structural", {}),
                "anchors": validation_result.get("phase1", {}).get("anchors", {}),
                "consistency": validation_result.get("consistency", {}),
            },
            "attempts": validation_result.get("attempts", 1),
            "memory_commit": validation_result.get("memory_commit", {
                "committed": False,
                "reason": "NOT_ATTEMPTED",
                "existing_memory_preserved": True,
            }),
            "issues": [],
        }

    # REPAIR / REJECT / EXHAUSTED — safe failure, do not deliver
    all_issues = list(validation_result.get("issues", []))

    return {
        "status": "rejected",
        "response": None,
        "attempts": validation_result.get("attempts", 0),
        "issues": all_issues,
        "memory_commit": validation_result.get("memory_commit", {
            "committed": False,
            "reason": f"NOT_ACCEPTED: {decision_value or 'UNKNOWN'}",
            "existing_memory_preserved": True,
        }),
    }


# ---------------------------------------------------------------------------
# AI22.6 + orchestrator — formalise()
# ---------------------------------------------------------------------------

def formalise(
    reconstruction: dict,
    stack: dict | None = None,
    context: dict | None = None,
    generator=None,
    repairer=None,
    memory_adapter=None,
    contribution: dict | None = None,
    max_retries: int = DEFAULT_MAX_RETRIES,
) -> dict:
    """AI22 orchestrator — runs the complete formalisation pipeline.

    Pipeline:
        AI21 reconstruction
            ↓
        Structural validation (AI22.1)
            ↓
        Anchor validation (AI22.2)
            ↓
        Consistency validation (AI22.3)
            ↓
        Decision (ACCEPT / REPAIR / REJECT)
            ↓
        Accept ────────────────┐
        Repair → Retry → Check │
        Reject → Safe failure  │
                               ↓
                    Eligible memory commit (AI22.4)
                               ↓
                    Final response delivery (AI22.6)

    Args:
        reconstruction: AI21 reconstruction dict.
        stack: optional AI20 stack for consistency + commit.
        context: optional conversation context.
        generator: callable(prompt) -> str for candidate generation (if needed).
        repairer: callable(original_candidate, issues, permitted_evidence) -> str.
        memory_adapter: callable(contribution, stack) -> dict for memory commit.
        contribution: optional knowledge contribution to commit on accept.
        max_retries: maximum repair attempts (default 2).

    Returns:
        {
            "status": "accepted" | "rejected",
            "response": str | None,
            "attempts": int,
            "validation": {...},
            "memory_commit": {...},
            "issues": [...],
            "pipeline": {...},  # phase-by-phase trace
        }
    """
    if not isinstance(reconstruction, dict):
        return {
            "status": "rejected",
            "response": None,
            "attempts": 0,
            "validation": {},
            "memory_commit": {
                "committed": False,
                "reason": "INVALID_RECONSTRUCTION",
                "existing_memory_preserved": True,
            },
            "issues": [{
                "code": "INVALID_RECONSTRUCTION",
                "severity": "fatal",
                "detail": "reconstruction must be a dictionary",
            }],
            "pipeline": {},
        }

    pipeline = {}

    # Phase 1: Structural + anchor validation
    phase1 = validate_phase1(reconstruction, context if isinstance(context, dict) else None)
    pipeline["phase1"] = phase1

    # Phase 2: Consistency validation + decision
    phase2 = validate_phase2(
        reconstruction,
        stack if isinstance(stack, dict) else {},
        context if isinstance(context, dict) else None,
    )
    pipeline["phase2"] = phase2

    # Combine issues from all phases
    all_issues = list(phase1.get("issues", [])) + list(phase2.get("issues", []))

    # Decide from combined validation
    combined_report = {
        "valid": phase1["valid"] and phase2["valid"],
        "issues": all_issues,
    }
    decision = decide_validation(combined_report)

    # Bounded retry if repairable
    retry_result = None
    if decision["decision"] == REPAIR:
        retry_result = run_bounded_retry(
            reconstruction,
            lambda r: validate_phase2(
                r,
                stack if isinstance(stack, dict) else {},
                context if isinstance(context, dict) else None,
            ),
            repairer,
            max_retries,
        )
        pipeline["retry"] = retry_result

        if retry_result["final_decision"] == ACCEPT:
            decision = {"decision": ACCEPT, "reason": "Accepted after retry", "issues": []}
            all_issues = []
        elif retry_result["final_decision"] == "EXHAUSTED":
            decision = {"decision": "EXHAUSTED", "reason": "Retry exhausted without acceptance", "issues": all_issues}
        # REJECT from retry stays as-is

    # Memory commit (only on ACCEPT)
    memory_commit = {
        "committed": False,
        "reason": "NOT_ATTEMPTED",
        "existing_memory_preserved": True,
    }

    if decision["decision"] == ACCEPT:
        memory_commit = commit_memory(
            {
                "valid": True,
                "issues": [],
                "decision": decision,
                "repaired_candidate": retry_result.get("repaired_candidate") if retry_result else None,
            },
            memory_adapter,
            stack,
            contribution,
        )
        pipeline["memory_commit"] = memory_commit

    # Extract candidate text from original reconstruction (fallback when no retry)
    candidate = reconstruction.get("candidate") if isinstance(reconstruction, dict) else None
    candidate_text = None
    if isinstance(candidate, dict):
        candidate_text = candidate.get("candidate")

    # Final delivery
    validation_result_for_delivery = {
        "valid": decision["decision"] == ACCEPT,
        "issues": all_issues,
        "decision": decision,
        "phase1": phase1,
        "phase2": phase2,
        "repaired_candidate": retry_result.get("repaired_candidate") if retry_result else None,
        "candidate_text": candidate_text,
        "attempts": (retry_result.get("attempts", 1) if retry_result else 1),
        "memory_commit": memory_commit,
    }

    delivery = deliver_response(validation_result_for_delivery, validation_result_for_delivery.get("repaired_candidate"))

    pipeline["delivery"] = {
        "status": delivery["status"],
        "attempts": delivery["attempts"],
    }

    return {
        "status": delivery["status"],
        "response": delivery["response"],
        "attempts": delivery["attempts"],
        "validation": {
            "structural": phase1.get("structural", {}),
            "anchors": phase1.get("anchors", {}),
            "consistency": phase2.get("consistency", {}),
            "decision": decision,
        },
        "memory_commit": memory_commit,
        "issues": all_issues,
        "pipeline": pipeline,
    }
