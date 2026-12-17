# Narration script for the rehearsal

> The same seven sections as the entry, at about a third of the length. Read it
> aloud once with a clock before 10 January. The timer gives an estimate, and
> the difference between the two is what the entry needs to know:
> `python -m src.harness.time_script rehearsal/script.md`

## The result (30 s)

[Show the first arrangement. Say nothing for two seconds.]

Here are four copies of one right triangle, inside a square. They leave two
smaller squares uncovered, one on each leg. Now three of the triangles slide.
None of them turns.

[Slide them.]

What they leave this time is one square, on the hypotenuse. The triangles cover
the same area before and after. So the two small squares together equal the large
one.

## Why it resists (35 s)

This proof is convincing, and it skips a step. I said that the
shape in the middle is a square. Look at what we actually know. Its four sides
are equal, because each one is the long side of the same triangle.

[Lean the middle square over into a rhombus.]

This shape also has four equal sides, and it isn't a square. So equal sides are
not a reason. Something has to give us the right angle.

## The key idea (45 s)

[Return to the second arrangement. Mark the four points.]

Go round the outer square in one direction. On every side, the mark sits at the
same distance from the corner where that side begins.

[Turn the whole figure by a quarter turn.]

Turn the picture by a quarter turn. Each side lands on the next one. So each mark
lands on the next mark, and the middle shape lands on itself. A four-sided shape
that a quarter turn carries onto itself is a square. That is the whole reason. It
is a symmetry of the picture, and no angle was measured.

## The hardest step (50 s)

Why does the turn have to be exactly that one? Let's break it.

[Show a hexagon with marks at two and one, alternately.]

In this hexagon the marks alternate, two units along one side, then one unit
along the next. A third of a turn still carries the picture onto itself. So there
is symmetry here. But the middle shape has short sides and long sides, and it is
not regular. The turn we need is the one that takes each side to the very next
side. If the marks allow that turn, every side of the middle shape is equal, and
so is every angle.

## The question it opens (30 s)

Now listen to the reason again. The turn that takes each side to the next carries
the picture onto itself. It never mentions a square. So what happens in a
triangle, or in a hexagon? The middle shape must be regular there too. And if it
is regular, comparing areas has to tell us something about its side.

## What was found (70 s)

[Show the triangle, then the hexagon, with the corners shaded.]

In the triangle, c squared is a squared plus b squared, minus a b. In the square
it is the formula we started with. In the hexagon it is a squared plus b squared,
plus a b.

[Fade in the general formula.]

In general, the correction is two a b times the cosine of the angle you turn at
each corner. Stars give more angles, and between them they come as close as you
like to every angle there is. So the formula holds for every triangle.

[Pause.]

You have met it before. It is the law of cosines. One symmetry gives both
theorems, and the right angle is simply the case where the correction
disappears.

## What is not claimed (40 s)

Was the question new? No. The law of cosines is in Euclid. The question came out
of the idea, the answer is right, and somebody had it more than two thousand
years ago. That is why this is a rehearsal and not an entry. What it shows is
the method. Find the step that everyone walks past, ask why it holds, and then
see where else the same reason works.
