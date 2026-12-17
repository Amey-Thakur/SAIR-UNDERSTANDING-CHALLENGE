<div align="center">

# The rehearsal

**The whole method on one small theorem, including the part where it fails.**

[Back to the repository](../README.md) &nbsp;·&nbsp;
[The geometry](../src/picture/) &nbsp;·&nbsp;
[The algebra in Lean](lean/Rearrangement.lean) &nbsp;·&nbsp;
[The report](report/main.tex) &nbsp;·&nbsp;
[The script](script.md) &nbsp;·&nbsp;
[Documentation](../docs/README.md)

</div>

---

> [!IMPORTANT]
> Nothing on this page is new, and it is not an entry. It exists so that the
> method has been tried once, from end to end, before it is needed.

## The result

In a right triangle with legs `a` and `b` and hypotenuse `c`, `a² + b² = c²`.

The proof is the picture on the competition page. Put four copies of the
triangle in a square of side `a + b`. Arranged one way they leave the squares on
`a` and on `b`. Slide three of them and they leave the square on `c`. The
triangles cover the same area both times, so what is left over is the same too.

## The hardest step

The sliding is easy to see. The step that is easy to accept without seeing is
this one: **why is the tilted shape in the middle a square?**

Its four sides are equal, because each is the hypotenuse of the same triangle.
That makes it a rhombus, and a rhombus is not enough.

The usual answer is to chase angles. The shorter one is a symmetry. Each side of
the outer square is marked at distance `a` from the corner where it starts,
going round in one direction. Turn the whole figure by a quarter turn about its
centre, and the square lands on itself, each side lands on the next, and each
mark lands on the next mark. So the middle shape is carried onto itself by a
quarter turn, and a four-sided figure with that property is a square.

**What fails without it.** Equal sides alone are not enough. Hinge four rods of
length `c` into a rhombus and fix the same right triangle to the outside of each.
Where two triangles meet, their acute angles add up to 90°, so the outer edge
runs straight only if the angle of the rhombus is 90° as well. At any other angle
the four sides are still equal, and the outer figure is not a square.

Move a single mark and the symmetry goes too. Two of the middle sides change
length, and there is no single `c` left to square.

Some symmetry is not enough either. Mark a hexagon of side 5 at 2 and at 1 in
turn. A third of a turn still carries it onto itself, and the squared sides of
the middle figure are 13 and 28 alternately. The turn has to be the one that
takes each side to the next.

## The key idea

> The middle figure is regular because the turn that takes each side to the next
> carries the whole picture onto itself.

That sentence does not say *square*. It does not say *right angle* either. This
is the test of whether an idea has been found: it can be moved.

## The question it opens

Draw any regular polygon with side `a + b`, go round it marking every side at
`a`, and join the marks. The turn that takes each side to the next still carries
the picture onto itself, so the middle figure is a regular polygon with the same
number of sides. Call its side `c`. Comparing areas must then give some identity
between `a`, `b` and `c`.

**Which identity does each polygon give?**

## What was found

Three polygons sit on a lattice, so their areas can be counted exactly.

| Outer figure | Unit of area | What fills it | Identity |
| :--- | :--- | :--- | :--- |
| Triangle | Small equilateral triangle | `(a + b)² = c² + 3ab` | `c² = a² + b² − ab` |
| Square | Unit square | `(a + b)² = c² + 2ab` | `c² = a² + b²` |
| Hexagon | Small equilateral triangle | `6(a + b)² = 6c² + 6ab` | `c² = a² + b² + ab` |

For a polygon with `n` sides, let `θ = 360° / n` be the angle turned at each
corner. The same count gives

> `c² = a² + b² + 2ab · cos θ`

**Stars give more angles.** Go round `n` corners while turning `k` whole times,
with `0 < 2k < n`, and the same formula holds with `θ = 360° · k / n`. A star
crosses itself, so its area is counted with multiplicity: a region the path winds
round twice counts twice, in the large star and in the small one.

**One corner gives them all.** Each corner is a triangle with sides `a` and `b`
enclosing `180° − θ`, and `c` is its third side. That makes sense at every angle,
including those where no polygon closes up. The angles `360° · k / n` come as
close as you like to every angle between 0° and 180°. Turning the side of length
`b` through a small angle moves its end by at most `b` times that angle in
radians, so `c` changes by no more than that. Both sides of the formula are
therefore continuous in `θ`, and it holds at every angle in between.

Write `C` for the enclosed angle `180° − θ`, and the formula becomes
`c² = a² + b² − 2ab · cos C`. That is the **law of cosines**, with Pythagoras as
the case in the middle.

One warning belongs here. The count for a general polygon uses
`tan(θ/2) = (1 − cos θ) / sin θ`. If that is derived from
`sin² + cos² = 1`, the argument assumes Pythagoras in order to prove it. It can
be read off the angle in a semicircle instead, and then nothing is assumed.

## Is the question new?

No, and this is the most useful part of the rehearsal.

The question grows out of the idea, as the rules ask. The answer is correct and
has been checked. It is also the law of cosines, which is in Euclid as
Propositions 12 and 13 of Book II. So this is understanding with no discovery,
and the rules ask for both.

It also shows when the search should have happened. The words that expose it,
*law of cosines*, only appear once the general formula has been written down. So
[novelty](../docs/method/novelty.md) is searched once when the question is
chosen, and again when something has been found.

## What is checked, and by what

| Claim | Checked by | Strength |
| :--- | :--- | :--- |
| The two arrangements fill the same square with no gap and no overlap | [slide.py](../src/picture/slide.py) | Exact, for chosen `a` and `b` |
| The middle figure is regular, for 3, 4 and 6 sides | [turns.py](../src/picture/turns.py) | Exact, for chosen `a` and `b` |
| The hexagon marked at 2 and 1 has a middle that is not regular | [test_picture.py](../tests/test_picture.py) | Exact, for that hexagon |
| The three identities follow from the counts | [Rearrangement.lean](lean/Rearrangement.lean) | Proved, for all integers `a` and `b` |
| The general formula, for stars of up to 15 points | [test_picture.py](../tests/test_picture.py) | Floating point, one pair of lengths |

The Lean file starts from the counts. It does not prove the geometry that gives
them, and it says so at the top.

```bash
python -m src.picture.turns
python -m pytest tests/test_picture.py -q
cd rehearsal/lean
lean Rearrangement.lean
```

## The texts an entry needs

| Text | Purpose |
| :--- | :--- |
| [report/main.tex](report/main.tex) | The argument above as a short paper, with a proof of each step. It builds within the ten pages an entry is allowed |
| [script.md](script.md) | The same argument as about five minutes of narration, to be read aloud once with a clock |

There is no video of the rehearsal. The first recording belongs to the entry.
