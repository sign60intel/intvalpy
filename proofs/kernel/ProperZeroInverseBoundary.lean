import kernel.ProperZeroDivisorBoundary

/-!
WP-2 first slice, unary part: boundary results for the inverse of a proper
rational interval whose projection contains zero. This file does not change
the WP-1 inverse laws or the WP-2 division slice. It adds a separate guarded
function and proves three laws: the exact point `[0,0]` gives NaI, a
nondegenerate zero divisor is unsupported (`none`), and a zero-free operand has
an exact Kaucher inverse with the same decoration.

Improper operands, unbounded results, IEEE flavors, binary64 and compiled
conformance are outside this slice.
-/

namespace IntvalpyKernel

namespace Interval

set_option maxHeartbeats 800000

/-- A point-zero interval has a projection containing zero. -/
private lemma containsZero_of_point_zero (interval : Interval)
    (point_zero : isPointZero interval = true) : containsZero interval = true := by
  rcases interval with ⟨lower, upper⟩
  simp [isPointZero] at point_zero
  rcases point_zero with ⟨rfl, rfl⟩
  simp [containsZero, pro]

/-- Guarded unary inverse refined for proper zero divisors. `none` still means
"not specified by this finite rational model", never an interval result. -/
def decInvProperZeroBoundary : DecoratedInterval → Option DecoratedInterval
  | .nai => some .nai
  | .finite _ Decoration.ILL => some .nai
  | .empty => some .empty
  | .finite interval decoration =>
      if h : containsZero interval = false then
        some (.finite (inv interval
          ((containsZero_eq_false_iff_avoidsZero interval).mp h)) decoration)
      else if isPointZero interval then
        some .nai
      else
        none

/-- The three proper zero-inverse boundary laws. -/
theorem proper_zero_inverse_boundary_laws (operand : Interval)
    (_proper : IsProper operand) (decoration : Decoration)
    (decoration_not_ill : decoration ≠ Decoration.ILL) :
    (isPointZero operand = true →
      decInvProperZeroBoundary (.finite operand decoration) = some .nai) ∧
    (containsZero operand = true → isPointZero operand = false →
      decInvProperZeroBoundary (.finite operand decoration) = none) ∧
    (∀ h : containsZero operand = false,
      decInvProperZeroBoundary (.finite operand decoration) =
        some (.finite (inv operand
          ((containsZero_eq_false_iff_avoidsZero operand).mp h)) decoration)) := by
  constructor
  · intro point_zero
    have zero_true : containsZero operand = true :=
      containsZero_of_point_zero operand point_zero
    simp [decInvProperZeroBoundary, zero_true, point_zero]
  constructor
  · intro zero_true point_false
    simp [decInvProperZeroBoundary, zero_true, point_false]
  · intro h
    simp [decInvProperZeroBoundary, h]

end Interval

end IntvalpyKernel
