import kernel.KernelMathlib
import kernel.OutwardRounding
import kernel.ExpRationalWitness

/-!
C3-strict slice 7: full-range outward enclosure for `Real.exp`.

`exp_rational_witness_enclosure` and `exp_outward_rounding` only cover the
unit ball `|argument| ≤ 1`.  This slice reduces an arbitrary rational
argument exactly: for any `k`, `x = y * 2^k` gives the doubling identity
`exp x = (exp y) ^ (2^k)` (`Real.exp_natCast_mul`).  Choosing `k` so that
`|y| ≤ 1` moves the argument into the unit ball, where the accepted
Taylor/remainder witness applies; monotonicity of `x ↦ x ^ (2^k)` on
nonnegative bases (`pow_le_pow_left₀`) carries the rational bracket to
`exp x`.  The endpoints stay exact rational facts the Python checker
recomputes.  No floating point, no `fenv`, no libm and no compiled
exponential is claimed.
-/

namespace IntvalpyKernel

namespace Elementary

open RoundingFormat

/-- Exact doubling reduction: `exp x = (exp y) ^ (2 ^ k)` when `x = y * 2 ^ k`. -/
theorem exp_doubling_reduction
    (x y : ℚ) (k : ℕ)
    (split : x = y * (2 : ℚ) ^ k) :
    Real.exp (x : ℝ) = (Real.exp (y : ℝ)) ^ (2 ^ k) := by
  have hx : (x : ℝ) = ((2 ^ k : ℕ) : ℝ) * (y : ℝ) := by
    rw [split]
    push_cast
    ring
  rw [hx, Real.exp_natCast_mul]

/-- Full-range outward enclosure for `Real.exp` via exact doubling. -/
theorem exp_full_outward_enclosure
    (format : RoundingFormat) (x y : ℚ) (k order : ℕ)
    (order_pos : 0 < order)
    (split : x = y * (2 : ℚ) ^ k)
    (abs_y : |y| ≤ 1)
    (lo_y hi_y : ℚ)
    (lo_y_nonneg : 0 ≤ lo_y)
    (lower_y :
      (lo_y : ℝ) ≤
        (((∑ m ∈ Finset.range order,
            y ^ m / (m.factorial : ℚ)) : ℚ) : ℝ)
          - |(y : ℝ)| ^ order *
              (order.succ / (order.factorial * order) : ℝ))
    (upper_y :
      (((∑ m ∈ Finset.range order,
          y ^ m / (m.factorial : ℚ)) : ℚ) : ℝ)
          + |(y : ℝ)| ^ order *
              (order.succ / (order.factorial * order) : ℝ) ≤ (hi_y : ℝ))
    (lo hi : ℚ)
    (lo_in_range : inRange format lo)
    (hi_in_range : inRange format hi)
    (lo_le : lo ≤ lo_y ^ (2 ^ k))
    (hi_le : hi_y ^ (2 ^ k) ≤ hi) :
    ((roundDown format lo : ℚ) : ℝ) ≤ Real.exp (x : ℝ) ∧
      Real.exp (x : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by
  obtain ⟨exp_lo, exp_hi⟩ :=
    exp_rational_witness_enclosure y order order_pos abs_y lo_y hi_y
      lower_y upper_y
  have hred := exp_doubling_reduction x y k split
  have hpow_lo : (lo_y : ℝ) ^ (2 ^ k) ≤ (Real.exp (y : ℝ)) ^ (2 ^ k) :=
    pow_le_pow_left₀ (by exact_mod_cast lo_y_nonneg) exp_lo (2 ^ k)
  have hpow_hi : (Real.exp (y : ℝ)) ^ (2 ^ k) ≤ (hi_y : ℝ) ^ (2 ^ k) :=
    pow_le_pow_left₀ (le_of_lt (Real.exp_pos (y : ℝ))) exp_hi (2 ^ k)
  have lo_le_exp : (lo : ℝ) ≤ Real.exp (x : ℝ) := by
    rw [hred]
    have h : (lo : ℝ) ≤ (lo_y : ℝ) ^ (2 ^ k) := by exact_mod_cast lo_le
    exact h.trans hpow_lo
  have exp_le_hi : Real.exp (x : ℝ) ≤ (hi : ℝ) := by
    rw [hred]
    have h : (hi_y : ℝ) ^ (2 ^ k) ≤ (hi : ℝ) := by exact_mod_cast hi_le
    exact hpow_hi.trans h
  have rlo : roundDown format lo ≤ lo := roundDown_le format lo_in_range
  have rhi : hi ≤ roundUp format hi := le_roundUp format hi_in_range
  constructor
  · have cast_lo : ((roundDown format lo : ℚ) : ℝ) ≤ (lo : ℝ) := by
      exact_mod_cast rlo
    exact cast_lo.trans lo_le_exp
  · have cast_hi : (hi : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by
      exact_mod_cast rhi
    exact exp_le_hi.trans cast_hi

end Elementary

end IntvalpyKernel
