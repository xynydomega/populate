"""P1 tests: chapter parts."""

from parts import split_parts


def check(sentences, limit):
    parts = split_parts(sentences, limit)
    rebuilt = [s for p in parts for s in sentences[p["start"]:p["end"]]]
    assert rebuilt == sentences, "text lost or repeated"
    for p in parts:
        assert p["words"] <= limit or p["end"] - p["start"] == 1, p
    return parts


def main():
    assert split_parts([]) == []
    assert len(check(["one two three."] * 10, 1500)) == 1
    assert [p["words"] for p in check(["one two three."] * 10, 9)] == [9, 9, 9, 3]
    assert len(check(["a b.", "c d e f g h.", "i."], 4)) == 3
    assert len(check(["w " * 700] * 5, 1500)) == 3
    print("ALL P1 PARTS TESTS PASSED")


if __name__ == "__main__":
    main()
