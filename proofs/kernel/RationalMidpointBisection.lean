import kernel.KernelMathlib
import kernel.Basic

/-!
Post-Stage 6 algebraic core: scalar rational midpoint bisection identities.

The machine-checked statements use only the rational numbers `a` and `b` with
`a ≤ b`. They prove that `(a + b) / 2` lies between the endpoints, halves the
distance to each endpoint, and that the two distances sum to `b - a`. No claim
is made about binary64 midpoints, floating-point `.mid`, IEEE-754 rounding,
interval solution sets, optimal enclosures, division of intervals, powers,
transcendental functions, compiled arithmetic, Cython, libm, fenv or conformance.
-/

namespace IntvalpyKernel

namespace RationalMidpointBisection

set_option maxHeartbeats 800000

/-- Scalar rational midpoint; there is no floating-point or binary64 operation. -/
def midpoint (lower upper : ℚ) : ℚ :=
  (lower + upper) / 2

/-- For ordered rational endpoints, the midpoint lies inside the interval and
splits its rational width into two equal halves. -/
theorem rational_midpoint_bisection_identity (lower upper : ℚ)
    (ordered : lower ≤ upper) :
    lower ≤ midpoint lower upper ∧
      midpoint lower upper ≤ upper ∧
      midpoint lower upper - lower = (upper - lower) / 2 ∧
      upper - midpoint lower upper = (upper - lower) / 2 ∧
      (midpoint lower upper - lower) + (upper - midpoint lower upper) =
        upper - lower := by
  dsimp [midpoint]
  constructor
  · linarith
  constructor
  · linarith
  constructor
  · ring
  constructor
  · ring
  · ring

end RationalMidpointBisection

end IntvalpyKernel
