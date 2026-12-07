import kernel.KernelMathlib
import kernel.OutwardRounding
import kernel.SqrtFullOutwardEnclosure
import kernel.SqrtTightEnclosure

/-!
C3-strict slice 11: tight full-range outward enclosure for `Real.sqrt`.

Slice 9 covers the full range via exact scaling `x = y * 4^k` with
`1 ≤ y ≤ 4` but with arbitrary square-bracket witnesses.  Slice 10
proves the tight bracket on `[1, 4]` split at `9/4`.  This slice
composes them: `sqrt x = 2^k * sqrt y` (slice 9 scaling) with the tight
branch bounds `[1, 3/2]` / `[3/2, 2]` (slice 10), carried to `sqrt x`
by monotonicity of `t ↦ 2^k * t` and composed with the bounded
directed-rounding model exactly like slice 9.  Every hypothesis stays
an exact rational fact that the Python checker recomputes.  No floating
point, no `fenv`, no libm and no compiled square root is claimed.
-/

namespace IntvalpyKernel

namespace Elementary

open RoundingFormat

/-- Tight full-range outward enclosure for `Real.sqrt` on `1 ≤ x` via
    exact scaling and the tight branch bracket. -/
theorem sqrt_tight_full_outward_enclosure
    (format : RoundingFormat) (x y : ℚ) (k : ℕ)
    (split : x = y * (4 : ℚ) ^ k)
    (y_nonneg : 0 ≤ y)
    (y_ge_one : 1 ≤ y) (y_le_four : y ≤ 4)
    (lo hi : ℚ)
    (lo_in_range : inRange format lo)
    (hi_in_range : inRange format hi)
    (lo_le : lo ≤ (2 : ℚ) ^ k * (if y ≤ (9 : ℚ) / 4 then (1 : ℚ) else (3 : ℚ) / 2))
    (hi_le : (2 : ℚ) ^ k * (if y ≤ (9 : ℚ) / 4 then (3 : ℚ) / 2 else 2) ≤ hi) :
    ((roundDown format lo : ℚ) : ℝ) ≤ Real.sqrt (x : ℝ) ∧
      Real.sqrt (x : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by
  obtain ⟨sqrt_lo, sqrt_hi⟩ :=
    sqrt_tight_bracket y y_ge_one y_le_four
  have hred := sqrt_scaling_reduction x y k y_nonneg split
  have hk_nn : (0 : ℝ) ≤ ((2 : ℝ) ^ k) := by positivity
  have h2k_nn : (0 : ℚ) ≤ (2 : ℚ) ^ k := by positivity
  have lo_le_sqrt : (lo : ℝ) ≤ Real.sqrt (x : ℝ) := by
    rw [hred]
    by_cases h : y ≤ (9 : ℚ) / 4
    · have hb1 : (1 : ℝ) ≤ Real.sqrt (y : ℝ) := by
        have := sqrt_lo
        rw [if_pos h] at this
        exact this
      have hlo : lo ≤ (2 : ℚ) ^ k * 1 := by
        have := lo_le
        rw [if_pos h] at this
        exact this
      have hle : (lo : ℝ) ≤ ((2 : ℝ) ^ k) * 1 := by exact_mod_cast hlo
      exact hle.trans (mul_le_mul_of_nonneg_left hb1 hk_nn)
    · have hb1 : (3 / 2 : ℝ) ≤ Real.sqrt (y : ℝ) := by
        have := sqrt_lo
        rw [if_neg h] at this
        exact this
      have hlo : lo ≤ (2 : ℚ) ^ k * ((3 : ℚ) / 2) := by
        have := lo_le
        rw [if_neg h] at this
        exact this
      have hle : (lo : ℝ) ≤ ((2 : ℝ) ^ k) * (3 / 2) := by
        have h4 : 2 * lo ≤ ((2 : ℚ) ^ k) * 3 := by nlinarith [hlo, h2k_nn]
        have cast : (2 : ℝ) * (lo : ℝ) ≤ ((2 : ℝ) ^ k) * 3 := by
          exact_mod_cast h4
        linarith [cast]
      exact hle.trans (mul_le_mul_of_nonneg_left hb1 hk_nn)
  have sqrt_le_hi : Real.sqrt (x : ℝ) ≤ (hi : ℝ) := by
    rw [hred]
    by_cases h : y ≤ (9 : ℚ) / 4
    · have hb2 : Real.sqrt (y : ℝ) ≤ (3 : ℝ) / 2 := by
        have := sqrt_hi
        rw [if_pos h] at this
        exact this
      have hhi : (2 : ℚ) ^ k * ((3 : ℚ) / 2) ≤ hi := by
        have := hi_le
        rw [if_pos h] at this
        exact this
      have hle : ((2 : ℝ) ^ k) * (3 / 2) ≤ (hi : ℝ) := by
        have h4 : ((2 : ℚ) ^ k) * 3 ≤ 2 * hi := by nlinarith [hhi, h2k_nn]
        have cast : ((2 : ℝ) ^ k) * 3 ≤ 2 * (hi : ℝ) := by
          exact_mod_cast h4
        linarith [cast]
      exact (mul_le_mul_of_nonneg_left hb2 hk_nn).trans hle
    · have hb2 : Real.sqrt (y : ℝ) ≤ 2 := by
        have := sqrt_hi
        rw [if_neg h] at this
        exact this
      have hhi : (2 : ℚ) ^ k * 2 ≤ hi := by
        have := hi_le
        rw [if_neg h] at this
        exact this
      have hle : ((2 : ℝ) ^ k) * 2 ≤ (hi : ℝ) := by exact_mod_cast hhi
      exact (mul_le_mul_of_nonneg_left hb2 hk_nn).trans hle
  have rlo : roundDown format lo ≤ lo := roundDown_le format lo_in_range
  have rhi : hi ≤ roundUp format hi := le_roundUp format hi_in_range
  constructor
  · have cast_lo : ((roundDown format lo : ℚ) : ℝ) ≤ (lo : ℝ) := by exact_mod_cast rlo
    exact cast_lo.trans lo_le_sqrt
  · have cast_hi : (hi : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by exact_mod_cast rhi
    exact sqrt_le_hi.trans cast_hi

end Elementary

end IntvalpyKernel
