"""AI17 phase 4a: check Groq components against their sources.

Code checks that the source exists, not that the meaning is right: every cited
sentence id must exist, numbers/units in a component must appear in its cited
sources, and negation must match. Failing components are reported, not saved.
"""

import re

_NUMBER = re.compile(r"\d+(?:\.\d+)?")
_NUM_UNIT = re.compile(r"(\d+(?:\.\d+)?)\s*([A-Za-z°]{1,8})\b")
_NEGATION = re.compile(r"\b(?:not|never|cannot|no)\b|\w+n['\u2019]t\b", re.I)


def _numbers(text: str) -> set:
    return set(_NUMBER.findall(text))


def _check(comp: dict, by_id: dict) -> list[str]:
    errors = []
    ids = comp.get("sentence_ids") or []
    if not ids:
        errors.append("no sentence_ids")
    for sid in ids:
        if sid not in by_id:
            errors.append(f"unknown sentence id {sid}")
    joined = " ".join(by_id[s]["text"] for s in ids if s in by_id)
    src_numbers = _numbers(joined)
    src_words = {w.casefold() for w in re.findall(r"[A-Za-z°]+", joined)}
    text = comp.get("text", "")
    for num, unit in _NUM_UNIT.findall(text):
        if num not in src_numbers:
            errors.append(f"number {num} not in sources")
        if unit.casefold() not in src_words:
            errors.append(f"unit {unit!r} not in sources")
    for num in _numbers(text):
        msg = f"number {num} not in sources"
        if num not in src_numbers and msg not in errors:
            errors.append(msg)
    if bool(_NEGATION.search(text)) != bool(_NEGATION.search(joined)):
        errors.append("negation mismatch with sources")
    return errors


def check_components(records, items):
    """Return (good_records, problems). good_records keep only passing components;
    problems lists each rejected component with its reasons."""
    by_id = {i["id"]: i for i in items}
    good, problems = [], []
    for rec in records:
        kept = []
        for comp in rec.get("components", []):
            errors = _check(comp, by_id)
            if errors:
                problems.append({**comp, "problems": errors})
            else:
                kept.append(comp)
        if kept:
            good.append({"key": rec.get("key"), "components": kept})
    return good, problems
