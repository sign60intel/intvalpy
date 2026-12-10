import kernel.KernelMathlib
import kernel.LogFullOutwardEnclosure
import Mathlib.Analysis.Complex.ExponentialBounds

/-!
C3-strict slice 15: tight full-range outward enclosure for `Real.log`.

Slice 8 reduces an arbitrary positive rational argument exactly to
`[1, 2]` via `x = y * 2^k`, but the reduced witnesses `lo_y/hi_y` and
`lo2/hi2` are supplied. This slice replaces them by fixed rational
branch brackets:

```text
y ∈ [1, 3/2] : [0, 1/2]
y ∈ [3/2, 2] : [3/10, 7/10]
log 2 ∈ [693/1000, 7/10]
```

The upper bound `log (3/2) ≤ 1/2` comes from `Real.log_le_sub_one_of_pos`;
the lower bound `log (3/2) ≥ 3/10` comes from `Real.le_log_iff_exp_le`
with `Real.exp_one_lt_three` and `Real.log_two_lt_d9`. Combined with the
accepted dyadic reduction, the computed endpoints are rounded outward
directly, so no witness bracket is supplied by the certificate.

This covers only exact rational positive arguments reduced to `[1, 2]`.
It does not claim a compiled logarithm, libm conformance, a general
libm-style argument reduction, IEEE-754 rounding modes, `fenv`,
overflow/underflow, NaN/Infinity, LLVM/Cython or global series-remainder
generality.
-/

namespace IntvalpyKernel

namespace Elementary

open RoundingFormat

/-- Lower rational branch bound for `log` on the reduced interval. -/
def logTightLow (y : ℚ) : ℚ :=
  if y ≤ (3 / 2 : ℚ) then 0 else 3 / 10

/-- Upper rational branch bound for `log` on the reduced interval. -/
def logTightHigh (y : ℚ) : ℚ :=
  if y ≤ (3 / 2 : ℚ) then 1 / 2 else 7 / 10

/-- Fixed rational bounds for `log 2`. -/
def logTightLow2 : ℚ := 693 / 1000
def logTightHigh2 : ℚ := 7 / 10

/-- `log 2` lies strictly between `693/1000` and `7/10`. -/
theorem log_two_tight_bounds :
    (693 / 1000 : ℝ) < Real.log 2 ∧ Real.log 2 < 7 / 10 := by
  constructor
  · have h := Real.log_two_gt_d9
    norm_num at h ⊢
    linarith [h]
  · have h := Real.log_two_lt_d9
    norm_num at h ⊢
    linarith [h]

/-- `log (3/2)` lies strictly between `3/10` and `1/2`. -/
theorem log_three_halves_bounds :
    (3 / 10 : ℝ) < Real.log (3 / 2) ∧ Real.log (3 / 2) < 1 / 2 := by
  constructor
  · -- lower: log 3 >= 1, and log 3 = log 2 + log (3/2)
    have hlog3 : (1 : ℝ) ≤ Real.log 3 := by
      have hexp : Real.exp 1 ≤ 3 := le_of_lt Real.exp_one_lt_three
      exact (Real.le_log_iff_exp_le (by norm_num : (0 : ℝ) < 3)).mpr hexp
    have hmul : Real.log 3 = Real.log 2 + Real.log (3 / 2) := by
      have hpos2 : (0 : ℝ) < 2 := by norm_num
      have hpos32 : (0 : ℝ) < 3 / 2 := by norm_num
      have h3 : (3 : ℝ) = 2 * (3 / 2) := by norm_num
      conv_lhs => rw [h3]
      rw [Real.log_mul (ne_of_gt hpos2) (ne_of_gt hpos32)]
    have hlog2lt : Real.log 2 < 7 / 10 := by
      have h := Real.log_two_lt_d9
      norm_num at h ⊢
      linarith [h]
    rw [hmul] at hlog3
    linarith [hlog2lt]
  · have hpos : (0 : ℝ) < 3 / 2 := by norm_num
    have h := Real.log_lt_sub_one_of_pos hpos (by norm_num)
    norm_num at h ⊢
    linarith [h]

/-- Fixed rational branch bracket for `log` on the reduced interval. -/
theorem log_tight_bracket (y : ℚ) (y_ge_one : 1 ≤ y) (y_le_two : y ≤ 2) :
    (logTightLow y : ℝ) ≤ Real.log (y : ℝ) ∧
      Real.log (y : ℝ) ≤ (logTightHigh y : ℝ) := by
  have hyl : (1 : ℝ) ≤ (y : ℝ) := by
    have h : ((1 : ℚ) : ℝ) ≤ ((y : ℚ) : ℝ) := by exact_mod_cast y_ge_one
    norm_num at h
    exact h
  have hyh : (y : ℝ) ≤ 2 := by
    have h : ((y : ℚ) : ℝ) ≤ ((2 : ℚ) : ℝ) := by exact_mod_cast y_le_two
    norm_num at h
    exact h
  by_cases h : y ≤ (3 / 2 : ℚ)
  · have hbracket : (y : ℝ) ≤ (3 / 2 : ℝ) := by
      have hh : ((y : ℚ) : ℝ) ≤ ((3 / 2 : ℚ) : ℝ) := by exact_mod_cast h
      norm_num at hh
      linarith
    have hmono1 : Real.log 1 ≤ Real.log (y : ℝ) :=
      Real.log_le_log (by norm_num) hyl
    have hmono2 : Real.log (y : ℝ) ≤ Real.log (3 / 2 : ℝ) :=
      Real.log_le_log (by linarith [hyh]) hbracket
    unfold logTightLow logTightHigh
    rw [ite_eq_left h, ite_eq_left h]
    norm_num
    have hlog1 : Real.log 1 = 0 := Real.log_one
    constructor <;> linarith [hmono1, hmono2, hlog1, log_three_halves_bounds.1, log_three_halves_bounds.2]
  · have hbracket : (3 / 2 : ℝ) ≤ (y : ℝ) := by
      have hh : ((3 / 2 : ℚ) : ℝ) ≤ ((y : ℚ) : ℝ) := by
        exact_mod_cast (le_of_lt (lt_of_not_ge h))
      norm_num at hh
      linarith
    have hmono1 : Real.log (3 / 2 : ℝ) ≤ Real.log (y : ℝ) :=
      Real.log_le_log (by linarith [hyl]) hbracket
    have hmono2 : Real.log (y : ℝ) ≤ Real.log 2 :=
      Real.log_le_log (by linarith [hyh]) hyh
    unfold logTightLow logTightHigh
    rw [ite_eq_right h, ite_eq_right h]
    norm_num
    constructor <;> linarith [hmono1, hmono2, log_three_halves_bounds.1, log_two_tight_bounds.2]

/-- The lower branch bound is nonnegative. -/
theorem logTightLow_nonneg (y : ℚ) : (0 : ℚ) ≤ logTightLow y := by
  unfold logTightLow
  split_ifs <;> norm_num

/-- The upper branch bound is nonnegative. -/
theorem logTightHigh_nonneg (y : ℚ) : (0 : ℚ) ≤ logTightHigh y := by
  unfold logTightHigh
  split_ifs <;> norm_num

/-- Combined lower endpoint for the dyadic reduction. -/
def logTightLowCombined (y : ℚ) (k : ℤ) : ℚ :=
  logTightLow y + k * (if (0 : ℤ) ≤ k then logTightLow2 else logTightHigh2)

/-- Combined upper endpoint for the dyadic reduction. -/
def logTightHighCombined (y : ℚ) (k : ℤ) : ℚ :=
  logTightHigh y + k * (if (0 : ℤ) ≤ k then logTightHigh2 else logTightLow2)

/-- Tight full-range outward enclosure for `Real.log` with computed rational
endpoints rounded directly. -/
theorem log_tight_full_outward_enclosure
    (format : RoundingFormat) (x y : ℚ) (k : ℤ)
    (split : x = y * (2 : ℚ) ^ k)
    (x_pos : 0 < x)
    (y_ge_one : 1 ≤ y) (y_le_two : y ≤ 2)
    (low_in_range : inRange format (logTightLowCombined y k))
    (high_in_range : inRange format (logTightHighCombined y k)) :
    roundDown format (logTightLowCombined y k) ≤ Real.log (x : ℝ) ∧
      Real.log (x : ℝ) ≤
        roundUp format (logTightHighCombined y k) := by
  have hred := log_dyadic_reduction x y k x_pos (by linarith [y_ge_one]) split
  have hb := log_tight_bracket y y_ge_one y_le_two
  have hlog2l : (logTightLow2 : ℝ) < Real.log 2 := by
    have h := log_two_tight_bounds.1
    norm_num [logTightLow2] at h ⊢
    exact h
  have hlog2h : Real.log 2 < (logTightHigh2 : ℝ) := by
    have h := log_two_tight_bounds.2
    norm_num [logTightHigh2] at h ⊢
    exact h
  have hlow_combined_le :
      (logTightLowCombined y k : ℝ) ≤
        Real.log (y : ℝ) + (k : ℝ) * Real.log 2 := by
    unfold logTightLowCombined
    by_cases hk : (0 : ℤ) ≤ k
    · simp [hk]
      have hmul : (k : ℝ) * (logTightLow2 : ℝ) ≤ (k : ℝ) * Real.log 2 := by
        apply mul_le_mul_of_nonneg_left hlog2l.le
        exact_mod_cast hk
      linarith [hb.1, hmul]
    · simp [hk]
      have hmul : (k : ℝ) * (logTightHigh2 : ℝ) ≤ (k : ℝ) * Real.log 2 := by
        apply mul_le_mul_of_nonpos_left hlog2h.le
        have hk' : (k : ℝ) ≤ 0 := by
          have h : (k : ℤ) < 0 := lt_of_not_ge hk
          exact_mod_cast (le_of_lt h)
        exact hk'
      linarith [hb.1, hmul]
  have hhigh_combined_le :
      Real.log (y : ℝ) + (k : ℝ) * Real.log 2 ≤
        (logTightHighCombined y k : ℝ) := by
    unfold logTightHighCombined
    by_cases hk : (0 : ℤ) ≤ k
    · simp [hk]
      have hmul : (k : ℝ) * Real.log 2 ≤ (k : ℝ) * (logTightHigh2 : ℝ) := by
        apply mul_le_mul_of_nonneg_left hlog2h.le
        exact_mod_cast hk
      linarith [hb.2, hmul]
    · simp [hk]
      have hmul : (k : ℝ) * Real.log 2 ≤ (k : ℝ) * (logTightLow2 : ℝ) := by
        apply mul_le_mul_of_nonpos_left hlog2l.le
        have hk' : (k : ℝ) ≤ 0 := by
          have h : (k : ℤ) < 0 := lt_of_not_ge hk
          exact_mod_cast (le_of_lt h)
        exact hk'
      linarith [hb.2, hmul]
  have hcast_low :
      ((logTightLowCombined y k : ℚ) : ℝ) =
        (logTightLowCombined y k : ℝ) := rfl
  have hcast_high :
      ((logTightHighCombined y k : ℚ) : ℝ) =
        (logTightHighCombined y k : ℝ) := rfl
  have hlo : ((logTightLowCombined y k : ℚ) : ℝ) ≤ Real.log (x : ℝ) := by
    rw [hcast_low, hred]
    exact hlow_combined_le
  have hhi : Real.log (x : ℝ) ≤ ((logTightHighCombined y k : ℚ) : ℝ) := by
    rw [hcast_high, hred]
    exact hhigh_combined_le
  have hrd :
      ((roundDown format (logTightLowCombined y k) : ℚ) : ℝ) ≤
        ((logTightLowCombined y k : ℚ) : ℝ) := by
    exact_mod_cast (roundDown_le format low_in_range)
  have hru :
      ((logTightHighCombined y k : ℚ) : ℝ) ≤
        ((roundUp format (logTightHighCombined y k) : ℚ) : ℝ) := by
    exact_mod_cast (le_roundUp format high_in_range)
  constructor
  · exact le_trans hrd hlo
  · exact le_trans hhi hru

end Elementary

end IntvalpyKernel
