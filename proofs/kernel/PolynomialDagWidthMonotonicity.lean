import kernel.KernelMathlib
import kernel.Basic
import kernel.RationalExpressionCore

/-!
Post-Stage 6 algebraic core: width monotonicity for rational polynomial DAGs.

The machine-checked statement says that narrowing the input boxes cannot
increase the width of the evaluated interval for a finite polynomial DAG over
proper rational endpoints. This follows from inclusion isotonicity of the
evaluation and the endpoint definition of width. No claim is made about
solution sets, optimal or sharp enclosures, division, powers, transcendental
functions, compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64
conformance.
-/

namespace IntvalpyKernel

namespace PolynomialDagWidthMonotonicity

open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.RationalExpressionCore
open _root_.IntvalpyKernel.RationalExpressionCore.PolynomialDag

set_option maxHeartbeats 800000

/-- Endpoint width of a rational interval. -/
def width (interval : Interval) : ℚ :=
  interval.upper - interval.lower

/-- Inclusion of proper intervals implies monotone endpoint width. -/
theorem interval_width_mono {inner outer : Interval}
    (inclusion : Included inner outer) :
    width inner ≤ width outer := by
  rcases inner with ⟨inner_lower, inner_upper⟩
  rcases outer with ⟨outer_lower, outer_upper⟩
  change outer_lower ≤ inner_lower ∧ inner_upper ≤ outer_upper at inclusion
  dsimp [width]
  linarith

/-- Width monotonicity for finite rational polynomial DAG evaluation. -/
theorem rational_polynomial_dag_width_monotonicity {n : Nat}
    (dag : PolynomialDag n)
    (constants_proper : constantsProper dag)
    {inner outer : Fin n → Interval}
    (inner_proper : boxProper inner)
    (outer_proper : boxProper outer)
    (box_inclusion : boxIncluded inner outer) :
    width (evaluate dag inner) ≤ width (evaluate dag outer) := by
  exact interval_width_mono
    (rational_polynomial_dag_inclusion_core
      dag constants_proper inner_proper outer_proper box_inclusion)

end PolynomialDagWidthMonotonicity

end IntvalpyKernel
