# ==============================================================================
# File: slide.py
# Description: The rearrangement itself. Four copies of one right triangle sit
#   in a square of side a + b. Arranged one way they leave two squares of sides
#   a and b. Three of them slide, none of them turns, and they leave one square
#   of side c. Coordinates run right and down, as they do on a screen, because
#   the repository card is drawn from these same numbers.
# Usage: from src.picture.slide import TRIANGLES, start, finish, check
# Tech Stack: Python 3.10+, standard library only
# ==============================================================================

from __future__ import annotations

from fractions import Fraction

from .turns import add, area2


def start(a, b) -> dict[str, list]:
    """The arrangement that leaves the squares on a and on b."""
    s = a + b
    return {
        "top right": [(a, 0), (s, 0), (s, a)],
        "centre": [(a, 0), (a, a), (s, a)],
        "left": [(a, a), (0, a), (0, s)],
        "lower": [(a, a), (a, s), (0, s)],
    }


def slides(a, b) -> dict[str, tuple]:
    """How far each triangle moves. The first one stays where it is."""
    return {
        "top right": (0, 0),
        "centre": (-a, b),
        "left": (0, -a),
        "lower": (b, 0),
    }


def finish(a, b) -> dict[str, list]:
    move = slides(a, b)
    return {k: [add(p, move[k]) for p in tri]
            for k, tri in start(a, b).items()}


def squares(a, b) -> dict[str, list]:
    """The three squares the argument is about."""
    s = a + b
    return {
        "a": [(0, 0), (a, 0), (a, a), (0, a)],
        "b": [(a, a), (s, a), (s, s), (a, s)],
        "c": [(a, 0), (s, a), (b, s), (0, b)],
    }


TRIANGLES = tuple(start(Fraction(2), Fraction(3)))


def overlap(p: list, q: list) -> bool:
    """Whether two convex polygons share any interior, decided exactly by
    looking for an edge of one that separates it from the other."""
    for poly, other in ((p, q), (q, p)):
        for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
            nx, ny = y1 - y0, x0 - x1
            mine = [nx * x + ny * y for x, y in poly]
            theirs = [nx * x + ny * y for x, y in other]
            if max(mine) <= min(theirs) or max(theirs) <= min(mine):
                return False
    return True


def fills(pieces: list, side) -> bool:
    """Whether the pieces tile the square of the given side exactly."""
    for piece in pieces:
        if any(not (0 <= x <= side and 0 <= y <= side) for x, y in piece):
            return False
    for i, p in enumerate(pieces):
        for q in pieces[i + 1:]:
            if overlap(p, q):
                return False
    return sum(abs(area2(p)) for p in pieces) == 2 * side * side


def check(a, b) -> None:
    """Both arrangements tile the same square with the same four triangles, so
    what each leaves uncovered has the same area."""
    a, b = Fraction(a), Fraction(b)
    sq = squares(a, b)
    if not fills(list(start(a, b).values()) + [sq["a"], sq["b"]], a + b):
        raise AssertionError("the first arrangement does not fill the square")
    if not fills(list(finish(a, b).values()) + [sq["c"]], a + b):
        raise AssertionError("the second arrangement does not fill the square")
