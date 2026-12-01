import kernel.KernelMathlib

/-!
WP-4 scoped slice: a rational witness for the real square root. The theorem
encloses `Real.sqrt` between two rational endpoints whose squares bracket the
rational argument. It does not claim a compiled `sqrt`, hardware or libm
conformance, IEEE-754 rounding, `fenv`, overflow/underflow or a series
remainder bound.
-/

namespace IntvalpyKernel

namespace Elementary

/-- A rational square bracket is sufficient for a real square-root enclosure. -/
theorem sqrt_rational_witness_enclosure
    (argument : ℚ) (nonnegative : 0 ≤ argument)
    (lo hi : ℚ) (lo_nonnegative : 0 ≤ lo) (hi_nonnegative : 0 ≤ hi)
    (lower_square : lo ^ 2 ≤ argument)
    (upper_square : argument ≤ hi ^ 2) :
    (lo : ℝ) ≤ Real.sqrt (argument : ℝ) ∧
      Real.sqrt (argument : ℝ) ≤ (hi : ℝ) := by
  have argument_nonneg_real : (0 : ℝ) ≤ (argument : ℝ) := by
    exact_mod_cast nonnegative
  have lo_nonneg_real : (0 : ℝ) ≤ (lo : ℝ) := by
    exact_mod_cast lo_nonnegative
  have hi_nonneg_real : (0 : ℝ) ≤ (hi : ℝ) := by
    exact_mod_cast hi_nonnegative
  constructor
  · have lower_sq_real : (lo : ℝ) ^ 2 ≤ (argument : ℝ) := by
      exact_mod_cast lower_square
    have sqrt_sq : (Real.sqrt (argument : ℝ)) ^ 2 = (argument : ℝ) :=
      Real.sq_sqrt argument_nonneg_real
    nlinarith [lo_nonneg_real, Real.sqrt_nonneg (argument : ℝ)]
  · rw [Real.sqrt_le_left hi_nonneg_real]
    exact_mod_cast upper_square

end Elementary
end IntvalpyKernel
