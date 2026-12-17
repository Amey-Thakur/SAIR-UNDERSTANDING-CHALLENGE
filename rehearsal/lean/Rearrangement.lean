/-
  File: Rearrangement.lean
  Description: The arithmetic behind the rehearsal, checked by Lean's kernel.
    Each hypothesis says that one large regular polygon of side a + b is filled
    by a smaller one and one triangle per corner. Each conclusion is the
    identity the picture proves. The variable cc stands for the squared side of
    the smaller polygon. It is not written c * c, because the side itself is
    seldom a whole number: for a = 2 and b = 3 the three values of cc are 7, 13
    and 19. The geometry that justifies the hypotheses is checked separately,
    by src/picture. This file covers the step from the count to the identity
    and claims no more than that.
  Usage: lean Rearrangement.lean
  Tech Stack: Lean 4, core library only
-/

namespace Rearrangement

/-- The expansion all three figures share. -/
theorem expand (a b : Int) :
    (a + b) * (a + b) = a * a + 2 * (a * b) + b * b := by
  rw [Int.add_mul, Int.mul_add, Int.mul_add, Int.mul_comm b a]
  omega

/-- Square, counted in unit squares. The four corner triangles make two
rectangles of sides a and b. This is the theorem of Pythagoras. -/
theorem square (a b cc : Int)
    (fill : (a + b) * (a + b) = cc + 2 * (a * b)) :
    cc = a * a + b * b := by
  rw [expand] at fill
  omega

/-- Triangle, counted in small equilateral triangles. An equilateral triangle
of side s holds s * s of them, and each corner holds a * b. -/
theorem triangle (a b cc : Int)
    (fill : (a + b) * (a + b) = cc + 3 * (a * b)) :
    cc = a * a + b * b - a * b := by
  rw [expand] at fill
  omega

/-- Hexagon, in the same unit. A regular hexagon of side s holds 6 * (s * s)
of the small triangles, and each corner again holds a * b. -/
theorem hexagon (a b cc : Int)
    (fill : 6 * ((a + b) * (a + b)) = 6 * cc + 6 * (a * b)) :
    cc = a * a + b * b + a * b := by
  rw [expand] at fill
  omega

/-- The repository's own example, so that no hypothesis above is empty: with
a = 2 and b = 3 each count is met, by 13, 7 and 19. -/
example : ((2 + 3) * (2 + 3) : Int) = 13 + 2 * (2 * 3) := by decide
example : ((2 + 3) * (2 + 3) : Int) = 7 + 3 * (2 * 3) := by decide
example : (6 * ((2 + 3) * (2 + 3)) : Int) = 6 * 19 + 6 * (2 * 3) := by decide

end Rearrangement

#print axioms Rearrangement.square
#print axioms Rearrangement.triangle
#print axioms Rearrangement.hexagon
