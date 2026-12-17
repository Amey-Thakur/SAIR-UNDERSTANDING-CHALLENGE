# ==============================================================================
# File: turns.py
# Description: A regular polygon with one mark on each side, a from one corner
#   and b from the next. Joining the marks cuts off one triangle per corner and
#   leaves a smaller polygon in the middle. For a square this is the picture
#   that proves Pythagoras. The figures here are the triangle, the square and
#   the hexagon, because those three sit on a lattice, so every coordinate is
#   rational and every comparison is exact rather than close.
# Usage: from src.picture.turns import figure, check
# Tech Stack: Python 3.10+, standard library only
# ==============================================================================

from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction

Vec = tuple[Fraction, Fraction]


# A point is written x + y*u in a basis (1, u). For the square u is a quarter
# turn. For the triangle and the hexagon u is a sixth of a turn. In both cases
# one turn of the figure is a matrix of integers, which is what keeps the
# arithmetic exact.
def _quarter(v: Vec) -> Vec:
    return (-v[1], v[0])


def _sixth(v: Vec) -> Vec:
    return (-v[1], v[0] + v[1])


def _third(v: Vec) -> Vec:
    return _sixth(_sixth(v))


TURN = {3: _third, 4: _quarter, 6: _sixth}


def add(p: Vec, q: Vec) -> Vec:
    return (p[0] + q[0], p[1] + q[1])


def sub(p: Vec, q: Vec) -> Vec:
    return (p[0] - q[0], p[1] - q[1])


def scale(k: Fraction, v: Vec) -> Vec:
    return (k * v[0], k * v[1])


def norm(v: Vec, n: int) -> Fraction:
    """Squared length. The cross term is there because a sixth of a turn is
    not perpendicular to the axis it started from."""
    x, y = v
    return x * x + y * y + (0 if n == 4 else x * y)


def area2(points: list[Vec]) -> Fraction:
    """Twice the area, in units of the lattice cell. The unit cancels in every
    identity below, so it is never converted."""
    total = Fraction(0)
    for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
        total += x0 * y1 - x1 * y0
    return total


@dataclass(frozen=True)
class Figure:
    n: int
    a: Fraction
    b: Fraction
    outer: list
    inner: list
    corners: list


def figure(n: int, a, b) -> Figure:
    """The regular n-gon of side a + b, with each side marked at a."""
    if n not in TURN:
        raise ValueError(f"no lattice holds a regular {n}-gon exactly; "
                         "use float_identity for the other polygons")
    a, b = Fraction(a), Fraction(b)
    if a <= 0 or b <= 0:
        raise ValueError("both parts of a side must be positive")
    turn = TURN[n]
    at, along = (Fraction(0), Fraction(0)), (Fraction(1), Fraction(0))
    outer, inner = [], []
    for _ in range(n):
        outer.append(at)
        inner.append(add(at, scale(a, along)))
        at = add(at, scale(a + b, along))
        along = turn(along)
    if at != outer[0]:
        raise AssertionError("the polygon did not close")
    corners = [[inner[i - 1], outer[i], inner[i]] for i in range(n)]
    return Figure(n, a, b, outer, inner, corners)


# The coefficient of ab in the identity c^2 = a^2 + b^2 + CROSS[n] * a * b. It is
# twice the cosine of the angle turned at each corner.
CROSS = {3: -1, 4: 0, 6: 1}


def check(n: int, a, b) -> Fraction:
    """Verify the whole argument for one figure and return c squared.

    The steps are kept apart because each is a separate claim in the proof, and
    the third is the one the picture never says out loud."""
    fig = figure(n, a, b)
    turn = TURN[n]

    # 1. Every corner triangle is the same triangle, side for side.
    shapes = {tuple(norm(sub(t[(i + 1) % 3], t[i]), n) for i in range(3))
              for t in fig.corners}
    if len(shapes) != 1:
        raise AssertionError("the corner triangles differ")

    # 2. Nothing is left over and nothing is counted twice.
    corner = area2(fig.corners[0])
    if area2(fig.outer) != area2(fig.inner) + n * corner:
        raise AssertionError("the pieces do not fill the polygon")

    # 3. The figure in the middle is regular: one turn carries each of its
    #    sides exactly onto the next.
    sides = [sub(fig.inner[(i + 1) % n], fig.inner[i]) for i in range(n)]
    for i in range(n):
        if turn(sides[i]) != sides[(i + 1) % n]:
            raise AssertionError("the inner figure is not regular")

    # 4. So its area is the same multiple of c^2 that the outer area is of
    #    (a + b)^2, and the identity can be read off.
    c2 = norm(sides[0], n)
    per_square = area2(fig.outer) / (fig.a + fig.b) ** 2
    if area2(fig.inner) != per_square * c2:
        raise AssertionError("area does not scale with the squared side")
    if c2 != fig.a ** 2 + fig.b ** 2 + CROSS[n] * fig.a * fig.b:
        raise AssertionError("the identity fails")
    return c2


def float_identity(n: int, k: int, a: float, b: float) -> tuple[float, float]:
    """The same picture for any polygon, stars included, in floating point.

    Going round n corners while turning k whole times draws the star {n/k} when
    n and k share no factor, and otherwise a smaller figure more than once.
    Returns c squared measured from the figure by area, and c squared from the
    law of cosines. The area is signed, so a region a star winds round twice is
    counted twice on both sides of the balance."""
    if not 0 < 2 * k < n:
        raise ValueError("need 0 < 2k < n: at either end the figure has no "
                         "area, and past the middle it is a mirror image of "
                         "one already covered")
    step = 2 * math.pi * k / n
    at = (0.0, 0.0)
    outer, inner = [], []
    for i in range(n):
        d = (math.cos(i * step), math.sin(i * step))
        outer.append(at)
        inner.append((at[0] + a * d[0], at[1] + a * d[1]))
        at = (at[0] + (a + b) * d[0], at[1] + (a + b) * d[1])
    corners = sum(area2([inner[i - 1], outer[i], inner[i]]) for i in range(n))
    per_square = area2(outer) / (a + b) ** 2
    by_area = (area2(outer) - corners) / per_square
    included = math.pi - step
    by_cosines = a * a + b * b - 2 * a * b * math.cos(included)
    return by_area, by_cosines


if __name__ == "__main__":
    names = {3: "triangle", 4: "square", 6: "hexagon"}
    for sides in (3, 4, 6):
        print(f"  {names[sides]:9} a = 2, b = 3   c^2 = {check(sides, 2, 3)}")
