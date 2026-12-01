import kernel.KernelMathlib
import kernel.Basic

/-!
Post-Stage 6 algebraic core: endpoint width under Kaucher negation and
subtraction.

The machine-checked statements are exact rational endpoint identities for all
endpoint pairs, proper or improper. They prove that negation preserves endpoint
width and that subtraction is additive in widths. No claim is made about
solution-set widths, optimal enclosures, point-value or DAG evaluation,
division, powers, transcendental functions, compiled arithmetic, IEEE-754,
Cython, libm, fenv or binary64 conformance.
-/

namespace IntvalpyKernel

namespace IntervalWidthNegationSubtraction

open _root_.IntvalpyKernel.Interval

set_option maxHeartbeats 800000

/-- Endpoint width of a rational interval. -/
def width (interval : Interval) : ℚ :=
  interval.upper - interval.lower

/-- Kaucher negation preserves endpoint width, and Kaucher subtraction adds
endpoint widths. Both identities are exact for proper and improper endpoints. -/
theorem interval_width_negation_subtraction (first second : Interval) :
    width (neg first) = width first ∧
      width (sub first second) = width first + width second := by
  rcases first with ⟨a, b⟩
  rcases second with ⟨c, d⟩
  dsimp [width, neg, sub]
  constructor <;> ring

end IntervalWidthNegationSubtraction

end IntvalpyKernel
