# ==============================================================================
# File: test_picture.py
# Description: The rehearsal, checked. The three lattice figures are compared
#   exactly. The other polygons are compared in floating point, and a separate
#   test confirms that the two ways of computing c squared really are two ways
#   and not one written twice.
# Usage: python -m pytest tests -q
# Tech Stack: Python 3.10+, pytest
# ==============================================================================

import math
from dataclasses import replace
from fractions import Fraction as F

import pytest

from src.picture import slide, turns

PAIRS = [(F(1), F(1)), (F(2), F(3)), (F(3), F(4)), (F(7, 5), F(11, 3)),
         (F(1, 9), F(100))]


@pytest.mark.parametrize("n", [3, 4, 6])
@pytest.mark.parametrize("a,b", PAIRS)
def test_the_identity_holds_exactly(n, a, b):
    assert turns.check(n, a, b) == a * a + b * b + turns.CROSS[n] * a * b


def test_the_known_triple():
    assert turns.check(4, 3, 4) == 25


def test_a_sixth_of_a_turn_taken_six_times_is_no_turn():
    v = w = (F(2), F(5))
    for _ in range(6):
        w = turns.TURN[6](w)
    assert w == v
    assert turns.norm(turns.TURN[6](v), 6) == turns.norm(v, 6)


@pytest.mark.parametrize("n", [5, 7, 8])
def test_a_polygon_no_lattice_holds_is_refused(n):
    with pytest.raises(ValueError):
        turns.figure(n, 1, 2)


@pytest.mark.parametrize("a,b", [(0, 1), (1, 0), (-1, 2)])
def test_a_mark_off_the_side_is_refused(a, b):
    with pytest.raises(ValueError):
        turns.figure(4, a, b)


def test_a_turn_that_skips_a_side_is_not_enough():
    """The counterexample in the rehearsal. With marks at 2 and 1 in turn, a
    third of a turn still carries the hexagon onto itself, and the middle
    figure is not regular."""
    outer, turn = turns.figure(6, 2, 3).outer, turns.TURN[6]
    along, marks = (F(1), F(0)), []
    for i, corner in enumerate(outer):
        marks.append(turns.add(corner, turns.scale(F(2 - i % 2), along)))
        along = turn(along)
    sides = [turns.sub(marks[(i + 1) % 6], marks[i]) for i in range(6)]
    assert all(turn(turn(sides[i])) == sides[(i + 2) % 6] for i in range(6))
    assert [turns.norm(s, 6) for s in sides] == [13, 28] * 3


def test_a_corner_of_the_right_area_and_the_wrong_shape_is_refused(monkeypatch):
    good = turns.figure(4, 2, 3)
    (p, q, r), rest = good.corners[0], good.corners[1:]
    slid = (q[0] + (r[0] - p[0]) / 2, q[1] + (r[1] - p[1]) / 2)
    assert turns.area2([p, slid, r]) == turns.area2([p, q, r])
    monkeypatch.setattr(turns, "figure", lambda *_: replace(
        good, corners=[[p, slid, r]] + rest))
    with pytest.raises(AssertionError, match="corner triangles differ"):
        turns.check(4, 2, 3)


@pytest.mark.parametrize("a,b", PAIRS)
def test_both_arrangements_fill_the_square(a, b):
    slide.check(a, b)


def test_the_triangles_slide_and_do_not_turn():
    before, after = slide.start(F(2), F(3)), slide.finish(F(2), F(3))
    for name in slide.TRIANGLES:
        shifts = {(q[0] - p[0], q[1] - p[1])
                  for p, q in zip(before[name], after[name])}
        assert len(shifts) == 1


def test_an_arrangement_with_an_overlap_is_refused():
    a, b = F(2), F(3)
    pieces = list(slide.start(a, b).values()) + [slide.squares(a, b)["c"]]
    assert not slide.fills(pieces, a + b)


def test_the_slid_square_is_the_figure_from_the_turns():
    """The two modules describe one picture, so they have to agree on it."""
    a, b = F(2), F(3)
    c = slide.squares(a, b)["c"]
    side = (c[1][0] - c[0][0]) ** 2 + (c[1][1] - c[0][1]) ** 2
    assert side == turns.check(4, a, b)


@pytest.mark.parametrize("n,k", [(n, k) for n in range(3, 16)
                                 for k in range(1, n) if 2 * k < n])
def test_every_polygon_gives_the_law_of_cosines(n, k):
    by_area, by_cosines = turns.float_identity(n, k, 1.3, 2.1)
    assert math.isclose(by_area, by_cosines, rel_tol=1e-9)


def test_the_two_sides_are_computed_differently(monkeypatch):
    """Damage the area and only the area may move, or the test above is
    comparing a formula with itself."""
    good = turns.float_identity(5, 1, 1.0, 2.0)
    real = turns.area2
    monkeypatch.setattr(
        turns, "area2",
        lambda pts: real(pts) * (1.01 if len(pts) == 3 else 1))
    bad = turns.float_identity(5, 1, 1.0, 2.0)
    assert bad[1] == good[1]
    assert not math.isclose(bad[0], good[0], rel_tol=1e-4)


@pytest.mark.parametrize("n,k", [(4, 2), (6, 3), (5, 0)])
def test_a_figure_with_no_area_is_refused(n, k):
    with pytest.raises(ValueError):
        turns.float_identity(n, k, 1.0, 1.0)
