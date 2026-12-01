import kernel.KernelMathlib
import kernel.OutwardRounding

/-!
Stage 4 theorem: actual rational bounds for the real square root, followed by
the Stage 3 directed-rounding transfer.

The square-root enclosure is proved here from Mathlib; no transcendental series
hypothesis is needed for this function. The compiled floating-point
implementation is not in scope.
-/

namespace IntvalpyKernel

namespace Elementary

open RoundingFormat

/-- Canonical rational bounds used by the Python checker for `sqrt`. -/
theorem sqrt_rational_bounds (argument : ℚ) (nonnegative : 0 ≤ argument) :
    (0 : ℝ) ≤ Real.sqrt (argument : ℝ) ∧
      Real.sqrt (argument : ℝ) ≤ (max 1 argument : ℚ) := by
  constructor
  · exact Real.sqrt_nonneg _
  · have cast_nonnegative : (0 : ℝ) ≤ (argument : ℝ) := by
      exact_mod_cast nonnegative
    have upper_bound : (argument : ℝ) ≤ (max 1 argument : ℚ) := by
      exact_mod_cast (le_max_right 1 argument)
    have upper_at_least_one : (1 : ℝ) ≤ (max 1 argument : ℚ) := by
      exact_mod_cast (le_max_left 1 argument)
    rw [Real.sqrt_le_iff]
    constructor
    · exact cast_nonnegative.trans upper_bound
    · nlinarith [upper_at_least_one]

/-- Outward endpoints for `sqrt` when the canonical bounds fit the finite
rounding format. -/
theorem sqrt_outward (format : RoundingFormat) (argument : ℚ)
    (nonnegative : 0 ≤ argument)
    (lower_in_range : inRange format 0)
    (upper_in_range : inRange format (max 1 argument)) :
    ((roundDown format 0 : ℚ) : ℝ) ≤ Real.sqrt (argument : ℝ) ∧
      Real.sqrt (argument : ℝ) ≤
        ((roundUp format (max 1 argument) : ℚ) : ℝ) := by
  have bounds := sqrt_rational_bounds argument nonnegative
  constructor
  · have rounded_le : roundDown format 0 ≤ (0 : ℚ) :=
      roundDown_le format lower_in_range
    have casted : ((roundDown format 0 : ℚ) : ℝ) ≤ (0 : ℝ) := by
      exact_mod_cast rounded_le
    exact casted.trans bounds.1
  · have upper_le_rounded : (max 1 argument : ℚ) ≤ roundUp format (max 1 argument) :=
      le_roundUp format upper_in_range
    have casted : ((max 1 argument : ℚ) : ℝ) ≤
        ((roundUp format (max 1 argument) : ℚ) : ℝ) := by
      exact_mod_cast upper_le_rounded
    exact bounds.2.trans casted

end Elementary
end IntvalpyKernel
