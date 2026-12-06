import kernel.KernelMathlib
import kernel.OutwardRounding
import kernel.SqrtRationalWitness

/-!
WP-4 strict slice: directed (outward) rounding for the real square root on a
nonnegative rational argument. This builds on the exact rational square
bracket from `sqrt_rational_witness_enclosure` (which is backed by Mathlib's
`Real.sq_sqrt` and `Real.sqrt_le_left`) and composes it with the bounded
directed rounding model from `OutwardRounding.lean`.

No compiled `sqrt`, libm, Cython, LLVM, IEEE-754 rounding, `fenv`,
NaN/Infinity, overflow/underflow, dyadic generation or real `double` is
claimed. The argument and endpoints are rational and nonnegative; the
enclosure is the conditional square-bracket witness.
-/

namespace IntvalpyKernel

namespace Elementary

open RoundingFormat

/-- Directed rounding preserves a rational square bracket that encloses the
    real square root. -/
theorem sqrt_outward_rounding
    (format : RoundingFormat) (argument : ℚ) (nonnegative : 0 ≤ argument)
    (lo hi : ℚ) (lo_nonnegative : 0 ≤ lo) (hi_nonnegative : 0 ≤ hi)
    (lo_in_range : inRange format lo)
    (hi_in_range : inRange format hi)
    (lower_square : lo ^ 2 ≤ argument)
    (upper_square : argument ≤ hi ^ 2) :
    ((roundDown format lo : ℚ) : ℝ) ≤ Real.sqrt (argument : ℝ) ∧
      Real.sqrt (argument : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by
  obtain ⟨sqrt_lower, sqrt_upper⟩ :=
    sqrt_rational_witness_enclosure argument nonnegative lo hi
      lo_nonnegative hi_nonnegative lower_square upper_square
  have rounded_lo : roundDown format lo ≤ lo :=
    roundDown_le format lo_in_range
  have rounded_hi : hi ≤ roundUp format hi :=
    le_roundUp format hi_in_range
  constructor
  · have cast_lo : ((roundDown format lo : ℚ) : ℝ) ≤ (lo : ℝ) := by
      exact_mod_cast rounded_lo
    exact cast_lo.trans sqrt_lower
  · have cast_hi : (hi : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by
      exact_mod_cast rounded_hi
    exact sqrt_upper.trans cast_hi

end Elementary
end IntvalpyKernel
