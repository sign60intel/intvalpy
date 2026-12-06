import kernel.KernelMathlib
import kernel.OutwardRounding
import kernel.CosRationalWitness

/-!
WP-4 strict slice: directed (outward) rounding for the real cosine on a
rational argument in `[0, 1]`. This builds on the exact rational
alternating-tail bracket from `cos_rational_witness_enclosure` (which is
backed by Mathlib's `Real.cos_eq_tsum` and `alternating_series_error_bound`)
and composes it with the bounded directed rounding model from
`OutwardRounding.lean`.

No compiled `cos`, libm, Cython, LLVM, IEEE-754 rounding, `fenv`,
NaN/Infinity, overflow/underflow, negative or periodic argument reduction,
parity-aware endpoint or real `double` is claimed. The argument is rational
and restricted to `[0, 1]`; general argument reduction remains a separate
theorem.
-/

namespace IntvalpyKernel

namespace Elementary

open RoundingFormat

/-- Directed rounding preserves a rational alternating-tail bracket that
    encloses the real cosine on `[0, 1]`. -/
theorem cos_outward_rounding
    (format : RoundingFormat) (argument : ℚ) (order : ℕ) (order_pos : 0 < order)
    (argument_nonneg : 0 ≤ argument) (argument_le_one : argument ≤ 1)
    (lo hi : ℚ)
    (lo_in_range : inRange format lo)
    (hi_in_range : inRange format hi)
    (lower_witness :
      (lo : ℝ) ≤
        (((∑ m ∈ Finset.range order,
            (-1 : ℚ) ^ m * argument ^ (2 * m) / ((2 * m).factorial : ℚ)) : ℚ) : ℝ)
          - ((argument ^ (2 * order) / ((2 * order).factorial : ℚ) : ℚ) : ℝ))
    (upper_witness :
      (((∑ m ∈ Finset.range order,
          (-1 : ℚ) ^ m * argument ^ (2 * m) / ((2 * m).factorial : ℚ)) : ℚ) : ℝ)
        + ((argument ^ (2 * order) / ((2 * order).factorial : ℚ) : ℚ) : ℝ) ≤ (hi : ℝ)) :
    ((roundDown format lo : ℚ) : ℝ) ≤ Real.cos (argument : ℝ) ∧
      Real.cos (argument : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by
  obtain ⟨cos_lower, cos_upper⟩ :=
    cos_rational_witness_enclosure argument order order_pos
      argument_nonneg argument_le_one lo hi lower_witness upper_witness
  have rounded_lo : roundDown format lo ≤ lo :=
    roundDown_le format lo_in_range
  have rounded_hi : hi ≤ roundUp format hi :=
    le_roundUp format hi_in_range
  constructor
  · have cast_lo : ((roundDown format lo : ℚ) : ℝ) ≤ (lo : ℝ) := by
      exact_mod_cast rounded_lo
    exact cast_lo.trans cos_lower
  · have cast_hi : (hi : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by
      exact_mod_cast rounded_hi
    exact cos_upper.trans cast_hi

end Elementary
end IntvalpyKernel
