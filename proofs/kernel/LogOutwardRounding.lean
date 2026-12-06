import kernel.KernelMathlib
import kernel.OutwardRounding
import kernel.LogArtanhTailWitness

/-!
WP-4 strict slice: directed (outward) rounding for the real logarithm on a
rational argument in `[1, 2]`. This builds on the exact rational artanh-tail
bracket from `log_artanh_tail_rational_witness_enclosure` (which is backed by
Mathlib's `Real.log_eq_two_mul_artanh` and the ready-made artanh tail bounds)
and composes it with the bounded directed rounding model from
`OutwardRounding.lean`.

No compiled `log`, libm, Cython, LLVM, IEEE-754 rounding, `fenv`,
NaN/Infinity, overflow/underflow, `log 2` recombination, dyadic argument
reduction or real `double` is claimed. The argument is rational and restricted
to `[1, 2]`; general argument reduction remains a separate theorem.
-/

namespace IntvalpyKernel

namespace Elementary

open RoundingFormat

/-- Directed rounding preserves a rational artanh-tail bracket that encloses
    the real logarithm on `[1, 2]`. -/
theorem log_outward_rounding
    (format : RoundingFormat) (argument : ℚ) (order : ℕ) (order_pos : 0 < order)
    (argument_ge_one : 1 ≤ argument) (argument_le_two : argument ≤ 2)
    (lo hi : ℚ)
    (lo_in_range : inRange format lo)
    (hi_in_range : inRange format hi)
    (lower_witness :
      (lo : ℝ) ≤
        2 * ∑ i ∈ Finset.range order,
          ((((argument - 1) / (argument + 1) : ℚ) : ℝ) ^ (2 * i + 1)) /
            (2 * i + 1 : ℝ))
    (upper_witness :
      2 * (∑ i ∈ Finset.range order,
          ((((argument - 1) / (argument + 1) : ℚ) : ℝ) ^ (2 * i + 1)) /
            (2 * i + 1 : ℝ)) +
        2 * ((((argument - 1) / (argument + 1) : ℚ) : ℝ) ^ (2 * order + 1)) /
          (1 - (((argument - 1) / (argument + 1) : ℚ) : ℝ) ^ 2) ≤ (hi : ℝ)) :
    ((roundDown format lo : ℚ) : ℝ) ≤ Real.log (argument : ℝ) ∧
      Real.log (argument : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by
  obtain ⟨log_lower, log_upper⟩ :=
    log_artanh_tail_rational_witness_enclosure argument order order_pos
      argument_ge_one argument_le_two lo hi lower_witness upper_witness
  have rounded_lo : roundDown format lo ≤ lo :=
    roundDown_le format lo_in_range
  have rounded_hi : hi ≤ roundUp format hi :=
    le_roundUp format hi_in_range
  constructor
  · have cast_lo : ((roundDown format lo : ℚ) : ℝ) ≤ (lo : ℝ) := by
      exact_mod_cast rounded_lo
    exact cast_lo.trans log_lower
  · have cast_hi : (hi : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by
      exact_mod_cast rounded_hi
    exact log_upper.trans cast_hi

end Elementary
end IntvalpyKernel
