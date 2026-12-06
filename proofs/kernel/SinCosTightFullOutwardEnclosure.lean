import kernel.KernelMathlib
import kernel.OutwardRounding
import kernel.SinRationalWitness
import kernel.CosRationalWitness
import kernel.SinCosPeriodReduction
import kernel.SinCosSymmetryReduction
import kernel.SinCosMonotoneRing

/-!
C3-strict slice 6: tight full outward enclosure for `Real.sin`/`Real.cos`.

Slice 4 closed the full strict-C3 chain but kept the coarse `-1 <= sin/cos <= 1`
frame on the outer ring `|s| > 1`.  Slice 5 proved the tight monotone ring
`1 <= |s| <= pi/2` with the rational endpoint-1 witnesses.  This slice
composes the ring into the full enclosure: the period approximation is
tightened to `q <= twoPiLo` (so the symmetry reduction lands in
`|s| <= q/4 <= piHalfLo`), and the outer branch uses the monotone brackets
`[sin1_lo, 1]`, `[0, cos1_hi]` (flipped by the symmetry sign) instead of the
coarse `+-1` frame.  Every hypothesis stays an exact rational or integer fact
that the Python checker recomputes.  No floating point, no `fenv`, no libm,
no compiled sine/cosine and no global beyond-period reduction is claimed.
-/

namespace IntvalpyKernel

namespace Elementary

open RoundingFormat

/-- Tight full strict-C3 enclosure: period stripping, symmetry reduction,
    the primary series bracket or the monotone ring, the transfer error and
    outward rounding, for every rational argument. -/
theorem sin_cos_tight_full_outward_enclosure
    (x q r s : ℚ) (n : ℤ) (k order : ℕ)
    (order_pos : 0 < order)
    (format : RoundingFormat)
    (period_lo : twoPiLo ≤ q)
    (period_hi : q ≤ twoPiLo)
    (red_eq : r = x - (n : ℚ) * q)
    (red_qual : |r| ≤ q / 2)
    (k_le : k ≤ 2)
    (case_eq : s
      = (if k = 0 then r else if k = 1 then q / 2 - r else q / 2 + r))
    (symm_qual : (k = 0 → |r| ≤ q / 4)
      ∧ (k = 1 → q / 4 < r ∧ r ≤ q / 2)
      ∧ (k = 2 → -q / 2 ≤ r ∧ r < -q / 4))
    (sin1_lo sin1_hi cos1_lo cos1_hi : ℚ)
    (sin1_lower :
      (sin1_lo : ℝ) ≤
        (((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |(1 : ℚ)| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ) - (((|(1 : ℚ)| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ)) : ℚ) : ℝ))
    (sin1_upper :
      (((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |(1 : ℚ)| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ) + (((|(1 : ℚ)| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ)) : ℚ) : ℝ) ≤ (sin1_hi : ℝ))
    (cos1_lower :
      (cos1_lo : ℝ) ≤
        (((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * (1 : ℚ) ^ (2 * m) / ((2 * m).factorial : ℚ)) : ℚ) : ℝ) - ((((1 : ℚ) ^ (2 * order) / ((2 * order).factorial : ℚ)) : ℚ) : ℝ))
    (cos1_upper :
      (((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * (1 : ℚ) ^ (2 * m) / ((2 * m).factorial : ℚ)) : ℚ) : ℝ) + ((((1 : ℚ) ^ (2 * order) / ((2 * order).factorial : ℚ)) : ℚ) : ℝ) ≤ (cos1_hi : ℝ))
    (sin_lo sin_hi cos_lo cos_hi : ℚ)
    (sin_lower :
      (sin_lo : ℝ) ≤ if |(s : ℚ)| ≤ 1 then
        (if (0 : ℚ) ≤ s then
          (if k = 2 then -((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) + (|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ))) : ℚ) : ℝ) - (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ))) else ((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) - (|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ))) : ℚ) : ℝ) - (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ))))
        else
          (if k = 2 then ((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) - (|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ))) : ℚ) : ℝ) - (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ))) else (((-((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) + (|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ)))) : ℚ) : ℝ) - (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ)))))
      else (if k = 2 then (-1 : ℝ) else if (0 : ℚ) ≤ s then (sin1_lo : ℝ) else -1) - (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ))))
    (sin_upper :
      (if |(s : ℚ)| ≤ 1 then
        (if (0 : ℚ) ≤ s then
          (if k = 2 then -((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) - (|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ))) : ℚ) : ℝ) + (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ))) else ((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) + (|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ))) : ℚ) : ℝ) + (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ))))
        else
          (if k = 2 then ((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) + (|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ))) : ℚ) : ℝ) + (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ))) else (((-((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) - (|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ)))) : ℚ) : ℝ) + (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ)))))
      else (if k = 2 then (-(sin1_lo : ℝ)) else if (0 : ℚ) ≤ s then (1 : ℝ) else -(sin1_lo : ℝ)) + (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ)))) ≤ (sin_hi : ℝ))
    (cos_lower :
      (cos_lo : ℝ) ≤ if |(s : ℚ)| ≤ 1 then
        (if (0 : ℚ) ≤ s then
          (if k = 0 then ((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * s ^ (2 * m) / ((2 * m).factorial : ℚ)) - (s ^ (2 * order) / ((2 * order).factorial : ℚ))) : ℚ) : ℝ) - (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ))) else -((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * s ^ (2 * m) / ((2 * m).factorial : ℚ)) + (s ^ (2 * order) / ((2 * order).factorial : ℚ))) : ℚ) : ℝ) - (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ))))
        else
          (if k = 0 then ((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * (-s) ^ (2 * m) / ((2 * m).factorial : ℚ)) - ((-s) ^ (2 * order) / ((2 * order).factorial : ℚ))) : ℚ) : ℝ) - (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ))) else -((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * (-s) ^ (2 * m) / ((2 * m).factorial : ℚ)) + ((-s) ^ (2 * order) / ((2 * order).factorial : ℚ))) : ℚ) : ℝ) - (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ)))))
      else (if k = 0 then (0 : ℝ) else -(cos1_hi : ℝ)) - (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ))))
    (cos_upper :
      (if |(s : ℚ)| ≤ 1 then
        (if (0 : ℚ) ≤ s then
          (if k = 0 then ((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * s ^ (2 * m) / ((2 * m).factorial : ℚ)) + (s ^ (2 * order) / ((2 * order).factorial : ℚ))) : ℚ) : ℝ) + (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ))) else -((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * s ^ (2 * m) / ((2 * m).factorial : ℚ)) - (s ^ (2 * order) / ((2 * order).factorial : ℚ))) : ℚ) : ℝ) + (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ))))
        else
          (if k = 0 then ((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * (-s) ^ (2 * m) / ((2 * m).factorial : ℚ)) + ((-s) ^ (2 * order) / ((2 * order).factorial : ℚ))) : ℚ) : ℝ) + (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ))) else -((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * (-s) ^ (2 * m) / ((2 * m).factorial : ℚ)) - ((-s) ^ (2 * order) / ((2 * order).factorial : ℚ))) : ℚ) : ℝ) + (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ)))))
      else (if k = 0 then (cos1_hi : ℝ) else (0 : ℝ)) + (((symmDelta : ℚ) : ℝ) + |(n : ℝ)| * (((twoPiHi - twoPiLo : ℚ) : ℝ)))) ≤ (cos_hi : ℝ))
    (sin_lo_range : inRange format sin_lo)
    (sin_hi_range : inRange format sin_hi)
    (cos_lo_range : inRange format cos_lo)
    (cos_hi_range : inRange format cos_hi) :
    ((roundDown format sin_lo : ℚ) : ℝ) ≤ Real.sin (x : ℝ) ∧
      Real.sin (x : ℝ) ≤ ((roundUp format sin_hi : ℚ) : ℝ) ∧
      ((roundDown format cos_lo : ℚ) : ℝ) ≤ Real.cos (x : ℝ) ∧
      Real.cos (x : ℝ) ≤ ((roundUp format cos_hi : ℚ) : ℝ) := by
  -- Tighten `q <= twoPiHi` so slices 1 and 2 still apply.
  have period_hi' : q ≤ twoPiHi := by
    have h : twoPiLo ≤ twoPiHi := by
      unfold twoPiLo twoPiHi
      norm_num
    exact le_trans period_hi h
  -- Transfer identities from slices 1 and 2.
  obtain ⟨hsin_id, hcos_id, hresid, -⟩ :=
    sin_cos_period_reduction x q r n
      period_lo period_hi' red_eq red_qual
  obtain ⟨ds, dc, hds, hdc, hsin2, hcos2, hsq⟩ :=
    sin_cos_symmetry_reduction r s q k
      period_lo period_hi' k_le case_eq symm_qual
  -- The symmetry output range, sharpened by `q <= twoPiLo`.
  have hsq_q : |s| ≤ q / 4 := by
    exact_mod_cast hsq
  have hs_hi : |s| ≤ piHalfLo := by
    have hq4 : q / 4 ≤ piHalfLo := by
      unfold piHalfLo
      linarith [period_hi]
    exact hsq_q.trans hq4
  -- The transfer error is nonnegative.
  have hHI : twoPiLo ≤ twoPiHi := le_trans period_lo period_hi'
  have hHIr : (twoPiLo : ℝ) ≤ (twoPiHi : ℝ) := by exact_mod_cast hHI
  have hDnn : (0 : ℝ) ≤ ((twoPiHi - twoPiLo : ℚ) : ℝ) := by
    have h : (0 : ℚ) ≤ twoPiHi - twoPiLo := by linarith
    exact_mod_cast h
  have hEnn : (0 : ℝ) ≤ ((symmDelta : ℚ) : ℝ)
      + |(n : ℝ)| * ((twoPiHi - twoPiLo : ℚ) : ℝ) := by
    have hsnn : (0 : ℝ) ≤ ((symmDelta : ℚ) : ℝ) := by
      unfold symmDelta
      push_cast
      linarith [hHIr]
    exact add_nonneg hsnn (mul_nonneg (abs_nonneg _) hDnn)
  -- One-step Lipschitz bounds for the period-stripping residual.
  have e1s : |Real.sin ↑x - Real.sin ↑r|
      ≤ |(n : ℝ)| * ((twoPiHi - twoPiLo : ℚ) : ℝ) := by
    rw [hsin_id]
    exact (Real.abs_sin_sub_sin_le _ _).trans hresid
  have e1c : |Real.cos ↑x - Real.cos ↑r|
      ≤ |(n : ℝ)| * ((twoPiHi - twoPiLo : ℚ) : ℝ) := by
    rw [hcos_id]
    exact (Real.abs_cos_sub_cos_le _ _).trans hresid
  have hkk : k = 0 ∨ k = 1 ∨ k = 2 := by omega
  have hdsL := (abs_le.mp hds).1
  have hdsU := (abs_le.mp hds).2
  have hdcL := (abs_le.mp hdc).1
  have hdcU := (abs_le.mp hdc).2
  have e1sL := (abs_le.mp e1s).1
  have e1sU := (abs_le.mp e1s).2
  have e1cL := (abs_le.mp e1c).1
  have e1cU := (abs_le.mp e1c).2
  have hmain : (sin_lo : ℝ) ≤ Real.sin (x : ℝ)
      ∧ Real.sin (x : ℝ) ≤ (sin_hi : ℝ)
      ∧ (cos_lo : ℝ) ≤ Real.cos (x : ℝ)
      ∧ Real.cos (x : ℝ) ≤ (cos_hi : ℝ) := by
    by_cases hball : |(s : ℚ)| ≤ 1
    · -- Inside the unit ball: exact alternating-tail witnesses.
      rw [ite_eq_left hball] at sin_lower sin_upper cos_lower cos_upper
      by_cases hsign : (0 : ℚ) ≤ s
      · -- s ≥ 0: positive sine argument, cosine on s.
        rw [ite_eq_left hsign] at sin_lower sin_upper cos_lower cos_upper
        have hs1 : (s : ℚ) ≤ 1 := (abs_le.mp hball).2
        have wsl : ((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) - (|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ))) : ℚ) : ℝ) ≤
            if (0 : ℚ) ≤ s then (((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ) - (((|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ)) : ℚ) : ℝ)
            else -((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ) + (((|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ)) : ℚ) : ℝ)) := by
          rw [ite_eq_left hsign]
          exact_mod_cast le_rfl
        have wsh : (if (0 : ℚ) ≤ s then (((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ) + (((|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ)) : ℚ) : ℝ)
            else -((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ) - (((|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ)) : ℚ) : ℝ))) ≤ ((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) + (|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ))) : ℚ) : ℝ) := by
          rw [ite_eq_left hsign]
          exact_mod_cast le_rfl
        have wcl : ((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * s ^ (2 * m) / ((2 * m).factorial : ℚ)) - (s ^ (2 * order) / ((2 * order).factorial : ℚ))) : ℚ) : ℝ) ≤ (((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * s ^ (2 * m) / ((2 * m).factorial : ℚ)) : ℚ) : ℝ) - (((s ^ (2 * order) / ((2 * order).factorial : ℚ)) : ℚ) : ℝ) := by
          exact_mod_cast le_rfl
        have wch : (((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * s ^ (2 * m) / ((2 * m).factorial : ℚ)) : ℚ) : ℝ) + (((s ^ (2 * order) / ((2 * order).factorial : ℚ)) : ℚ) : ℝ) ≤ ((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * s ^ (2 * m) / ((2 * m).factorial : ℚ)) + (s ^ (2 * order) / ((2 * order).factorial : ℚ))) : ℚ) : ℝ) := by
          exact_mod_cast le_rfl
        obtain ⟨hSA, hSB⟩ :=
          sin_rational_witness_enclosure s order order_pos hball
            ((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) - (|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ))) ((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) + (|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ))) wsl wsh
        obtain ⟨hCA, hCB⟩ :=
          cos_rational_witness_enclosure s order order_pos hsign hs1
            ((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * s ^ (2 * m) / ((2 * m).factorial : ℚ)) - (s ^ (2 * order) / ((2 * order).factorial : ℚ))) ((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * s ^ (2 * m) / ((2 * m).factorial : ℚ)) + (s ^ (2 * order) / ((2 * order).factorial : ℚ))) wcl wch
        obtain rfl | rfl | rfl := hkk
        · -- k = 0: sine +1, cosine +1.
          rw [ite_eq_right (show ¬(0 : ℕ) = 2 from by decide)] at sin_lower sin_upper
          rw [ite_eq_left (show (0 : ℕ) = 0 from rfl)] at cos_lower cos_upper
          norm_num at hsin2 hcos2
          refine ⟨?_, ?_, ?_, ?_⟩
          · linarith [sin_lower, hSA, hdsL, e1sL, hsin2]
          · linarith [sin_upper, hSB, hdsU, e1sU, hsin2]
          · linarith [cos_lower, hCA, hdcL, e1cL, hcos2]
          · linarith [cos_upper, hCB, hdcU, e1cU, hcos2]
        · -- k = 1: sine +1, cosine -1.
          rw [ite_eq_right (show ¬(1 : ℕ) = 2 from by decide)] at sin_lower sin_upper
          rw [ite_eq_right (show ¬(1 : ℕ) = 0 from by decide)] at cos_lower cos_upper
          norm_num at hsin2 hcos2
          refine ⟨?_, ?_, ?_, ?_⟩
          · linarith [sin_lower, hSA, hdsL, e1sL, hsin2]
          · linarith [sin_upper, hSB, hdsU, e1sU, hsin2]
          · linarith [cos_lower, hCB, hdcU, e1cL, hcos2]
          · linarith [cos_upper, hCA, hdcL, e1cU, hcos2]
        · -- k = 2: sine -1, cosine -1.
          rw [ite_eq_left (show (2 : ℕ) = 2 from rfl)] at sin_lower sin_upper
          rw [ite_eq_right (show ¬(2 : ℕ) = 0 from by decide)] at cos_lower cos_upper
          norm_num at hsin2 hcos2
          refine ⟨?_, ?_, ?_, ?_⟩
          · linarith [sin_lower, hSB, hdsU, e1sL, hsin2]
          · linarith [sin_upper, hSA, hdsL, e1sU, hsin2]
          · linarith [cos_lower, hCB, hdcU, e1cL, hcos2]
          · linarith [cos_upper, hCA, hdcL, e1cU, hcos2]
      · -- s < 0: k must be 0; cosine goes through the nonnegative -s.
        rw [ite_eq_right hsign] at sin_lower sin_upper cos_lower cos_upper
        have hneg_nn : (0 : ℚ) ≤ -s := by linarith
        have hneg_le : -s ≤ 1 := by
          have habs := (abs_le.mp hball).1
          linarith
        have hball_neg : |(-s : ℚ)| ≤ 1 := by
          rw [abs_neg]
          exact hball
        have wsl : (((-((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) + (|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ)))) : ℚ) : ℝ) ≤
            if (0 : ℚ) ≤ s then (((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ) - (((|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ)) : ℚ) : ℝ)
            else -((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ) + (((|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ)) : ℚ) : ℝ)) := by
          rw [ite_eq_right hsign]
          exact_mod_cast le_rfl
        have wsh : (if (0 : ℚ) ≤ s then (((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ) + (((|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ)) : ℚ) : ℝ)
            else -((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ) - (((|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ)) : ℚ) : ℝ))) ≤ (((-((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) - (|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ)))) : ℚ) : ℝ) := by
          rw [ite_eq_right hsign]
          exact_mod_cast le_rfl
        have wcl : ((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * (-s) ^ (2 * m) / ((2 * m).factorial : ℚ)) - ((-s) ^ (2 * order) / ((2 * order).factorial : ℚ))) : ℚ) : ℝ) ≤ (((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * (-s) ^ (2 * m) / ((2 * m).factorial : ℚ)) : ℚ) : ℝ) - ((((-s) ^ (2 * order) / ((2 * order).factorial : ℚ)) : ℚ) : ℝ) := by
          exact_mod_cast le_rfl
        have wch : (((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * (-s) ^ (2 * m) / ((2 * m).factorial : ℚ)) : ℚ) : ℝ) + ((((-s) ^ (2 * order) / ((2 * order).factorial : ℚ)) : ℚ) : ℝ) ≤ ((((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * (-s) ^ (2 * m) / ((2 * m).factorial : ℚ)) + ((-s) ^ (2 * order) / ((2 * order).factorial : ℚ))) : ℚ) : ℝ) := by
          exact_mod_cast le_rfl
        obtain ⟨hSA, hSB⟩ :=
          sin_rational_witness_enclosure s order order_pos hball
            (-((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) + (|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ)))) (-((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * |s| ^ (2 * m + 1) / ((2 * m + 1).factorial : ℚ)) - (|s| ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ)))) wsl wsh
        obtain ⟨hCA, hCB⟩ :=
          cos_rational_witness_enclosure (-s) order order_pos hneg_nn hneg_le
            ((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * (-s) ^ (2 * m) / ((2 * m).factorial : ℚ)) - ((-s) ^ (2 * order) / ((2 * order).factorial : ℚ))) ((∑ m ∈ Finset.range order, (-1 : ℚ) ^ m * (-s) ^ (2 * m) / ((2 * m).factorial : ℚ)) + ((-s) ^ (2 * order) / ((2 * order).factorial : ℚ))) wcl wch
        have hcast_neg : ((-s : ℚ) : ℝ) = -(s : ℝ) := by push_cast; ring
        rw [hcast_neg, Real.cos_neg] at hCA hCB
        obtain rfl | rfl | rfl := hkk
        · -- k = 0: sine +1 on the negative argument, cosine +1.
          rw [ite_eq_right (show ¬(0 : ℕ) = 2 from by decide)] at sin_lower sin_upper
          rw [ite_eq_left (show (0 : ℕ) = 0 from rfl)] at cos_lower cos_upper
          norm_num at hsin2 hcos2
          refine ⟨?_, ?_, ?_, ?_⟩
          · linarith [sin_lower, hSA, hdsL, e1sL, hsin2]
          · linarith [sin_upper, hSB, hdsU, e1sU, hsin2]
          · linarith [cos_lower, hCA, hdcL, e1cL, hcos2]
          · linarith [cos_upper, hCB, hdcU, e1cU, hcos2]
        · -- k = 1 contradicts s < 0.
          simp at case_eq
          have hq1 := symm_qual.2.1 rfl
          have hsnn : (0 : ℚ) ≤ s := by rw [case_eq]; linarith [hq1.2]
          exact absurd hsnn hsign
        · -- k = 2 contradicts s < 0.
          simp at case_eq
          have hq2 := symm_qual.2.2 rfl
          have hsnn : (0 : ℚ) ≤ s := by rw [case_eq]; linarith [hq2.1]
          exact absurd hsnn hsign
    · -- Outside the unit ball: tight monotone ring on `1 < |s| <= piHalfLo`.
      rw [ite_eq_right hball] at sin_lower sin_upper cos_lower cos_upper
      have hs_ring : (1 : ℚ) ≤ |s| := by
        have hgt : (1 : ℚ) < |s| := lt_of_not_ge hball
        linarith
      obtain ⟨hring_sl, hring_su, hring_cl, hring_cu⟩ :=
        sin_cos_monotone_ring_enclosure s order order_pos
          sin1_lo sin1_hi cos1_lo cos1_hi
          sin1_lower sin1_upper cos1_lower cos1_upper hs_ring hs_hi
      obtain rfl | rfl | rfl := hkk
      · -- k = 0
        rw [ite_eq_right (show ¬(0 : ℕ) = 2 from by decide)] at sin_lower sin_upper
        rw [ite_eq_left (show (0 : ℕ) = 0 from rfl)] at cos_lower cos_upper
        norm_num at hsin2 hcos2
        by_cases hsign : (0 : ℚ) ≤ s
        · simp only [ite_eq_left hsign] at sin_lower sin_upper hring_sl hring_su
          refine ⟨?_, ?_, ?_, ?_⟩
          · linarith [sin_lower, hring_sl, hdsL, e1sL, hsin2]
          · linarith [sin_upper, hring_su, hdsU, e1sU, hsin2]
          · linarith [cos_lower, hring_cl, hdcL, e1cL, hcos2]
          · linarith [cos_upper, hring_cu, hdcU, e1cU, hcos2]
        · simp only [ite_eq_right hsign] at sin_lower sin_upper hring_sl hring_su
          refine ⟨?_, ?_, ?_, ?_⟩
          · linarith [sin_lower, hring_sl, hdsL, e1sL, hsin2]
          · linarith [sin_upper, hring_su, hdsU, e1sU, hsin2]
          · linarith [cos_lower, hring_cl, hdcL, e1cL, hcos2]
          · linarith [cos_upper, hring_cu, hdcU, e1cU, hcos2]
      · -- k = 1
        rw [ite_eq_right (show ¬(1 : ℕ) = 2 from by decide)] at sin_lower sin_upper
        rw [ite_eq_right (show ¬(1 : ℕ) = 0 from by decide)] at cos_lower cos_upper
        norm_num at hsin2 hcos2
        by_cases hsign : (0 : ℚ) ≤ s
        · simp only [ite_eq_left hsign] at sin_lower sin_upper hring_sl hring_su
          refine ⟨?_, ?_, ?_, ?_⟩
          · linarith [sin_lower, hring_sl, hdsL, e1sL, hsin2]
          · linarith [sin_upper, hring_su, hdsU, e1sU, hsin2]
          · linarith [cos_lower, hring_cu, hdcU, e1cL, hcos2]
          · linarith [cos_upper, hring_cl, hdcL, e1cU, hcos2]
        · simp only [ite_eq_right hsign] at sin_lower sin_upper hring_sl hring_su
          refine ⟨?_, ?_, ?_, ?_⟩
          · linarith [sin_lower, hring_sl, hdsL, e1sL, hsin2]
          · linarith [sin_upper, hring_su, hdsU, e1sU, hsin2]
          · linarith [cos_lower, hring_cu, hdcU, e1cL, hcos2]
          · linarith [cos_upper, hring_cl, hdcL, e1cU, hcos2]
      · -- k = 2: symmetry forces `0 <= s`, so the ring is on the `[sin1_lo, 1]` side.
        rw [ite_eq_left (show (2 : ℕ) = 2 from rfl)] at sin_lower sin_upper
        rw [ite_eq_right (show ¬(2 : ℕ) = 0 from by decide)] at cos_lower cos_upper
        norm_num at hsin2 hcos2
        have hs_nonneg : (0 : ℚ) ≤ s := by
          simp at case_eq
          have hq2 := symm_qual.2.2 rfl
          rw [case_eq]
          linarith [hq2.1]
        simp only [ite_eq_left hs_nonneg] at hring_sl hring_su
        refine ⟨?_, ?_, ?_, ?_⟩
        · linarith [sin_lower, hring_su, hdsU, e1sL, hsin2]
        · linarith [sin_upper, hring_sl, hdsL, e1sU, hsin2]
        · linarith [cos_lower, hring_cu, hdcU, e1cL, hcos2]
        · linarith [cos_upper, hring_cl, hdcL, e1cU, hcos2]
  have rlo_s : ((roundDown format sin_lo : ℚ) : ℝ) ≤ (sin_lo : ℝ) := by
    exact_mod_cast roundDown_le format sin_lo_range
  have rhi_s : (sin_hi : ℝ) ≤ ((roundUp format sin_hi : ℚ) : ℝ) := by
    exact_mod_cast le_roundUp format sin_hi_range
  have rlo_c : ((roundDown format cos_lo : ℚ) : ℝ) ≤ (cos_lo : ℝ) := by
    exact_mod_cast roundDown_le format cos_lo_range
  have rhi_c : (cos_hi : ℝ) ≤ ((roundUp format cos_hi : ℚ) : ℝ) := by
    exact_mod_cast le_roundUp format cos_hi_range
  exact ⟨rlo_s.trans hmain.1,
    hmain.2.1.trans rhi_s,
    rlo_c.trans hmain.2.2.1,
    hmain.2.2.2.trans rhi_c⟩

end Elementary

end IntvalpyKernel
