import kernel.KernelMathlib

/-!
C3-strict slice 1: period stripping for `Real.sin`/`Real.cos`.

For a rational argument `x` and an integer `n`, subtracting `n` full periods
`2 * π` leaves both sine and cosine unchanged (Mathlib's
`sin_sub_int_mul_two_pi` / `cos_sub_int_mul_two_pi`).  The period itself is
only known through rational bounds: fixed literals `twoPiLo ≤ 2 * π ≤
twoPiHi` proved from Mathlib's d20 estimates `pi_gt_d20` / `pi_lt_d20`.
With a rational period approximation `q` inside those bounds and an exact
rational reduced argument `r = x - n * q` of good quality (`|r| ≤ q / 2`),
the theorem additionally bounds the residual between the true reduced
argument `x - n * (2 * π)` and `r`, and the range of the true reduced
argument.  Every hypothesis is an exact rational or integer fact that the
Python checker recomputes; no floating point, no `fenv`, no libm, no
compiled sine/cosine and no global (beyond-period) reduction is claimed.
-/

namespace IntvalpyKernel

namespace Elementary

/-- Rational lower bound on `2 * π` (twice Mathlib's d20 lower bound). -/
def twoPiLo : ℚ := 628318530717958647692 / 100000000000000000000

/-- Rational upper bound on `2 * π` (twice Mathlib's d20 upper bound). -/
def twoPiHi : ℚ := 628318530717958647694 / 100000000000000000000

theorem twoPiLo_le_two_pi : (twoPiLo : ℝ) ≤ 2 * Real.pi := by
  have h := Real.pi_gt_d20
  have e : (twoPiLo : ℝ) = 2 * 3.14159265358979323846 := by
    unfold twoPiLo
    push_cast
    norm_num
  rw [e]
  linarith

theorem twoPiHi_ge_two_pi : 2 * Real.pi ≤ (twoPiHi : ℝ) := by
  have h := Real.pi_lt_d20
  have e : (twoPiHi : ℝ) = 2 * 3.14159265358979323847 := by
    unfold twoPiHi
    push_cast
    norm_num
  rw [e]
  linarith

/-- Stripping `n` full periods preserves sine and cosine, with a rational
    residual bound and a reduced-range bound. -/
theorem sin_cos_period_reduction
    (x q r : ℚ) (n : ℤ)
    (period_lo : twoPiLo ≤ q)
    (period_hi : q ≤ twoPiHi)
    (reduced : r = x - (n : ℚ) * q)
    (quality : |r| ≤ q / 2) :
    Real.sin (x : ℝ) = Real.sin ((x : ℝ) - (n : ℝ) * (2 * Real.pi)) ∧
    Real.cos (x : ℝ) = Real.cos ((x : ℝ) - (n : ℝ) * (2 * Real.pi)) ∧
    |((x : ℝ) - (n : ℝ) * (2 * Real.pi)) - (r : ℝ)|
      ≤ |(n : ℝ)| * ((twoPiHi - twoPiLo : ℚ) : ℝ) ∧
    |(x : ℝ) - (n : ℝ) * (2 * Real.pi)|
      ≤ (q : ℝ) / 2 + |(n : ℝ)| * ((twoPiHi - twoPiLo : ℚ) : ℝ) := by
  have hLo : (twoPiLo : ℝ) ≤ 2 * Real.pi := twoPiLo_le_two_pi
  have hHi : 2 * Real.pi ≤ (twoPiHi : ℝ) := twoPiHi_ge_two_pi
  have hqLo : (twoPiLo : ℝ) ≤ (q : ℝ) := by exact_mod_cast period_lo
  have hqHi : (q : ℝ) ≤ (twoPiHi : ℝ) := by exact_mod_cast period_hi
  have hr : (r : ℝ) = (x : ℝ) - (n : ℝ) * (q : ℝ) := by
    exact_mod_cast reduced
  have hcast : ((twoPiHi - twoPiLo : ℚ) : ℝ)
      = (twoPiHi : ℝ) - (twoPiLo : ℝ) := by simp
  have hSin := Real.sin_sub_int_mul_two_pi (x : ℝ) n
  have hCos := Real.cos_sub_int_mul_two_pi (x : ℝ) n
  have hq : |(q : ℝ) - 2 * Real.pi| ≤ (twoPiHi : ℝ) - (twoPiLo : ℝ) := by
    rw [abs_le]
    constructor <;> linarith
  have e : ((x : ℝ) - (n : ℝ) * (2 * Real.pi)) - (r : ℝ)
      = (n : ℝ) * ((q : ℝ) - 2 * Real.pi) := by
    rw [hr]
    ring
  have hresid : |((x : ℝ) - (n : ℝ) * (2 * Real.pi)) - (r : ℝ)|
      ≤ |(n : ℝ)| * ((twoPiHi - twoPiLo : ℚ) : ℝ) := by
    rw [e, abs_mul, hcast]
    exact mul_le_mul_of_nonneg_left hq (abs_nonneg _)
  have hqual : |(r : ℝ)| ≤ (q : ℝ) / 2 := by exact_mod_cast quality
  have e₂ : (x : ℝ) - (n : ℝ) * (2 * Real.pi)
      = (r : ℝ) + (((x : ℝ) - (n : ℝ) * (2 * Real.pi)) - (r : ℝ)) := by ring
  have hrange : |(x : ℝ) - (n : ℝ) * (2 * Real.pi)|
      ≤ (q : ℝ) / 2 + |(n : ℝ)| * ((twoPiHi - twoPiLo : ℚ) : ℝ) := by
    calc |(x : ℝ) - (n : ℝ) * (2 * Real.pi)|
        = |(r : ℝ) + (((x : ℝ) - (n : ℝ) * (2 * Real.pi)) - (r : ℝ))| := by
          rw [e₂]
      _ ≤ |(r : ℝ)| + |((x : ℝ) - (n : ℝ) * (2 * Real.pi)) - (r : ℝ)| :=
          abs_add _ _
      _ ≤ (q : ℝ) / 2 + |(n : ℝ)| * ((twoPiHi - twoPiLo : ℚ) : ℝ) :=
          add_le_add hqual hresid
  exact ⟨hSin.symm, hCos.symm, hresid, hrange⟩

end Elementary

end IntvalpyKernel
