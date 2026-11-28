import kernel.BoundaryStateModel

/-!
WP-2 first slice: boundary results for division by a proper rational interval
whose projection contains zero. This file does not change the WP-1
`decDivOptional` slice. It adds a separate guarded function and proves three
laws: zero-over-zero gives NaI, division by the exact point `[0,0]` gives NaI,
and division by a nondegenerate zero divisor with a zero-free proper numerator
is unsupported (`none`).

Improper operands, full zero-divisor classification, unbounded results, IEEE
flags, binary64, libm and compiled conformance are outside this slice.
-/

namespace IntvalpyKernel

namespace Interval

set_option maxHeartbeats 800000

/-- Boolean test for the exact point interval `[0,0]`. -/
def isPointZero (interval : Interval) : Bool :=
  decide (interval.lower = 0 ∧ interval.upper = 0)

/-- Guarded division refined for proper zero divisors. `none` still means
"not specified by this finite rational model", never an interval result. -/
def decDivProperZeroBoundary : DecoratedInterval → DecoratedInterval →
    Option DecoratedInterval
  | .nai, _ => some .nai
  | _, .nai => some .nai
  | .finite _ Decoration.ILL, _ => some .nai
  | _, .finite _ Decoration.ILL => some .nai
  | .empty, _ => some .empty
  | _, .empty => some .empty
  | .finite left left_decoration, .finite right right_decoration =>
      if containsZero right then
        if containsZero left then some .nai
        else if isPointZero right then some .nai
        else none
      else some (.finite (krDiv left right)
        (decorationMin left_decoration right_decoration))

/-- A point-zero interval has a projection containing zero. -/
private lemma containsZero_of_isPointZero (interval : Interval)
    (point_zero : isPointZero interval = true) : containsZero interval = true := by
  rcases interval with ⟨lower, upper⟩
  simp [isPointZero] at point_zero
  rcases point_zero with ⟨rfl, rfl⟩
  simp [containsZero, pro]

/-- The three proper zero-divisor boundary laws. -/
theorem proper_zero_divisor_boundary_laws (left right : Interval)
    (_left_proper : IsProper left) (_right_proper : IsProper right)
    (left_decoration right_decoration : Decoration)
    (left_not_ill : left_decoration ≠ Decoration.ILL)
    (right_not_ill : right_decoration ≠ Decoration.ILL) :
    (containsZero left = true → containsZero right = true →
      decDivProperZeroBoundary (.finite left left_decoration)
          (.finite right right_decoration) = some .nai) ∧
    (containsZero left = false → isPointZero right = true →
      decDivProperZeroBoundary (.finite left left_decoration)
          (.finite right right_decoration) = some .nai) ∧
    (containsZero left = false → containsZero right = true →
      isPointZero right = false →
      decDivProperZeroBoundary (.finite left left_decoration)
          (.finite right right_decoration) = none) := by
  constructor
  · intro left_zero right_zero
    simp [decDivProperZeroBoundary, right_zero, left_zero]
  constructor
  · intro left_zero point_zero
    have right_zero : containsZero right = true :=
      containsZero_of_isPointZero right point_zero
    simp [decDivProperZeroBoundary, right_zero, left_zero, point_zero]
  · intro left_zero right_zero not_point_zero
    simp [decDivProperZeroBoundary, right_zero, left_zero, not_point_zero]

end Interval

end IntvalpyKernel
