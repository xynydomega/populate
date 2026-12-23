"""Split a chapter into listening parts of at most MAX_WORDS, at sentence ends."""

MAX_WORDS = 1500


def split_parts(sentences: list[str], max_words: int = MAX_WORDS) -> list[dict]:
    """Return [{"start", "end", "words"}], with sentences[start:end] in each part.

    Sentences are never cut: one longer than max_words gets a part to itself.
    """
    parts: list[dict] = []
    start = words = 0
    for i, sentence in enumerate(sentences):
        n = len(sentence.split())
        if i > start and words + n > max_words:
            parts.append({"start": start, "end": i, "words": words})
            start, words = i, 0
        words += n
    if sentences:
        parts.append({"start": start, "end": len(sentences), "words": words})
    return parts
