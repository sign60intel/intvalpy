import kernel.KernelMathlib
import kernel.OutwardRounding
import kernel.SqrtRationalWitness

/-!
C3-strict slice 9: full-range outward enclosure for `Real.sqrt`.

`sqrt_rational_witness_enclosure` and `sqrt_outward_rounding` already
cover every nonnegative rational argument, but for large `x` the tight
endpoints are themselves large.  This slice adds the exact scaling
reduction used by the exp/log slices: for `1 ≤ x`, write `x = y * 4^k`
with `1 ≤ y ≤ 4`; then `sqrt x = 2^k * sqrt y`
(`Real.sqrt_mul` and `Real.sqrt_sq_eq_abs`).  The reduced argument `y`
stays in `[1, 4]`, where the accepted square-bracket witness applies
with small endpoints, and monotonicity of `t ↦ 2^k * t` carries the
bracket to `sqrt x`.  Arguments in `[0, 1]` are already covered by the
existing witness with small endpoints, so the two pieces together cover
the whole `[0, ∞)` line.  Every hypothesis stays an exact rational fact
that the Python checker recomputes.  No floating point, no `fenv`, no
libm and no compiled square root is claimed.
-/

namespace IntvalpyKernel

namespace Elementary

open RoundingFormat

/-- Exact scaling reduction: `sqrt x = 2 ^ k * sqrt y` when `x = y * 4 ^ k`. -/
theorem sqrt_scaling_reduction
    (x y : ℚ) (k : ℕ)
    (y_nonneg : 0 ≤ y)
    (split : x = y * (4 : ℚ) ^ k) :
    Real.sqrt (x : ℝ) = (2 : ℝ) ^ k * Real.sqrt (y : ℝ) := by
  have hcast : (x : ℝ) = (y : ℝ) * ((4 : ℝ) ^ k) := by
    have h := congrArg (fun q : ℚ => (q : ℝ)) split
    simp only [Rat.cast_mul, Rat.cast_pow, Rat.cast_ofNat] at h
    exact h
  rw [hcast]
  have y_nn : (0 : ℝ) ≤ (y : ℝ) := by exact_mod_cast y_nonneg
  rw [Real.sqrt_mul y_nn]
  have e1 : ((4 : ℝ) ^ k) = ((2 : ℝ) ^ (2 * k)) := by
    have h42 : (4 : ℝ) = ((2 : ℝ) ^ 2) := by norm_num
    rw [h42, ← pow_mul]
  have e2 : (((2 : ℝ) ^ k) ^ 2) = ((2 : ℝ) ^ (k * 2)) := by
    rw [← pow_mul]
  have h4 : ((4 : ℝ) ^ k) = (((2 : ℝ) ^ k) ^ 2) := by
    rw [e1, e2, show (2 * k) = (k * 2) by ring]
  rw [h4, Real.sqrt_sq_eq_abs, abs_of_nonneg (by positivity), mul_comm]

/-- Full-range outward enclosure for `Real.sqrt` on `1 ≤ x` via exact scaling. -/
theorem sqrt_full_outward_enclosure
    (format : RoundingFormat) (x y : ℚ) (k : ℕ)
    (split : x = y * (4 : ℚ) ^ k)
    (y_nonneg : 0 ≤ y)
    (lo_y hi_y : ℚ)
    (lo_y_nonneg : 0 ≤ lo_y) (hi_y_nonneg : 0 ≤ hi_y)
    (lower_y : lo_y ^ 2 ≤ y)
    (upper_y : y ≤ hi_y ^ 2)
    (lo hi : ℚ)
    (lo_in_range : inRange format lo)
    (hi_in_range : inRange format hi)
    (lo_le : lo ≤ (2 : ℚ) ^ k * lo_y)
    (hi_le : (2 : ℚ) ^ k * hi_y ≤ hi) :
    ((roundDown format lo : ℚ) : ℝ) ≤ Real.sqrt (x : ℝ) ∧
      Real.sqrt (x : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by
  obtain ⟨sqrt_lo, sqrt_hi⟩ :=
    sqrt_rational_witness_enclosure y y_nonneg lo_y hi_y
      lo_y_nonneg hi_y_nonneg lower_y upper_y
  have hred := sqrt_scaling_reduction x y k y_nonneg split
  have hk_nn : (0 : ℝ) ≤ ((2 : ℝ) ^ k) := by positivity
  have lo_le_sqrt : (lo : ℝ) ≤ Real.sqrt (x : ℝ) := by
    rw [hred]
    have h : (lo : ℝ) ≤ ((2 : ℝ) ^ k) * (lo_y : ℝ) := by exact_mod_cast lo_le
    exact h.trans (mul_le_mul_of_nonneg_left sqrt_lo hk_nn)
  have sqrt_le_hi : Real.sqrt (x : ℝ) ≤ (hi : ℝ) := by
    rw [hred]
    have h : ((2 : ℝ) ^ k) * (hi_y : ℝ) ≤ (hi : ℝ) := by exact_mod_cast hi_le
    exact (mul_le_mul_of_nonneg_left sqrt_hi hk_nn).trans h
  have rlo : roundDown format lo ≤ lo := roundDown_le format lo_in_range
  have rhi : hi ≤ roundUp format hi := le_roundUp format hi_in_range
  constructor
  · have cast_lo : ((roundDown format lo : ℚ) : ℝ) ≤ (lo : ℝ) := by
      exact_mod_cast rlo
    exact cast_lo.trans lo_le_sqrt
  · have cast_hi : (hi : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by
      exact_mod_cast rhi
    exact sqrt_le_hi.trans cast_hi

end Elementary

end IntvalpyKernel
