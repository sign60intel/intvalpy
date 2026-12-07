import kernel.KernelMathlib
import kernel.OutwardRounding

namespace IntvalpyKernel

namespace Elementary

open RoundingFormat

/-- Tight monotone bracket on the reduced interval [1, 4]: split at 9/4. -/
theorem sqrt_tight_bracket (y : ℚ)
    (y_ge_one : 1 ≤ y) (y_le_four : y ≤ 4) :
    (if y ≤ (9 : ℚ) / 4 then (1 : ℝ) else (3 : ℝ) / 2) ≤
      Real.sqrt (y : ℝ) ∧
    Real.sqrt (y : ℝ) ≤
      (if y ≤ (9 : ℚ) / 4 then (3 : ℝ) / 2 else 2) := by
  by_cases h : y ≤ (9 : ℚ) / 4
  · -- y in [1, 9/4]: sqrt in [1, 3/2]
    have hsq : Real.sqrt ((9 : ℝ) / 4) = (3 : ℝ) / 2 := by
      rw [show (9 : ℝ) / 4 = ((3 : ℝ) / 2) ^ 2 by norm_num]
      exact Real.sqrt_sq (by norm_num : (0 : ℝ) ≤ (3 : ℝ) / 2)
    constructor
    · have heq : (if y ≤ (9 : ℚ) / 4 then (1 : ℝ) else (3 : ℝ) / 2) = 1 :=
        if_pos h
      rw [heq]
      exact (Real.one_le_sqrt).mpr (Rat.cast_strictMono.monotone y_ge_one)
    · have heq : (if y ≤ (9 : ℚ) / 4 then (3 : ℝ) / 2 else 2) = (3 : ℝ) / 2 :=
        if_pos h
      rw [heq]
      rw [← hsq]
      have hle : (y : ℝ) ≤ (9 : ℝ) / 4 := by
        have h4 : 4 * y ≤ 9 := by nlinarith [h]
        have cast : (4 : ℝ) * (y : ℝ) ≤ 9 := by exact_mod_cast h4
        linarith [cast]
      exact Real.sqrt_le_sqrt hle
  · -- y in [9/4, 4]: sqrt in [3/2, 2]
    have h' : (9 : ℚ) / 4 ≤ y := le_of_lt (not_le.mp h)
    have hsq : Real.sqrt ((9 : ℝ) / 4) = (3 : ℝ) / 2 := by
      rw [show (9 : ℝ) / 4 = ((3 : ℝ) / 2) ^ 2 by norm_num]
      exact Real.sqrt_sq (by norm_num : (0 : ℝ) ≤ (3 : ℝ) / 2)
    have h4r : Real.sqrt (4 : ℝ) = 2 := by
      rw [show (4 : ℝ) = (2 : ℝ) ^ 2 by norm_num]
      exact Real.sqrt_sq (by norm_num : (0 : ℝ) ≤ (2 : ℝ))
    constructor
    · have heq : (if y ≤ (9 : ℚ) / 4 then (1 : ℝ) else (3 : ℝ) / 2) = (3 : ℝ) / 2 :=
        if_neg h
      rw [heq]
      rw [← hsq]
      have hle : ((9 : ℝ) / 4) ≤ (y : ℝ) := by
        have h4 : 9 ≤ 4 * y := by nlinarith [h']
        have cast : 9 ≤ (4 : ℝ) * (y : ℝ) := by exact_mod_cast h4
        linarith [cast]
      exact Real.sqrt_le_sqrt hle
    · have heq : (if y ≤ (9 : ℚ) / 4 then (3 : ℝ) / 2 else 2) = 2 :=
        if_neg h
      rw [heq]
      rw [← h4r]
      exact Real.sqrt_le_sqrt (Rat.cast_strictMono.monotone y_le_four)

/-- Tight full outward enclosure for `Real.sqrt` on the reduced interval
    [1, 4]: compose the tight bracket with the bounded directed-rounding
    model. -/
theorem sqrt_tight_outward_enclosure
    (format : RoundingFormat) (y : ℚ)
    (y_ge_one : 1 ≤ y) (y_le_four : y ≤ 4)
    (lo hi : ℚ)
    (lo_in_range : inRange format lo) (hi_in_range : inRange format hi)
    (lo_le_lower : lo ≤ (if y ≤ (9 : ℚ) / 4 then (1 : ℚ) else (3 : ℚ) / 2))
    (upper_le_hi : (if y ≤ (9 : ℚ) / 4 then (3 : ℚ) / 2 else 2) ≤ hi) :
    ((roundDown format lo : ℚ) : ℝ) ≤ Real.sqrt (y : ℝ) ∧
      Real.sqrt (y : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by
  have hb := sqrt_tight_bracket y y_ge_one y_le_four
  have lo_le_sqrt : (lo : ℝ) ≤ Real.sqrt (y : ℝ) := by
    by_cases h : y ≤ (9 : ℚ) / 4
    · have hb1 : (1 : ℝ) ≤ Real.sqrt (y : ℝ) := by
        have := hb.1
        rw [if_pos h] at this
        exact this
      have hlo : lo ≤ (1 : ℚ) := by
        have := lo_le_lower
        rw [if_pos h] at this
        exact this
      have cast_lo : (lo : ℝ) ≤ 1 := by exact_mod_cast hlo
      exact cast_lo.trans hb1
    · have hb1 : (3 / 2 : ℝ) ≤ Real.sqrt (y : ℝ) := by
        have := hb.1
        rw [if_neg h] at this
        exact this
      have hlo : lo ≤ (3 : ℚ) / 2 := by
        have := lo_le_lower
        rw [if_neg h] at this
        exact this
      have cast_lo : (lo : ℝ) ≤ 3 / 2 := by
        have h4 : 2 * lo ≤ 3 := by nlinarith [hlo]
        have cast : (2 : ℝ) * (lo : ℝ) ≤ 3 := by exact_mod_cast h4
        linarith [cast]
      exact cast_lo.trans hb1
  have sqrt_le_hi : Real.sqrt (y : ℝ) ≤ (hi : ℝ) := by
    by_cases h : y ≤ (9 : ℚ) / 4
    · have hb2 : Real.sqrt (y : ℝ) ≤ (3 : ℝ) / 2 := by
        have := hb.2
        rw [if_pos h] at this
        exact this
      have hhi : (3 : ℚ) / 2 ≤ hi := by
        have := upper_le_hi
        rw [if_pos h] at this
        exact this
      have cast_hi : (3 / 2 : ℝ) ≤ (hi : ℝ) := by
        have h4 : 3 ≤ 2 * hi := by nlinarith [hhi]
        have cast : 3 ≤ (2 : ℝ) * (hi : ℝ) := by exact_mod_cast h4
        linarith [cast]
      exact hb2.trans cast_hi
    · have hb2 : Real.sqrt (y : ℝ) ≤ 2 := by
        have := hb.2
        rw [if_neg h] at this
        exact this
      have hhi : (2 : ℚ) ≤ hi := by
        have := upper_le_hi
        rw [if_neg h] at this
        exact this
      have cast_hi : (2 : ℝ) ≤ (hi : ℝ) := by exact_mod_cast hhi
      exact hb2.trans cast_hi
  have rlo : roundDown format lo ≤ lo := roundDown_le format lo_in_range
  have rhi : hi ≤ roundUp format hi := le_roundUp format hi_in_range
  constructor
  · have cast_lo : ((roundDown format lo : ℚ) : ℝ) ≤ (lo : ℝ) := by exact_mod_cast rlo
    exact cast_lo.trans lo_le_sqrt
  · have cast_hi : (hi : ℝ) ≤ ((roundUp format hi : ℚ) : ℝ) := by exact_mod_cast rhi
    exact sqrt_le_hi.trans cast_hi

end Elementary

end IntvalpyKernel
