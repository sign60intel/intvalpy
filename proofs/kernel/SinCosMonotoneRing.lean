import kernel.KernelMathlib
import kernel.SinCosPeriodReduction
import kernel.SinRationalWitness
import kernel.CosRationalWitness

/-!
C3-strict slice 5: tight monotone ring for `Real.sin`/`Real.cos`.

Slices 3 and 4 enclosed the primary argument `s` with the alternating-tail
witnesses inside the unit ball `|s| ≤ 1` and with the coarse global frame
`-1 ≤ sin/cos ≤ 1` outside it.  This slice tightens the outer ring
`1 < |s| ≤ π/2`: on the monotone branch `[1, π/2]` sine increases from
`sin 1` to `1` and cosine decreases from `cos 1` to `0`, so the coarse
`±1` frame is replaced by the rational brackets
`[sin1_lo, 1]` and `[0, cos1_hi]`, where `sin1_lo`/`cos1_hi` are the
alternating-tail witnesses at `1` (already accepted in the unit ball).
The negative branch goes through `-s` with `Real.sin_neg`/`Real.cos_neg`.
The rational half-period bound `piHalfLo = twoPiLo / 4` satisfies
`piHalfLo ≤ π/2`, so every hypothesis stays an exact rational fact the
Python checker recomputes.  No floating point, no `fenv`, no libm and no
compiled sine/cosine is claimed.
-/

namespace IntvalpyKernel

namespace Elementary

/-- Rational lower bound on `π / 2` (a quarter of the d20 `2π` lower bound). -/
def piHalfLo : ℚ := twoPiLo / 4

/-- The rational quarter-period lower bound lies below the real `π / 2`. -/
theorem piHalfLo_le_pi_div_two : (piHalfLo : ℝ) ≤ Real.pi / 2 := by
  have h := twoPiLo_le_two_pi
  unfold piHalfLo
  push_cast
  linarith

/-- Tight monotone ring enclosure: on `1 ≤ |s| ≤ π/2` the sine/cosine
    brackets come from monotonicity and the rational witnesses at `1`. -/
theorem sin_cos_monotone_ring_enclosure
    (s : ℚ) (order : ℕ) (order_pos : 0 < order)
    (sin1_lo sin1_hi cos1_lo cos1_hi : ℚ)
    (sin1_lower :
      (sin1_lo : ℝ) ≤
        (((∑ m ∈ Finset.range order,
            (-1 : ℚ) ^ m * |(1 : ℚ)| ^ (2 * m + 1) /
              ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
          - ((|(1 : ℚ)| ^ (2 * order + 1) /
              ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ))
    (sin1_upper :
      (((∑ m ∈ Finset.range order,
            (-1 : ℚ) ^ m * |(1 : ℚ)| ^ (2 * m + 1) /
              ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
          + ((|(1 : ℚ)| ^ (2 * order + 1) /
              ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ) ≤ (sin1_hi : ℝ))
    (cos1_lower :
      (cos1_lo : ℝ) ≤
        (((∑ m ∈ Finset.range order,
            (-1 : ℚ) ^ m * (1 : ℚ) ^ (2 * m) /
              ((2 * m).factorial : ℚ)) : ℚ) : ℝ)
          - (((1 : ℚ) ^ (2 * order) /
              ((2 * order).factorial : ℚ) : ℚ) : ℝ))
    (cos1_upper :
      (((∑ m ∈ Finset.range order,
            (-1 : ℚ) ^ m * (1 : ℚ) ^ (2 * m) /
              ((2 * m).factorial : ℚ)) : ℚ) : ℝ)
          + (((1 : ℚ) ^ (2 * order) /
              ((2 * order).factorial : ℚ) : ℚ) : ℝ) ≤ (cos1_hi : ℝ))
    (s_ring : 1 ≤ |s|)
    (s_hi : |s| ≤ piHalfLo) :
    (if (0 : ℚ) ≤ s then (sin1_lo : ℝ) else -1) ≤ Real.sin (s : ℝ) ∧
      Real.sin (s : ℝ) ≤ (if (0 : ℚ) ≤ s then 1 else -(sin1_lo : ℝ)) ∧
      (0 : ℝ) ≤ Real.cos (s : ℝ) ∧
      Real.cos (s : ℝ) ≤ (cos1_hi : ℝ) := by
  -- The rational half-period bound is below the real π / 2.
  have hs_abs : |(s : ℝ)| ≤ (piHalfLo : ℝ) := by exact_mod_cast s_hi
  have hs_ring : (1 : ℝ) ≤ |(s : ℝ)| := by exact_mod_cast s_ring
  have hs_pi : |(s : ℝ)| ≤ Real.pi / 2 :=
    hs_abs.trans piHalfLo_le_pi_div_two
  -- Witness brackets at the endpoint `1` (already accepted in the unit ball).
  have sin1_lower' :
      (sin1_lo : ℝ) ≤
        if (0 : ℚ) ≤ 1 then
          (((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * |(1 : ℚ)| ^ (2 * m + 1) /
                ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
            - ((|(1 : ℚ)| ^ (2 * order + 1) /
                ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ)
        else
          -((((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * |(1 : ℚ)| ^ (2 * m + 1) /
                ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
            + ((|(1 : ℚ)| ^ (2 * order + 1) /
                ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ)) := by
    rw [ite_eq_left (by norm_num : (0 : ℚ) ≤ 1)]
    exact sin1_lower
  have sin1_upper' :
      (if (0 : ℚ) ≤ 1 then
          (((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * |(1 : ℚ)| ^ (2 * m + 1) /
                ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
            + ((|(1 : ℚ)| ^ (2 * order + 1) /
                ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ)
        else
          -((((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * |(1 : ℚ)| ^ (2 * m + 1) /
                ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
            - ((|(1 : ℚ)| ^ (2 * order + 1) /
                ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ))) ≤ (sin1_hi : ℝ) := by
    rw [ite_eq_left (by norm_num : (0 : ℚ) ≤ 1)]
    exact sin1_upper
  obtain ⟨hsin1_lo, hsin1_hi⟩ :=
    sin_rational_witness_enclosure (1 : ℚ) order order_pos
      (by norm_num : |(1 : ℚ)| ≤ 1) sin1_lo sin1_hi
      sin1_lower' sin1_upper'
  obtain ⟨hcos1_lo, hcos1_hi⟩ :=
    cos_rational_witness_enclosure (1 : ℚ) order order_pos
      (by norm_num : (0 : ℚ) ≤ 1) (by norm_num : (1 : ℚ) ≤ 1)
      cos1_lo cos1_hi cos1_lower cos1_upper
  by_cases hsign : (0 : ℚ) ≤ s
  · -- s ≥ 0: sine increases from sin 1 to 1, cosine decreases from cos 1 to 0.
    have hs_nonneg : (0 : ℝ) ≤ (s : ℝ) := by exact_mod_cast hsign
    have habs_eq : |(s : ℝ)| = (s : ℝ) := abs_of_nonneg hs_nonneg
    have hs_ge1 : (1 : ℝ) ≤ (s : ℝ) := by
      rw [← habs_eq]
      exact hs_ring
    have hs_le_pi2 : (s : ℝ) ≤ Real.pi / 2 := by
      rw [← habs_eq]
      exact hs_pi
    simp only [ite_eq_left hsign]
    refine ⟨?_, ?_, ?_, ?_⟩
    · exact hsin1_lo.trans
        (Real.sin_le_sin_of_le_of_le_pi_div_two
          (by linarith [Real.pi_pos]) hs_le_pi2 hs_ge1)
    · exact Real.sin_le_one _
    · exact Real.cos_nonneg_of_mem_Icc
        ⟨by linarith [Real.pi_pos], hs_le_pi2⟩
    · exact (Real.cos_le_cos_of_nonneg_of_le_pi
        (by norm_num : (0 : ℝ) ≤ 1)
        (by linarith [hs_le_pi2, Real.pi_pos]) hs_ge1).trans hcos1_hi
  · -- s < 0: reduce to the positive argument -s.
    have hs_neg : (s : ℝ) < 0 := by
      exact_mod_cast (lt_of_not_ge hsign)
    have hs_nonpos : (s : ℝ) ≤ 0 := le_of_lt hs_neg
    have habs_eq : |(s : ℝ)| = -(s : ℝ) := abs_of_nonpos hs_nonpos
    have ht_ge1 : (1 : ℝ) ≤ -(s : ℝ) := by
      rw [← habs_eq]
      exact hs_ring
    have ht_le_pi2 : -(s : ℝ) ≤ Real.pi / 2 := by
      rw [← habs_eq]
      exact hs_pi
    have hsin_neg : Real.sin (s : ℝ) = -Real.sin (-(s : ℝ)) := by
      rw [Real.sin_neg]
      ring
    have hcos_neg : Real.cos (s : ℝ) = Real.cos (-(s : ℝ)) := by
      rw [Real.cos_neg]
    simp only [ite_eq_right hsign]
    refine ⟨?_, ?_, ?_, ?_⟩
    · rw [hsin_neg]
      have hle : Real.sin (-(s : ℝ)) ≤ 1 := Real.sin_le_one _
      linarith
    · rw [hsin_neg]
      have hge : (sin1_lo : ℝ) ≤ Real.sin (-(s : ℝ)) :=
        hsin1_lo.trans
          (Real.sin_le_sin_of_le_of_le_pi_div_two
            (by linarith [Real.pi_pos]) ht_le_pi2 ht_ge1)
      linarith
    · rw [hcos_neg]
      exact Real.cos_nonneg_of_mem_Icc
        ⟨by linarith [Real.pi_pos], ht_le_pi2⟩
    · rw [hcos_neg]
      exact (Real.cos_le_cos_of_nonneg_of_le_pi
        (by norm_num : (0 : ℝ) ≤ 1)
        (by linarith [ht_le_pi2, Real.pi_pos]) ht_ge1).trans hcos1_hi

end Elementary

end IntvalpyKernel
