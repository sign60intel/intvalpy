import kernel.KernelMathlib
import kernel.OutwardRounding
import kernel.ExpRationalWitness

/-!
WP-4 strict slice: directed (outward) rounding for the real exponential on a
rational argument in the unit ball. This builds on the exact rational
Taylor/remainder bracket from `exp_rational_witness_enclosure` (which is backed
by Mathlib's `Real.exp_bound`) and composes it with the bounded directed
rounding model from `OutwardRounding.lean`.

The theorem states: if `lo <= exp(argument) <= hi` is established by the
rational witness bracket, and both `lo` and `hi` lie in the finite range of the
format, then the directed endpoints `roundDown(format, lo)` and
`roundUp(format, hi)` also enclose `exp(argument)`.

No compiled `exp`, libm, Cython, LLVM, IEEE-754 rounding, `fenv`, NaN/Infinity,
overflow/underflow, hardware `EXP` or real `double` is claimed. The argument is
rational and restricted to the unit ball; general argument reduction remains a
separate theorem.
-/

namespace IntvalpyKernel

namespace Elementary

open RoundingFormat

/-- Directed rounding preserves a rational Taylor/remainder bracket that
    encloses the real exponential. -/
theorem exp_outward_rounding
    (format : RoundingFormat) (argument : ℚ) (order : ℕ) (order_pos : 0 < order)
    (abs_argument : |argument| ≤ 1)
    (lo hi : ℚ)
    (lo_in_range : inRange format lo)
    (hi_in_range : inRange format hi)
    (lower_witness :
      (lo : ℝ) ≤
        (((∑ m ∈ Finset.range order,
            argument ^ m / (m.factorial : ℚ)) : ℚ) : ℝ)
          - |(argument : ℝ)| ^ order *
              (order.succ / (order.factorial * order) : ℝ))
    (upper_witness :
      (((∑ m ∈ Finset.range order,
          argument ^ m / (m.factorial : ℚ)) : ℚ) : ℝ)
          + |(argument : ℝ)| ^ order *
              (order.succ / (order.factorial * order) : ℝ) ≤ (hi : ℝ)) :
    ((roundDown format lo : ℚ) : ℝ) ≤ Real.exp (argument : ℝ) ∧
      Real.exp (argument : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by
  obtain ⟨exp_lower, exp_upper⟩ :=
    exp_rational_witness_enclosure argument order order_pos abs_argument lo hi
      lower_witness upper_witness
  have rounded_lo : roundDown format lo ≤ lo :=
    roundDown_le format lo_in_range
  have rounded_hi : hi ≤ roundUp format hi :=
    le_roundUp format hi_in_range
  constructor
  · have cast_lo : ((roundDown format lo : ℚ) : ℝ) ≤ (lo : ℝ) := by
      exact_mod_cast rounded_lo
    exact cast_lo.trans exp_lower
  · have cast_hi : (hi : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by
      exact_mod_cast rounded_hi
    exact exp_upper.trans cast_hi

end Elementary
end IntvalpyKernel
