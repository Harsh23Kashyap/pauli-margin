"""Literal products from Equation 2 and the older f-word cited in the paper."""

from functools import lru_cache
from itertools import permutations
from intervals import step, conjugate, multiply

AXES = "XYZ"


@lru_cache(None)
def paper_word(n, p):
    if n == 1:
        return "U"
    previous = (
        {"X": "Z", "Y": "X", "Z": "Y"}[p]
        if (n - 1) % 2
        else {"X": "Y", "Y": "Z", "Z": "X"}[p]
    )
    w = paper_word(n - 1, previous)
    return p + w + p + w


@lru_cache(None)
def old_word(k, order):
    if k == 0:
        return "U"
    w = old_word(k - 1, order)
    return "".join(p + w + p for p in order) + w


def paper_values(q):
    out = {(1, p): q for p in AXES}
    for n in range(1, 9):
        for p in AXES:
            previous = (
                {"X": "Z", "Y": "X", "Z": "Y"}[p]
                if n % 2
                else {"X": "Y", "Y": "Z", "Z": "X"}[p]
            )
            out[n + 1, p] = step(out[n, previous], AXES.index(p))
    return out


def old_values(q, order):
    out = {0: q}
    for k in range(1, 5):
        old = out[k - 1]
        v = [conjugate(old, AXES.index(p)) for p in order] + [old]
        new = v[0]
        for value in v[1:]:
            new = multiply(new, value)
        out[k] = new
    return out


def candidates(q):
    from intervals import distance

    out = []
    paper = paper_values(q)
    for n in [1, 3, 5, 7, 9]:
        for p in AXES:
            word = paper_word(n, p)
            out.append(
                {
                    "id": f"paper-n{n}-{p}",
                    "family": "paper",
                    "depth": n,
                    "axis": p,
                    "word": word,
                    "ideal_q": paper[n, p],
                    "ideal": distance(paper[n, p]),
                }
            )
    for order in permutations(AXES):
        order = "".join(order)
        values = old_values(q, order)
        for k in range(5):
            word = old_word(k, order)
            out.append(
                {
                    "id": f"older-k{k}-{order}",
                    "family": "older",
                    "depth": k,
                    "axis": order,
                    "word": word,
                    "ideal_q": values[k],
                    "ideal": distance(values[k]),
                }
            )
    for row in out:
        row["length"] = len(row["word"])
        row["paulis"] = len(row["word"]) - row["word"].count("U")
        assert row["length"] == (
            3 * 2 ** (row["depth"] - 1) - 2
            if row["family"] == "paper"
            else 3 * 4 ** row["depth"] - 2
        )
    return out
