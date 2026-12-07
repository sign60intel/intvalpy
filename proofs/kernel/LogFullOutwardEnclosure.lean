import kernel.KernelMathlib
import kernel.OutwardRounding
import kernel.LogArtanhTailWitness

/-!
C3-strict slice 8: full-range outward enclosure for `Real.log`.

`log_artanh_tail_rational_witness_enclosure` and `log_outward_rounding`
only cover `[1, 2]`.  This slice reduces an arbitrary positive rational
argument exactly: for any `k : ℤ`, `x = y * 2 ^ k` with `1 ≤ y ≤ 2` gives
the dyadic identity `log x = log y + k * log 2` (`Real.log_mul` and
`Real.log_zpow`).  Choosing `k` so that `y ∈ [1, 2]` moves the argument
into the accepted artanh-tail bracket, where both `log y` and `log 2`
have exact rational witnesses; the sign of `k` selects the correct
endpoint (`k * lo2` vs `k * hi2`).  The endpoints stay exact rational
facts the Python checker recomputes.  No floating point, no `fenv`, no
libm and no compiled logarithm is claimed.
-/

namespace IntvalpyKernel

namespace Elementary

open RoundingFormat

/-- Exact dyadic reduction: `log x = log y + k * log 2` when `x = y * 2 ^ k`. -/
theorem log_dyadic_reduction
    (x y : ℚ) (k : ℤ)
    (x_pos : 0 < x) (y_pos : 0 < y)
    (split : x = y * (2 : ℚ) ^ k) :
    Real.log (x : ℝ) = Real.log (y : ℝ) + (k : ℝ) * Real.log 2 := by
  have hx_pos : (0 : ℝ) < (x : ℝ) := by exact_mod_cast x_pos
  have hy_pos : (0 : ℝ) < (y : ℝ) := by exact_mod_cast y_pos
  have hcast : (x : ℝ) = (y : ℝ) * ((2 : ℝ) ^ k) := by
    have h := congrArg (fun q : ℚ => (q : ℝ)) split
    simp only [Rat.cast_mul, Rat.cast_zpow] at h
    norm_num at h
    exact h
  rw [hcast]
  rw [Real.log_mul (ne_of_gt hy_pos) (zpow_ne_zero k (by norm_num : (2 : ℝ) ≠ 0))]
  rw [Real.log_zpow]

/-- Full-range outward enclosure for `Real.log` via exact dyadic reduction. -/
theorem log_full_outward_enclosure
    (format : RoundingFormat) (x y : ℚ) (k : ℤ) (order : ℕ)
    (order_pos : 0 < order)
    (split : x = y * (2 : ℚ) ^ k)
    (x_pos : 0 < x)
    (y_ge_one : 1 ≤ y) (y_le_two : y ≤ 2)
    (lo_y hi_y lo2 hi2 : ℚ)
    (lower_y :
      (lo_y : ℝ) ≤
        2 * ∑ i ∈ Finset.range order,
          ((((y - 1) / (y + 1) : ℚ) : ℝ) ^ (2 * i + 1)) /
            (2 * i + 1 : ℝ))
    (upper_y :
      2 * (∑ i ∈ Finset.range order,
          ((((y - 1) / (y + 1) : ℚ) : ℝ) ^ (2 * i + 1)) /
            (2 * i + 1 : ℝ)) +
        2 * ((((y - 1) / (y + 1) : ℚ) : ℝ) ^ (2 * order + 1)) /
          (1 - (((y - 1) / (y + 1) : ℚ) : ℝ) ^ 2) ≤ (hi_y : ℝ))
    (lower_2 :
      (lo2 : ℝ) ≤
        2 * ∑ i ∈ Finset.range order,
          ((((2 - 1) / (2 + 1) : ℚ) : ℝ) ^ (2 * i + 1)) /
            (2 * i + 1 : ℝ))
    (upper_2 :
      2 * (∑ i ∈ Finset.range order,
          ((((2 - 1) / (2 + 1) : ℚ) : ℝ) ^ (2 * i + 1)) /
            (2 * i + 1 : ℝ)) +
        2 * ((((2 - 1) / (2 + 1) : ℚ) : ℝ) ^ (2 * order + 1)) /
          (1 - ((((2 - 1) / (2 + 1) : ℚ) : ℝ)) ^ 2) ≤ (hi2 : ℝ))
    (lo hi : ℚ)
    (lo_in_range : inRange format lo)
    (hi_in_range : inRange format hi)
    (lo_le : (lo : ℝ) ≤ (lo_y : ℝ)
      + (k : ℝ) * (if 0 ≤ k then (lo2 : ℝ) else (hi2 : ℝ)))
    (hi_le : (hi_y : ℝ)
      + (k : ℝ) * (if 0 ≤ k then (hi2 : ℝ) else (lo2 : ℝ)) ≤ (hi : ℝ)) :
    ((roundDown format lo : ℚ) : ℝ) ≤ Real.log (x : ℝ) ∧
      Real.log (x : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by
  have y_pos : 0 < y := lt_of_lt_of_le zero_lt_one y_ge_one
  obtain ⟨logy_lo, logy_hi⟩ :=
    log_artanh_tail_rational_witness_enclosure y order order_pos
      y_ge_one y_le_two lo_y hi_y lower_y upper_y
  obtain ⟨log2_lo, log2_hi⟩ :=
    log_artanh_tail_rational_witness_enclosure (2 : ℚ) order order_pos
      (by norm_num) (by norm_num) lo2 hi2 lower_2 upper_2
  have hred := log_dyadic_reduction x y k x_pos y_pos split
  by_cases hk : (0 : ℤ) ≤ k
  · have hk_nn : (0 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
    rw [ite_eq_left hk] at lo_le hi_le
    have h1 : (k : ℝ) * (lo2 : ℝ) ≤ (k : ℝ) * Real.log 2 :=
      mul_le_mul_of_nonneg_left log2_lo hk_nn
    have h2 : (k : ℝ) * Real.log 2 ≤ (k : ℝ) * (hi2 : ℝ) :=
      mul_le_mul_of_nonneg_left log2_hi hk_nn
    have lo_le_log : (lo : ℝ) ≤ Real.log (x : ℝ) := by
      rw [hred]
      linarith [lo_le, logy_lo, h1]
    have log_le_hi : Real.log (x : ℝ) ≤ (hi : ℝ) := by
      rw [hred]
      linarith [hi_le, logy_hi, h2]
    have rlo : roundDown format lo ≤ lo := roundDown_le format lo_in_range
    have rhi : hi ≤ roundUp format hi := le_roundUp format hi_in_range
    constructor
    · have cast_lo : ((roundDown format lo : ℚ) : ℝ) ≤ (lo : ℝ) := by
        exact_mod_cast rlo
      exact cast_lo.trans lo_le_log
    · have cast_hi : (hi : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by
        exact_mod_cast rhi
      exact log_le_hi.trans cast_hi
  · have hk_neg : (k : ℝ) ≤ (0 : ℝ) := by
      have hlt : k < 0 := lt_of_not_ge hk
      exact_mod_cast le_of_lt hlt
    rw [ite_eq_right hk] at lo_le hi_le
    have h1 : (k : ℝ) * (hi2 : ℝ) ≤ (k : ℝ) * Real.log 2 :=
      mul_le_mul_of_nonpos_left log2_hi hk_neg
    have h2 : (k : ℝ) * Real.log 2 ≤ (k : ℝ) * (lo2 : ℝ) :=
      mul_le_mul_of_nonpos_left log2_lo hk_neg
    have lo_le_log : (lo : ℝ) ≤ Real.log (x : ℝ) := by
      rw [hred]
      linarith [lo_le, logy_lo, h1]
    have log_le_hi : Real.log (x : ℝ) ≤ (hi : ℝ) := by
      rw [hred]
      linarith [hi_le, logy_hi, h2]
    have rlo : roundDown format lo ≤ lo := roundDown_le format lo_in_range
    have rhi : hi ≤ roundUp format hi := le_roundUp format hi_in_range
    constructor
    · have cast_lo : ((roundDown format lo : ℚ) : ℝ) ≤ (lo : ℝ) := by
        exact_mod_cast rlo
      exact cast_lo.trans lo_le_log
    · have cast_hi : (hi : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by
        exact_mod_cast rhi
      exact log_le_hi.trans cast_hi

end Elementary

end IntvalpyKernel
