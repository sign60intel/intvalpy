import kernel.KernelMathlib
import kernel.SinCosPeriodReduction

/-!
C3-strict slice 2: symmetry reduction of sin/cos to `[-π/2, π/2]`.

For a rational argument `r` already stripped to `|r| ≤ q / 2` (slice 1
output range) and a case selector `k ∈ {0, 1, 2}`, the exact real
identities `sin_pi_sub`, `cos_pi_sub`, `sin_sub_pi`, `cos_sub_pi` move the
argument into the primary interval: identity for `k = 0`, reflection
`q / 2 - r` (standing in for `π - r`) for `k = 1`, reflection `q / 2 + r`
(standing in for `π + r`) for `k = 2`, with signs `+1 / +1`, `+1 / -1`,
`-1 / -1`.  The rational `q / 2` approximates the real `π` within the fixed
d20 half-width `symmDelta`; Lipschitz bounds (`abs_sin_sub_sin_le`,
`abs_cos_sub_cos_le`) turn that into explicit error terms `ds`, `dc`.
Every hypothesis is an exact rational or natural-number fact that the
Python checker recomputes; no floating point, no `fenv`, no libm, no
compiled sine/cosine and no global beyond-period reduction is claimed.
-/

namespace IntvalpyKernel

namespace Elementary

/-- Half the d20 residual width: the `π - q / 2` approximation error. -/
def symmDelta : ℚ := (twoPiHi - twoPiLo) / 2

/-- Stripping symmetries preserves sin/cos up to an explicit rational
    error, and lands in the primary interval. -/
theorem sin_cos_symmetry_reduction
    (r s q : ℚ) (k : ℕ)
    (period_lo : twoPiLo ≤ q)
    (period_hi : q ≤ twoPiHi)
    (k_le : k ≤ 2)
    (case_eq : s
      = (if k = 0 then r else if k = 1 then q / 2 - r else q / 2 + r))
    (quality : (k = 0 → |r| ≤ q / 4)
      ∧ (k = 1 → q / 4 < r ∧ r ≤ q / 2)
      ∧ (k = 2 → -q / 2 ≤ r ∧ r < -q / 4)) :
    ∃ ds dc : ℝ, |ds| ≤ ((symmDelta : ℚ) : ℝ)
      ∧ |dc| ≤ ((symmDelta : ℚ) : ℝ) ∧
      Real.sin (r : ℝ)
        = (if k = 0 then 1 else if k = 1 then 1 else -1)
          * (Real.sin (s : ℝ) + ds) ∧
      Real.cos (r : ℝ)
        = (if k = 0 then 1 else -1) * (Real.cos (s : ℝ) + dc) ∧
      |(s : ℝ)| ≤ (q : ℝ) / 4 := by
  have hLo : (twoPiLo : ℝ) ≤ 2 * Real.pi := twoPiLo_le_two_pi
  have hHi : 2 * Real.pi ≤ (twoPiHi : ℝ) := twoPiHi_ge_two_pi
  have hqLo : (twoPiLo : ℝ) ≤ (q : ℝ) := by exact_mod_cast period_lo
  have hqHi : (q : ℝ) ≤ (twoPiHi : ℝ) := by exact_mod_cast period_hi
  have hqpos : (0 : ℝ) < (q : ℝ) := by
    have h0 : (0 : ℝ) < (twoPiLo : ℝ) := by
      unfold twoPiLo
      push_cast
      norm_num
    linarith [hqLo]
  have hcast : ((twoPiHi - twoPiLo : ℚ) : ℝ)
      = (twoPiHi : ℝ) - (twoPiLo : ℝ) := by simp
  have hD : |Real.pi - (q : ℝ) / 2| ≤ ((symmDelta : ℚ) : ℝ) := by
    have hhalf : ((symmDelta : ℚ) : ℝ)
        = ((twoPiHi : ℝ) - (twoPiLo : ℝ)) / 2 := by
      unfold symmDelta
      push_cast
      ring
    rw [hhalf, abs_le]
    constructor <;> linarith
  have hD' : |(q : ℝ) / 2 - Real.pi| ≤ ((symmDelta : ℚ) : ℝ) := by
    rw [abs_sub_comm]
    exact hD
  have hDnn : (0 : ℝ) ≤ ((symmDelta : ℚ) : ℝ) := by
    have hle : twoPiLo ≤ twoPiHi := le_trans period_lo period_hi
    have hnn : (0 : ℚ) ≤ symmDelta := by
      unfold symmDelta
      linarith
    exact_mod_cast hnn
  have h3 : k = 0 ∨ k = 1 ∨ k = 2 := by omega
  obtain rfl | rfl | rfl := h3
  · -- k = 0: identity branch.
    simp at case_eq
    have hqr : |r| ≤ q / 4 := quality.1 rfl
    have hs : (s : ℝ) = (r : ℝ) := by exact_mod_cast case_eq
    show ∃ ds dc : ℝ, |ds| ≤ ((symmDelta : ℚ) : ℝ)
      ∧ |dc| ≤ ((symmDelta : ℚ) : ℝ)
      ∧ Real.sin (r : ℝ) = 1 * (Real.sin (s : ℝ) + ds)
      ∧ Real.cos (r : ℝ) = 1 * (Real.cos (s : ℝ) + dc)
      ∧ |(s : ℝ)| ≤ (q : ℝ) / 4
    refine ⟨(0 : ℝ), (0 : ℝ), ?_, ?_, ?_, ?_, ?_⟩
    · rw [abs_zero]
      exact hDnn
    · rw [abs_zero]
      exact hDnn
    · rw [hs]
      ring
    · rw [hs]
      ring
    · rw [hs]
      exact_mod_cast hqr
  · -- k = 1: reflection s = q / 2 - r stands in for π - r.
    simp at case_eq
    have hq1 := quality.2.1 rfl
    have hs : (s : ℝ) = (q : ℝ) / 2 - (r : ℝ) := by
      exact_mod_cast case_eq
    have hq1lo : (q : ℝ) / 4 < (r : ℝ) := by exact_mod_cast hq1.1
    have hq1hi : (r : ℝ) ≤ (q : ℝ) / 2 := by exact_mod_cast hq1.2
    have e1 : Real.sin (r : ℝ) = Real.sin (Real.pi - (r : ℝ)) :=
      (Real.sin_pi_sub _).symm
    have e2 : Real.cos (r : ℝ) = -Real.cos (Real.pi - (r : ℝ)) := by
      rw [Real.cos_pi_sub]
      ring
    show ∃ ds dc : ℝ, |ds| ≤ ((symmDelta : ℚ) : ℝ)
      ∧ |dc| ≤ ((symmDelta : ℚ) : ℝ)
      ∧ Real.sin (r : ℝ) = 1 * (Real.sin (s : ℝ) + ds)
      ∧ Real.cos (r : ℝ) = -1 * (Real.cos (s : ℝ) + dc)
      ∧ |(s : ℝ)| ≤ (q : ℝ) / 4
    refine ⟨Real.sin ↑r - Real.sin ↑s,
      (-(Real.cos ↑r) - Real.cos ↑s), ?_, ?_, ?_, ?_, ?_⟩
    · have hds : Real.sin ↑r - Real.sin ↑s
          = Real.sin (Real.pi - ↑r) - Real.sin ↑s := by rw [e1]
      rw [hds]
      calc |Real.sin (Real.pi - ↑r) - Real.sin ↑s|
          ≤ |(Real.pi - ↑r) - ↑s| := Real.abs_sin_sub_sin_le _ _
        _ = |Real.pi - (q : ℝ) / 2| := by
            rw [hs]
            congr 1
            ring
        _ ≤ _ := hD
    · have hdc : -(Real.cos ↑r) - Real.cos ↑s
          = Real.cos (Real.pi - ↑r) - Real.cos ↑s := by rw [e2]; ring
      rw [hdc]
      calc |Real.cos (Real.pi - ↑r) - Real.cos ↑s|
          ≤ |(Real.pi - ↑r) - ↑s| := Real.abs_cos_sub_cos_le _ _
        _ = |Real.pi - (q : ℝ) / 2| := by
            rw [hs]
            congr 1
            ring
        _ ≤ _ := hD
    · ring
    · ring
    · rw [hs, abs_le]
      constructor <;> linarith
  · -- k = 2: reflection s = q / 2 + r stands in for π + r.
    simp at case_eq
    have hq2 := quality.2.2 rfl
    have hs : (s : ℝ) = (q : ℝ) / 2 + (r : ℝ) := by
      exact_mod_cast case_eq
    have hq2lo : -(q : ℝ) / 2 ≤ (r : ℝ) := by exact_mod_cast hq2.1
    have hq2hi : (r : ℝ) < -(q : ℝ) / 4 := by exact_mod_cast hq2.2
    have e3 : Real.sin (↑s - Real.pi) = -Real.sin ↑s := Real.sin_sub_pi _
    have e4 : Real.cos (↑s - Real.pi) = -Real.cos ↑s := Real.cos_sub_pi _
    show ∃ ds dc : ℝ, |ds| ≤ ((symmDelta : ℚ) : ℝ)
      ∧ |dc| ≤ ((symmDelta : ℚ) : ℝ)
      ∧ Real.sin (r : ℝ) = -1 * (Real.sin (s : ℝ) + ds)
      ∧ Real.cos (r : ℝ) = -1 * (Real.cos (s : ℝ) + dc)
      ∧ |(s : ℝ)| ≤ (q : ℝ) / 4
    refine ⟨-Real.sin ↑r - Real.sin ↑s,
      -Real.cos ↑r - Real.cos ↑s, ?_, ?_, ?_, ?_, ?_⟩
    · have hds : -Real.sin ↑r - Real.sin ↑s
          = Real.sin (↑s - Real.pi) - Real.sin ↑r := by rw [e3]; ring
      rw [hds]
      calc |Real.sin (↑s - Real.pi) - Real.sin ↑r|
          ≤ |(↑s - Real.pi) - ↑r| := Real.abs_sin_sub_sin_le _ _
        _ = |(q : ℝ) / 2 - Real.pi| := by
            rw [hs]
            congr 1
            ring
        _ ≤ _ := hD'
    · have hdc : -Real.cos ↑r - Real.cos ↑s
          = Real.cos (↑s - Real.pi) - Real.cos ↑r := by rw [e4]; ring
      rw [hdc]
      calc |Real.cos (↑s - Real.pi) - Real.cos ↑r|
          ≤ |(↑s - Real.pi) - ↑r| := Real.abs_cos_sub_cos_le _ _
        _ = |(q : ℝ) / 2 - Real.pi| := by
            rw [hs]
            congr 1
            ring
        _ ≤ _ := hD'
    · ring
    · ring
    · rw [hs, abs_le]
      constructor <;> linarith

end Elementary

end IntvalpyKernel
