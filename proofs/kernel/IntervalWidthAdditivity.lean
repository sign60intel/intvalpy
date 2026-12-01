import kernel.KernelMathlib
import kernel.Basic

/-!
Post-Stage 6 algebraic core: additivity of endpoint width for proper rational
intervals.

The machine-checked statement is an exact equality over rational endpoints: the
width of the endpointwise sum of two proper intervals equals the sum of their
widths, and the sum is again proper. The Python checker recomputes both input
intervals, the endpointwise sum, all three widths and the equality. No claim is
made about solution-set widths, optimal or sharp enclosures, division, powers,
transcendental functions, compiled arithmetic, IEEE-754, Cython, libm, fenv or
binary64 conformance.
-/

namespace IntvalpyKernel

namespace IntervalWidthAdditivity

open _root_.IntvalpyKernel.Interval

set_option maxHeartbeats 800000

/-- Endpoint width of a rational interval. -/
def width (interval : Interval) : ℚ :=
  interval.upper - interval.lower

/-- The endpointwise sum of two proper intervals is proper. -/
theorem add_proper (left right : Interval)
    (left_proper : IsProper left) (right_proper : IsProper right) :
    IsProper (add left right) := by
  rcases left with ⟨left_lower, left_upper⟩
  rcases right with ⟨right_lower, right_upper⟩
  dsimp [IsProper, add] at left_proper right_proper ⊢
  linarith

/-- Endpoint width is additive under endpointwise addition. -/
theorem interval_width_additivity (left right : Interval)
    (left_proper : IsProper left) (right_proper : IsProper right) :
    IsProper (add left right) ∧ width (add left right) = width left + width right := by
  rcases left with ⟨left_lower, left_upper⟩
  rcases right with ⟨right_lower, right_upper⟩
  dsimp [IsProper, add, width] at left_proper right_proper ⊢
  constructor
  · linarith
  · ring

end IntervalWidthAdditivity

end IntvalpyKernel
