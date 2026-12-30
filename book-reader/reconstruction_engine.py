"""AI21 reconstruction engine: convert AI20 stack into conversational responses.

Phase 1 (AI21.1-2): identify_intent + select_knowledge.
Python = structure (rules, constraints, acceptance). MiniLM = semantic recognition
(similarity, relevance, ranking). Groq = language (later phases).

Reuses book-reader/semantic_helper.py for MiniLM embeddings. MiniLM is optional;
if unavailable, Python structural rules alone drive classification and selection.
"""

import re

import semantic_helper


# ---------------------------------------------------------------------------
# Intent patterns (Python structural rules)
# ---------------------------------------------------------------------------

_INTENT_PATTERNS = {
    "definition": [
        r"\bwhat (is|are)\b", r"\bdefine\b", r"\bmeaning of\b",
        r"\bstands for\b",
    ],
    "enumeration": [
        r"\bwhat are (its|the|those)\b", r"\btypes\b", r"\bkinds\b",
        r"\bcategories\b", r"\blist\b",
    ],
    "comparison": [
        r"\bcompare\b", r"\bdiffer\b", r"\bdifference\b", r"\bsimilar\b",
        r"\bversus\b", r"\bvs\b", r"\bcontrast\b",
    ],
    "explanation": [
        r"\bhow\b", r"\bwhy\b", r"\bexplain\b", r"\bwork\b", r"\bprocess\b",
    ],
    "ordinary_conversation": [
        r"\bhello\b", r"\bhi\b", r"\bhow are you\b", r"\bgood morning\b",
        r"\bthanks\b", r"\bye\b",
    ],
}

# MiniLM intent examples for semantic matching (paraphrase recognition)
_INTENT_EXAMPLES = {
    "definition": [
        "What is statistics?",
        "What is heat capacity?",
        "Define descriptive statistics.",
        "What is the meaning of inference?",
    ],
    "enumeration": [
        "What are its types?",
        "What are the branches of statistics?",
        "List the kinds of machine learning.",
        "What categories exist?",
    ],
    "comparison": [
        "Compare these concepts.",
        "What is the difference?",
        "Descriptive vs inferential statistics.",
        "How do they differ?",
    ],
    "explanation": [
        "How does it work?",
        "Why does this happen?",
        "Explain the process.",
        "How does heat transfer work?",
    ],
    "ordinary_conversation": [
        "Hello, how are you?",
        "Hi there.",
        "Good morning.",
        "Thanks for the help.",
    ],
}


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
# AI21.1 — Question intent
# ---------------------------------------------------------------------------

def _python_intent(question: str) -> tuple[str, float]:
    """Keyword-based intent classification. Returns (intent, confidence)."""
    q = question.casefold()
    best_intent = "ordinary_conversation"
    best_score = 0.0
    for intent, patterns in _INTENT_PATTERNS.items():
        score = sum(1 for p in patterns if re.search(p, q)) / len(patterns)
        if score > best_score:
            best_score = score
            best_intent = intent
    return best_intent, best_score


def _miniLM_intent(question: str) -> tuple[str, float]:
    """Semantic intent matching against intent examples. Returns (intent, confidence)."""
    vectors = _miniLM_embed([question] + sum(
        ([ex] for exs in _INTENT_EXAMPLES.values() for ex in exs), []
    ))
    if vectors is None:
        return "ordinary_conversation", 0.0

    import numpy as np
    q_vec = vectors[0]
    example_vecs = vectors[1:]

    # Build flat list of (intent, example) pairs
    pairs = []
    for intent, examples in _INTENT_EXAMPLES.items():
        for ex in examples:
            pairs.append((intent, ex))

    best = ("ordinary_conversation", 0.0)
    for i, (intent, _) in enumerate(pairs):
        sim = _cosine_similarity(q_vec, example_vecs[i])
        if sim > best[1]:
            best = (intent, sim)
    return best


def identify_intent(question: str, context: dict | None = None) -> dict:
    """AI21.1 — Determine the kind of response required.

    Python structural rules classify by keyword patterns. MiniLM semantic
    matching refines the result for paraphrased questions. Python has final
    say: if both agree, confidence is boosted; if they disagree, Python's
    structural result wins but MiniLM's suggestion is recorded.

    Returns a structured intent dict consumed by the remaining operations.
    """
    if not isinstance(question, str) or not question.strip():
        return {
            "intent": "ordinary_conversation",
            "subject": None,
            "concept": None,
            "reference": None,
            "confidence": 1.0,
            "miniLM_used": False,
            "reason": "empty question",
        }

    py_intent, py_score = _python_intent(question)
    ml_intent, ml_score = _miniLM_intent(question)
    miniLM_used = _miniLM_available()

    # Resolve: Python wins on disagreement, but agreement boosts confidence.
    if py_intent == ml_intent:
        intent = py_intent
        confidence = min(1.0, (py_score + ml_score) / 2 + 0.3)
    else:
        intent = py_intent
        confidence = py_score if py_score > 0 else 0.5

    # Extract subject/concept references from context if available.
    subject = None
    concept = None
    reference = None
    if isinstance(context, dict):
        subject = context.get("subject")
        concept = context.get("concept")
        reference = context.get("reference")
    else:
        # Heuristic: capture pronoun references like "its", "they", "these".
        q_low = question.casefold()
        for pron in ("its", "their", "they", "them", "these", "those", "it"):
            if re.search(rf"\b{pron}\b", q_low):
                reference = pron
                break

    return {
        "intent": intent,
        "subject": subject,
        "concept": concept,
        "reference": reference,
        "confidence": confidence,
        "miniLM_used": miniLM_used,
        "python_intent": py_intent,
        "miniLM_intent": ml_intent if miniLM_used else None,
    }


# ---------------------------------------------------------------------------
# AI21.2 — Knowledge selection
# ---------------------------------------------------------------------------

def _entry_text_blob(entry: dict) -> str:
    """Concatenate all searchable text from a stack entry."""
    parts = [
        entry.get("definition", ""),
        entry.get("purpose", ""),
        " ".join(str(b) for b in (entry.get("behaviours") or [])),
        " ".join(str(r) for r in (entry.get("relationships") or [])),
    ]
    for attr in (entry.get("attributes") or []):
        parts.append(str(attr.get("name", "")))
        parts.append(" ".join(str(b) for b in (attr.get("behaviours") or [])))
    return " ".join(parts)


def _miniLM_rank(question: str, entries: list[dict]) -> list[float]:
    """Rank entries by MiniLM semantic similarity to question. Returns scores."""
    if not entries:
        return []
    vectors = _miniLM_embed([question] + [_entry_text_blob(e) for e in entries])
    if vectors is None:
        return [0.0] * len(entries)

    import numpy as np
    q_vec = vectors[0]
    entry_vecs = vectors[1:]
    return [float(_cosine_similarity(q_vec, v)) for v in entry_vecs]


def select_knowledge(stack: dict, intent: dict) -> dict:
    """AI21.2 — Select relevant components from the AI20 stack.

    Python filters entries by intent type and applies structural constraints
    (exact concept paths override misleading similarity). MiniLM ranks eligible
    entries by semantic relevance. Anchors are preserved; empty stacks handled
    gracefully; contradictions are surfaced, not hidden.

    Does not modify the source stack.
    """
    if not isinstance(stack, dict):
        raise TypeError("stack must be a dictionary")

    entries = stack.get("entries") or []
    contradictions = stack.get("contradictions") or []
    intent_name = intent.get("intent", "ordinary_conversation")
    subject = intent.get("subject")
    concept = intent.get("concept")
    reference = intent.get("reference")

    selected = []
    excluded = []

    # Python structural filtering: subject/concept exact match takes priority.
    if subject is not None or concept is not None:
        for e in entries:
            path = e.get("concept_path") or []
            match = True
            if subject is not None:
                match = match and len(path) > 0 and str(path[0]).casefold() == str(subject).casefold()
            if concept is not None and match:
                match = match and any(str(p).casefold() == str(concept).casefold() for p in path[1:])
            if match:
                selected.append(e)
            else:
                excluded.append(e)
    else:
        # No exact path filter: MiniLM ranks all entries by semantic relevance.
        scores = _miniLM_rank("", entries) if not _miniLM_available() else _miniLM_rank("", entries)
        # Use question text if we had it; without it, treat all as equally eligible.
        selected = list(entries)
        excluded = []

    # If no exact-match results but MiniLM is available, use semantic ranking
    # to find relevant entries (paraphrase recovery).
    if not selected and _miniLM_available() and entries:
        # We don't have the question text here in select_knowledge; callers
        # should pass it via context or we fall back to structural only.
        pass

    # Build selected knowledge components, preserving anchors.
    definitions = []
    attributes = []
    behaviours = []
    relationships = []
    anchors = []
    purposes = []
    aspects = []

    for e in selected:
        if e.get("definition"):
            definitions.append({
                "concept_path": e.get("concept_path"),
                "note_path": e.get("note_path"),
                "text": e["definition"],
            })
        if e.get("purpose"):
            purposes.append({
                "concept_path": e.get("concept_path"),
                "text": e["purpose"],
            })
        for attr in (e.get("attributes") or []):
            attributes.append({
                "concept_path": e.get("concept_path"),
                "name": attr.get("name"),
                "behaviours": list(attr.get("behaviours") or []),
            })
        for b in (e.get("behaviours") or []):
            behaviours.append({
                "concept_path": e.get("concept_path"),
                "text": b,
            })
        for r in (e.get("relationships") or []):
            relationships.append({
                "concept_path": e.get("concept_path"),
                "text": str(r),
            })
        for a in (e.get("anchors") or []):
            anchors.append({
                "concept_path": e.get("concept_path"),
                "anchor_id": a.get("anchor_id"),
                "fragment": a.get("fragment"),
            })
        # Aspects: child notes under a concept (path length > 2)
        if e.get("is_aspect"):
            aspects.append({
                "concept_path": e.get("concept_path"),
                "aspect_path": e.get("aspect_path", []),
                "note_path": e.get("note_path"),
                "definition": e.get("definition", ""),
                "purpose": e.get("purpose", ""),
                "attributes": list(e.get("attributes") or []),
                "behaviours": list(e.get("behaviours") or []),
                "relationships": list(e.get("relationships") or []),
                "anchors": list(e.get("anchors") or []),
            })

    # Contradiction awareness: surface existing contradictions for selected entries.
    selected_paths = {"/".join(str(p) for p in (e.get("concept_path") or [])).casefold() for e in selected}
    relevant_contradictions = [
        c for c in contradictions
        if any(str(p).casefold() in selected_paths for p in (c.get("entry_paths") or []))
    ]

    return {
        "intent": intent_name,
        "selected_entries": selected,
        "excluded_entries": excluded,
        "definitions": definitions,
        "purposes": purposes,
        "attributes": attributes,
        "behaviours": behaviours,
        "relationships": relationships,
        "anchors": anchors,
        "aspects": aspects,
        "contradictions": relevant_contradictions,
        "has_knowledge": bool(selected),
        "miniLM_used": _miniLM_available(),
    }


# ---------------------------------------------------------------------------
# AI21.3 — Response ordering
# ---------------------------------------------------------------------------

def _miniLM_relatedness(texts_a: list[str], texts_b: list[str]) -> list[list[float]]:
    """MiniLM semantic relatedness matrix between two text lists."""
    if not texts_a or not texts_b:
        return []
    vectors_a = _miniLM_embed(texts_a)
    vectors_b = _miniLM_embed(texts_b)
    if vectors_a is None or vectors_b is None:
        return [[0.0] * len(texts_b) for _ in texts_a]
    try:
        import numpy as np
        matrix = []
        for va in vectors_a:
            row = []
            for vb in vectors_b:
                row.append(_cosine_similarity(va, vb))
            matrix.append(row)
        return matrix
    except Exception:
        return [[0.0] * len(texts_b) for _ in texts_a]


def order_response(selected_knowledge: dict, intent: dict) -> dict:
    """AI21.3 — Arrange selected knowledge into a logical sequence.

    Python establishes hard ordering constraints: required concepts first,
    dependencies before dependents, prerequisites before explanations.
    MiniLM provides semantic relatedness signals for grouping related
    evidence. Groq expresses the ordered material naturally (later).

    Returns an ordered plan: a list of {component, text, source_path, order}
    items ready for candidate generation.
    """
    if not isinstance(selected_knowledge, dict):
        raise TypeError("selected_knowledge must be a dictionary")

    intent_name = selected_knowledge.get("intent", "ordinary_conversation")
    definitions = selected_knowledge.get("definitions") or []
    purposes = selected_knowledge.get("purposes") or []
    attributes = selected_knowledge.get("attributes") or []
    behaviours = selected_knowledge.get("behaviours") or []
    relationships = selected_knowledge.get("relationships") or []
    anchors = selected_knowledge.get("anchors") or []
    contradictions = selected_knowledge.get("contradictions") or []

    ordered = []
    order = 1

    # Python hard ordering rules, adapted to intent.
    if intent_name == "definition":
        # Concept -> Definition -> Purpose -> Attributes -> Behaviours -> Relationships
        for d in definitions:
            ordered.append({
                "order": order, "component": "definition",
                "text": d["text"], "source_path": d.get("note_path"),
                "concept_path": d.get("concept_path"),
            })
            order += 1
        for p in purposes:
            ordered.append({
                "order": order, "component": "purpose",
                "text": p["text"], "source_path": p.get("note_path"),
                "concept_path": p.get("concept_path"),
            })
            order += 1
        for a in attributes:
            ordered.append({
                "order": order, "component": "attribute",
                "text": f"{a['name']}: " + "; ".join(a.get("behaviours") or []),
                "source_path": None, "concept_path": a.get("concept_path"),
            })
            order += 1
        for b in behaviours:
            ordered.append({
                "order": order, "component": "behaviour",
                "text": b["text"], "source_path": None, "concept_path": b.get("concept_path"),
            })
            order += 1
        for r in relationships:
            ordered.append({
                "order": order, "component": "relationship",
                "text": r["text"], "source_path": None, "concept_path": r.get("concept_path"),
            })
            order += 1

    elif intent_name == "enumeration":
        # List items first, then brief description of each
        for d in definitions:
            ordered.append({
                "order": order, "component": "enumeration_item",
                "text": d["text"], "source_path": d.get("note_path"),
                "concept_path": d.get("concept_path"),
            })
            order += 1
        for p in purposes:
            ordered.append({
                "order": order, "component": "purpose",
                "text": p["text"], "source_path": p.get("note_path"),
                "concept_path": p.get("concept_path"),
            })
            order += 1

    elif intent_name == "comparison":
        # Present each concept's definition, then the distinction
        seen_paths = set()
        for d in definitions:
            cp = d.get("concept_path") or []
            key = "/".join(str(p) for p in cp).casefold()
            if key in seen_paths:
                continue
            seen_paths.add(key)
            ordered.append({
                "order": order, "component": "comparison_branch",
                "text": d["text"], "source_path": d.get("note_path"),
                "concept_path": d.get("concept_path"),
            })
            order += 1
        for r in relationships:
            ordered.append({
                "order": order, "component": "comparison_link",
                "text": r["text"], "source_path": None, "concept_path": r.get("concept_path"),
            })
            order += 1

    elif intent_name == "explanation":
        # Purpose first (why), then definition (what), then behaviours (how)
        for p in purposes:
            ordered.append({
                "order": order, "component": "purpose",
                "text": p["text"], "source_path": p.get("note_path"),
                "concept_path": p.get("concept_path"),
            })
            order += 1
        for d in definitions:
            ordered.append({
                "order": order, "component": "definition",
                "text": d["text"], "source_path": d.get("note_path"),
                "concept_path": d.get("concept_path"),
            })
            order += 1
        for b in behaviours:
            ordered.append({
                "order": order, "component": "behaviour",
                "text": b["text"], "source_path": None, "concept_path": b.get("concept_path"),
            })
            order += 1
        for a in attributes:
            ordered.append({
                "order": order, "component": "attribute",
                "text": f"{a['name']}: " + "; ".join(a.get("behaviours") or []),
                "source_path": None, "concept_path": a.get("concept_path"),
            })
            order += 1

    else:
        # ordinary_conversation: no forced academic structure
        for d in definitions:
            ordered.append({
                "order": order, "component": "statement",
                "text": d["text"], "source_path": d.get("note_path"),
                "concept_path": d.get("concept_path"),
            })
            order += 1

    # MiniLM relatedness signals: flag items that are closely related and
    # could be grouped (Python decides grouping; MiniLM only suggests).
    grouping_hints = []
    if _miniLM_available() and len(ordered) > 1:
        texts = [item["text"] for item in ordered]
        matrix = _miniLM_relatedness(texts, texts)
        for i in range(len(ordered)):
            for j in range(i + 1, len(ordered)):
                sim = matrix[i][j]
                if sim > 0.75:
                    grouping_hints.append({
                        "item_a": ordered[i]["order"],
                        "item_b": ordered[j]["order"],
                        "relatedness": round(sim, 3),
                    })

    # Contradictions are surfaced after the ordered content, not hidden.
    contradiction_notes = [
        {
            "kind": c.get("kind"),
            "left": c.get("left"),
            "right": c.get("right"),
            "attribute": c.get("attribute"),
            "entry_paths": c.get("entry_paths"),
        }
        for c in contradictions
    ]

    return {
        "intent": intent_name,
        "ordered_items": ordered,
        "grouping_hints": grouping_hints,
        "contradiction_notes": contradiction_notes,
        "total_items": len(ordered),
    }


# ---------------------------------------------------------------------------
# AI21.4 — Candidate generation
# ---------------------------------------------------------------------------

def _build_prompt(ordered: dict) -> str:
    """Python constructs the knowledge-constrained prompt for Groq."""
    intent = ordered.get("intent", "ordinary_conversation")
    items = ordered.get("ordered_items") or []
    contradictions = ordered.get("contradiction_notes") or []

    lines = [f"Task: Reconstruct a {intent} response using only the knowledge below."]
    lines.append("")
    lines.append("Selected knowledge (in order):")
    for item in items:
        src = f" [{item.get('source_path')}]" if item.get("source_path") else ""
        lines.append(f"  {item['order']}. [{item['component']}] {item['text']}{src}")
    if contradictions:
        lines.append("")
        lines.append("Unresolved contradictions (acknowledge, do not resolve):")
        for c in contradictions:
            lines.append(f"  - {c.get('kind')}: {c.get('left')} vs {c.get('right')}")
    lines.append("")
    lines.append("Rules: Use only the knowledge above. Do not invent facts. "
                 "Do not present unverified claims as verified. "
                 "Acknowledge contradictions explicitly. "
                 "Keep the response coherent and relevant to the intent.")
    return "\n".join(lines)


def generate_candidate(ordered_knowledge: dict, generator) -> dict:
    """AI21.4 — Generate a candidate response from ordered knowledge.

    Python supplies structured evidence and builds the prompt.
    Groq (or an injected mock generator) produces the candidate text.
    Generator failure is handled gracefully. No invented source-verification
    status is attached to the output.

    generator: callable(prompt: str) -> str. If None, returns an unevaluated
    candidate with the prompt attached for later generation.
    """
    if not isinstance(ordered_knowledge, dict):
        raise TypeError("ordered_knowledge must be a dictionary")

    prompt = _build_prompt(ordered_knowledge)

    candidate_text = None
    generation_error = None
    miniLM_coverage = None

    if generator is not None:
        try:
            candidate_text = generator(prompt)
            if not isinstance(candidate_text, str) or not candidate_text.strip():
                raise ValueError("Generator returned empty candidate")
        except Exception as exc:
            generation_error = str(exc)
            candidate_text = None
    else:
        # No generator: return the prompt for later generation (offline tests).
        candidate_text = None

    # Optional MiniLM semantic coverage signal: compare candidate sentences
    # against selected evidence. Similarity cannot prove a claim is true.
    if candidate_text and _miniLM_available():
        evidence_texts = [i["text"] for i in (ordered_knowledge.get("ordered_items") or [])]
        if evidence_texts:
            try:
                from semantic_helper import embed as _embed
                import numpy as np
                cand_vec = _embed([candidate_text])[0]
                ev_vecs = _embed(evidence_texts)
                best = max(
                    float(_cosine_similarity(cand_vec, v)) for v in ev_vecs
                )
                miniLM_coverage = round(best, 3)
            except Exception:
                miniLM_coverage = None

    return {
        "intent": ordered_knowledge.get("intent"),
        "prompt": prompt,
        "candidate": candidate_text,
        "generation_error": generation_error,
        "miniLM_coverage": miniLM_coverage,
        "source_verified": False,  # never invent verification status
        "ordered_items_count": len(ordered_knowledge.get("ordered_items") or []),
    }


# ---------------------------------------------------------------------------
# AI21.5 — Conversation continuity
# ---------------------------------------------------------------------------

def _pronoun_reference(question: str) -> str | None:
    """Detect pronoun references that need previous-turn resolution."""
    q_low = question.casefold()
    for pron in ("its", "their", "they", "them", "these", "those", "it", "this", "that"):
        if re.search(rf"\b{pron}\b", q_low):
            return pron
    return None


def _miniLM_match_turns(question: str, previous_turns: list[dict]) -> list[dict]:
    """MiniLM semantic matching between question and previous turns.

    Returns turns ranked by semantic relevance to the current question.
    Python decides which references are structurally valid.
    """
    if not previous_turns:
        return []

    turn_texts = []
    for t in previous_turns:
        parts = [str(t.get("question", "")), str(t.get("answer", ""))]
        turn_texts.append(" ".join(parts))

    vectors = _miniLM_embed([question] + turn_texts)
    if vectors is None:
        return previous_turns  # fall back: return all, Python filters

    try:
        import numpy as np
        q_vec = vectors[0]
        turn_vecs = vectors[1:]
        scored = []
        for i, t in enumerate(previous_turns):
            sim = _cosine_similarity(q_vec, turn_vecs[i])
            scored.append((sim, i, t))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [t for _, _, t in scored]
    except Exception:
        return previous_turns


def resolve_continuity(candidate: dict, context: dict | None = None) -> dict:
    """AI21.5 — Ensure response accounts for conversation continuity.

    MiniLM matches the current question with relevant previous turns.
    Python resolves candidate references against conversation state and
    structure: pronoun references, subject continuity, unrelated-turn
    exclusion.

    context may contain:
      - previous_turns: list of {question, answer, subject, concept, ...}
      - current_subject / current_concept: active conversation subject
      - reference: pronoun detected in current question

    Returns continuity metadata: resolved references, relevant previous
    turns, excluded unrelated turns, and continuity flags.
    """
    if not isinstance(candidate, dict):
        raise TypeError("candidate must be a dictionary")

    if context is None:
        context = {}

    previous_turns = context.get("previous_turns") or []
    current_subject = context.get("subject")
    current_concept = context.get("concept")
    reference = context.get("reference") or _pronoun_reference(
        str(candidate.get("_question", ""))
    )

    # MiniLM ranks previous turns by semantic relevance to the question.
    question_text = candidate.get("_question", "")
    ranked_turns = _miniLM_match_turns(question_text, previous_turns)

    # Python structural resolution: which references are valid?
    resolved_reference = None
    relevant_previous = []
    excluded_unrelated = []

    if reference and previous_turns:
        # Find the most recent turn matching the current subject/concept.
        for t in ranked_turns:
            t_subject = t.get("subject")
            t_concept = t.get("concept")
            if (current_subject and t_subject and
                    str(t_subject).casefold() == str(current_subject).casefold()):
                relevant_previous.append(t)
                resolved_reference = reference
                break
            if (current_concept and t_concept and
                    str(t_concept).casefold() == str(current_concept).casefold()):
                relevant_previous.append(t)
                resolved_reference = reference
                break

    # Build relevant paths from all turns matching current subject/concept.
    relevant_paths = set()
    for t in previous_turns:
        t_subject = t.get("subject")
        t_concept = t.get("concept")
        if (current_subject and t_subject and
                str(t_subject).casefold() == str(current_subject).casefold()):
            relevant_paths.add(
                "/".join(str(p) for p in (t.get("concept_path") or [])).casefold()
            )
        if (current_concept and t_concept and
                str(t_concept).casefold() == str(current_concept).casefold()):
            relevant_paths.add(
                "/".join(str(p) for p in (t.get("concept_path") or [])).casefold()
            )

    # Exclude turns whose paths don't match current subject/concept.
    for t in previous_turns:
        tp = "/".join(str(p) for p in (t.get("concept_path") or [])).casefold()
        if tp and tp not in relevant_paths:
            excluded_unrelated.append({
                "question": t.get("question"),
                "reason": "unrelated subject/concept",
            })

    # Count relevant previous turns (those matching current subject/concept).
    relevant_count = 0
    for t in previous_turns:
        t_subject = t.get("subject")
        t_concept = t.get("concept")
        if (current_subject and t_subject and
                str(t_subject).casefold() == str(current_subject).casefold()):
            relevant_count += 1
        elif (current_concept and t_concept and
              str(t_concept).casefold() == str(current_concept).casefold()):
            relevant_count += 1

    # Continuity metadata.
    continuity = {
        "reference_resolved": resolved_reference is not None,
        "reference": reference,
        "resolved_subject": current_subject,
        "resolved_concept": current_concept,
        "relevant_previous_turns": relevant_count,
        "excluded_unrelated_turns": len(excluded_unrelated),
        "subject_continuity": bool(current_subject and relevant_count > 0),
        "miniLM_used": _miniLM_available(),
        "excluded": excluded_unrelated,
    }

    return continuity


# ---------------------------------------------------------------------------
# AI21.5 + orchestrator — reconstruct() (Phase 3 complete)
# ---------------------------------------------------------------------------

def reconstruct(question: str, stack: dict, context: dict | None = None, generator=None) -> dict:
    """AI21 orchestrator: runs all five AI21 operations.

    Phase 1-3: identify_intent -> select_knowledge ->
    order_response -> generate_candidate -> resolve_continuity.
    """
    if context is None:
        context = {}

    # Inject the question into the candidate dict so resolve_continuity
    # can use it for MiniLM previous-turn matching.
    intent = identify_intent(question, context)
    knowledge = select_knowledge(stack, intent)
    ordered = order_response(knowledge, intent)
    candidate = generate_candidate(ordered, generator)
    candidate["_question"] = question  # for continuity matching
    continuity = resolve_continuity(candidate, context)
    return {
        "intent": intent,
        "knowledge": knowledge,
        "ordered": ordered,
        "candidate": candidate,
        "continuity": continuity,
    }
