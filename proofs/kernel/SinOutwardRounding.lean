import kernel.KernelMathlib
import kernel.OutwardRounding
import kernel.SinRationalWitness

/-!
WP-4 strict slice: directed (outward) rounding for the real sine on the
rational unit ball `|argument| ≤ 1`. This builds on the exact rational
sign-oriented alternating-tail bracket from `sin_rational_witness_enclosure`
(which is backed by Mathlib's `Real.sin_eq_tsum`,
`alternating_series_error_bound` and `Real.sin_neg`) and composes it with the
bounded directed rounding model from `OutwardRounding.lean`.

No compiled `sin`, libm, Cython, LLVM, IEEE-754 rounding, `fenv`,
NaN/Infinity, overflow/underflow, periodic or `pi` reduction, dyadic exponent,
parity-aware endpoint or real `double` is claimed. The argument is rational
and restricted to `|argument| ≤ 1`; general argument reduction remains a
separate theorem.
-/

namespace IntvalpyKernel

namespace Elementary

open RoundingFormat

/-- Directed rounding preserves a rational sign-oriented alternating-tail
    bracket that encloses the real sine on the unit ball. -/
theorem sin_outward_rounding
    (format : RoundingFormat) (argument : ℚ) (order : ℕ) (order_pos : 0 < order)
    (abs_argument : |argument| ≤ 1)
    (lo hi : ℚ)
    (lo_in_range : inRange format lo)
    (hi_in_range : inRange format hi)
    (lower_witness :
      (lo : ℝ) ≤
        if 0 ≤ argument then
          (((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * |argument| ^ (2 * m + 1) /
                ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
            - ((|argument| ^ (2 * order + 1) /
                ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ)
        else
          -((((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * |argument| ^ (2 * m + 1) /
                ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
            + ((|argument| ^ (2 * order + 1) /
                ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ)))
    (upper_witness :
      (if 0 ≤ argument then
          (((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * |argument| ^ (2 * m + 1) /
                ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
            + ((|argument| ^ (2 * order + 1) /
                ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ)
        else
          -((((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * |argument| ^ (2 * m + 1) /
                ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
            - ((|argument| ^ (2 * order + 1) /
                ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ))) ≤ (hi : ℝ)) :
    ((roundDown format lo : ℚ) : ℝ) ≤ Real.sin (argument : ℝ) ∧
      Real.sin (argument : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by
  obtain ⟨sin_lower, sin_upper⟩ :=
    sin_rational_witness_enclosure argument order order_pos
      abs_argument lo hi lower_witness upper_witness
  have rounded_lo : roundDown format lo ≤ lo :=
    roundDown_le format lo_in_range
  have rounded_hi : hi ≤ roundUp format hi :=
    le_roundUp format hi_in_range
  constructor
  · have cast_lo : ((roundDown format lo : ℚ) : ℝ) ≤ (lo : ℝ) := by
      exact_mod_cast rounded_lo
    exact cast_lo.trans sin_lower
  · have cast_hi : (hi : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by
      exact_mod_cast rounded_hi
    exact sin_upper.trans cast_hi

end Elementary
end IntvalpyKernel
