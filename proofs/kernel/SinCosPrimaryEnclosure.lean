import kernel.KernelMathlib
import kernel.SinRationalWitness
import kernel.CosRationalWitness

/-!
C3-strict slice 3: primary-interval enclosure for `Real.sin`/`Real.cos`.

For a rational argument `s`, an exact order `n`, and rational endpoints,
the theorem encloses `Real.sin s` and `Real.cos s`.  Inside the unit ball
(`|s| ≤ 1`) it composes the accepted alternating-tail witnesses
`sin_rational_witness_enclosure` / `cos_rational_witness_enclosure`
(the negative-cosine case goes through the nonnegative argument `-s`
with `Real.cos_neg`); outside the unit ball it falls back to the coarse
global frame `-1 ≤ sin/cos ≤ 1` (`Real.neg_one_le_sin`,
`Real.sin_le_one`, `Real.neg_one_le_cos`, `Real.cos_le_one`), which is
sound but loose — tightening the outer ring via monotonicity is explicit
future work, not claimed here.  Every hypothesis is an exact rational or
natural-number fact that the Python checker recomputes; no floating
point, no `fenv`, no libm, no compiled sine/cosine and no global
beyond-period reduction is claimed.
-/

namespace IntvalpyKernel

namespace Elementary

/-- A rational bracket on the primary interval encloses sine and cosine:
    alternating tails inside the unit ball, the coarse `±1` frame outside. -/
theorem sin_cos_primary_enclosure
    (s : ℚ) (order : ℕ) (order_pos : 0 < order)
    (sin_lo sin_hi cos_lo cos_hi : ℚ)
    (sin_lower :
      (sin_lo : ℝ) ≤
        if |(s : ℚ)| ≤ 1 then
          if 0 ≤ s then
            (((∑ m ∈ Finset.range order,
                (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) /
                  ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
              - ((|s| ^ (2 * order + 1) /
                  ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ)
          else
            -((((∑ m ∈ Finset.range order,
                (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) /
                  ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
              + ((|s| ^ (2 * order + 1) /
                  ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ))
        else -1)
    (sin_upper :
      (if |(s : ℚ)| ≤ 1 then
        if 0 ≤ s then
          (((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) /
                ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
            + ((|s| ^ (2 * order + 1) /
                ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ)
        else
          -((((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) /
                ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
            - ((|s| ^ (2 * order + 1) /
                ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ))
      else 1) ≤ (sin_hi : ℝ))
    (cos_lower :
      (cos_lo : ℝ) ≤
        if |(s : ℚ)| ≤ 1 then
          if 0 ≤ s then
            (((∑ m ∈ Finset.range order,
                (-1 : ℚ) ^ m * s ^ (2 * m) / ((2 * m).factorial : ℚ)) : ℚ) : ℝ)
              - ((s ^ (2 * order) / ((2 * order).factorial : ℚ) : ℚ) : ℝ)
          else
            (((∑ m ∈ Finset.range order,
                (-1 : ℚ) ^ m * (-s) ^ (2 * m) / ((2 * m).factorial : ℚ)) : ℚ) : ℝ)
              - (((-s) ^ (2 * order) / ((2 * order).factorial : ℚ) : ℚ) : ℝ)
        else -1)
    (cos_upper :
      (if |(s : ℚ)| ≤ 1 then
        if 0 ≤ s then
          (((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * s ^ (2 * m) / ((2 * m).factorial : ℚ)) : ℚ) : ℝ)
            + ((s ^ (2 * order) / ((2 * order).factorial : ℚ) : ℚ) : ℝ)
        else
          (((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * (-s) ^ (2 * m) / ((2 * m).factorial : ℚ)) : ℚ) : ℝ)
            + (((-s) ^ (2 * order) / ((2 * order).factorial : ℚ) : ℚ) : ℝ)
      else 1) ≤ (cos_hi : ℝ)) :
    (sin_lo : ℝ) ≤ Real.sin (s : ℝ) ∧
      Real.sin (s : ℝ) ≤ (sin_hi : ℝ) ∧
      (cos_lo : ℝ) ≤ Real.cos (s : ℝ) ∧
      Real.cos (s : ℝ) ≤ (cos_hi : ℝ) := by
  by_cases hball : |(s : ℚ)| ≤ 1
  · -- Inside the unit ball: compose the alternating-tail witnesses.
    rw [ite_eq_left hball] at sin_lower sin_upper cos_lower cos_upper
    by_cases hsign : (0 : ℚ) ≤ s
    · have hs1 : (s : ℚ) ≤ 1 := (abs_le.mp hball).2
      rw [ite_eq_left hsign] at cos_lower cos_upper
      obtain ⟨sl, su⟩ :=
        sin_rational_witness_enclosure s order order_pos hball
          sin_lo sin_hi sin_lower sin_upper
      obtain ⟨cl, cu⟩ :=
        cos_rational_witness_enclosure s order order_pos hsign hs1
          cos_lo cos_hi cos_lower cos_upper
      exact ⟨sl, su, cl, cu⟩
    · have hneg : (s : ℚ) < 0 := lt_of_not_ge hsign
      have hneg_nn : (0 : ℚ) ≤ -s := by linarith
      have hneg_le : -s ≤ 1 := by
        have habs := (abs_le.mp hball).1
        linarith
      rw [ite_eq_right hsign] at cos_lower cos_upper
      obtain ⟨sl, su⟩ :=
        sin_rational_witness_enclosure s order order_pos hball
          sin_lo sin_hi sin_lower sin_upper
      obtain ⟨cl, cu⟩ :=
        cos_rational_witness_enclosure (-s) order order_pos hneg_nn
          hneg_le cos_lo cos_hi cos_lower cos_upper
      have hneg_cast : ((-s : ℚ) : ℝ) = -((s : ℝ)) := by push_cast; ring
      rw [hneg_cast, Real.cos_neg] at cl cu
      exact ⟨sl, su, cl, cu⟩
  · -- Outside the unit ball: the coarse global ±1 frame.
    rw [ite_eq_right hball] at sin_lower sin_upper cos_lower cos_upper
    exact ⟨sin_lower.trans (Real.neg_one_le_sin _),
      (Real.sin_le_one _).trans sin_upper,
      cos_lower.trans (Real.neg_one_le_cos _),
      (Real.cos_le_one _).trans cos_upper⟩

end Elementary

end IntvalpyKernel
