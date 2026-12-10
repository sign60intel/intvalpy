import kernel.KernelMathlib
import kernel.ExpFullOutwardEnclosure
import Mathlib.Analysis.Complex.ExponentialBounds

/-!
C3-strict slice 14: tight full-range outward enclosure for `Real.exp`.

Slices 7 and 35 accept arbitrary rational witnesses on the reduced unit ball.
This slice replaces those witnesses by a fixed rational branch bracket on
`[-1, 1]`:

```text
[-1, -1/2] : [1/3, 2/3]
[-1/2, 0]  : [1/2, 1]
[0, 1/2]   : [1, 2]
[1/2, 1]   : [3/2, 3]
```

The constants follow from Mathlib's `exp_one_gt_d9`, `exp_one_lt_three`
and the half-angle identity `exp (1/2) ^ 2 = exp 1`. Combined with the
exact doubling reduction `x = y * 2^k` of slice 7, the computed rational
endpoints are rounded outward directly, so no witness bracket is supplied
by the certificate.

This covers only exact rational arguments split into a unit-ball reduced
argument. It does not claim a compiled exponential, libm conformance, a
general libm-style argument reduction, IEEE-754 rounding modes, `fenv`,
overflow/underflow, NaN/Infinity, LLVM/Cython or global series-remainder
generality.
-/

namespace IntvalpyKernel

namespace Elementary

open RoundingFormat

/-- Lower rational branch bound for `exp` on the reduced unit ball. -/
def expTightLow (y : ℚ) : ℚ :=
  if y ≤ (-1 / 2 : ℚ) then 1 / 3
  else if y ≤ 0 then 1 / 2
  else if y ≤ (1 / 2 : ℚ) then 1
  else 3 / 2

/-- Upper rational branch bound for `exp` on the reduced unit ball. -/
def expTightHigh (y : ℚ) : ℚ :=
  if y ≤ (-1 / 2 : ℚ) then 2 / 3
  else if y ≤ 0 then 1
  else if y ≤ (1 / 2 : ℚ) then 2
  else 3

/-- `exp (1/2)` lies strictly between `3/2` and `2`. -/
theorem exp_half_bounds :
    (3 / 2 : ℝ) < Real.exp (1 / 2) ∧ Real.exp (1 / 2) < 2 := by
  have hpos : 0 < Real.exp (1 / 2) := Real.exp_pos _
  have hsq : Real.exp (1 / 2) ^ 2 = Real.exp 1 := by
    rw [pow_two, ← Real.exp_add]
    norm_num
  constructor
  · have hsquare : (3 / 2 : ℝ) ^ 2 < Real.exp (1 / 2) ^ 2 := by
      rw [hsq]
      norm_num
      linarith [Real.exp_one_gt_d9]
    nlinarith [hpos, hsquare]
  · have hsquare : Real.exp (1 / 2) ^ 2 < (2 : ℝ) ^ 2 := by
      rw [hsq]
      norm_num
      linarith [Real.exp_one_lt_three]
    nlinarith [hpos, hsquare]

/-- `exp (-1)` lies strictly between `1/3` and `1/2`. -/
theorem exp_neg_one_bounds :
    (1 / 3 : ℝ) < Real.exp (-1) ∧ Real.exp (-1) < 1 / 2 := by
  have hpos : 0 < Real.exp 1 := Real.exp_pos 1
  have hgt : 2 < Real.exp 1 := Real.exp_one_gt_two
  have hlt : Real.exp 1 < 3 := Real.exp_one_lt_three
  have hneg : Real.exp (-1) = (Real.exp 1)⁻¹ := Real.exp_neg 1
  constructor
  · rw [hneg, ← one_div]
    exact one_div_lt_one_div_of_lt hpos hlt
  · rw [hneg, ← one_div]
    exact one_div_lt_one_div_of_lt (by norm_num : (0 : ℝ) < 2) hgt

/-- `exp (-1/2)` lies strictly between `1/2` and `2/3`. -/
theorem exp_neg_half_bounds :
    (1 / 2 : ℝ) < Real.exp (-1 / 2) ∧ Real.exp (-1 / 2) < 2 / 3 := by
  have hpos : 0 < Real.exp (1 / 2) := Real.exp_pos _
  have hb := exp_half_bounds
  have hneg : Real.exp (-1 / 2) = (Real.exp (1 / 2))⁻¹ := by
    rw [show (-1 / 2 : ℝ) = -(1 / 2) by norm_num]
    exact Real.exp_neg (1 / 2 : ℝ)
  constructor
  · rw [hneg, ← one_div]
    exact one_div_lt_one_div_of_lt hpos hb.2
  · rw [hneg, ← one_div]
    have hpos32 : (0 : ℝ) < 3 / 2 := by norm_num
    have h := one_div_lt_one_div_of_lt hpos32 hb.1
    have h32 : (1 : ℝ) / (3 / 2) = 2 / 3 := by norm_num
    rwa [h32] at h

/-- Fixed rational branch bracket for `exp` on the reduced unit ball. -/
theorem exp_tight_bracket (y : ℚ) (abs_y : |y| ≤ 1) :
    (expTightLow y : ℝ) ≤ Real.exp (y : ℝ) ∧
      Real.exp (y : ℝ) ≤ (expTightHigh y : ℝ) := by
  have hy := abs_le.mp abs_y
  have hy_low : (-1 : ℚ) ≤ y := hy.1
  have hy_high : y ≤ (1 : ℚ) := hy.2
  have hlow_one : (-1 : ℝ) ≤ (y : ℝ) := by
    have h : ((-1 : ℚ) : ℝ) ≤ ((y : ℚ) : ℝ) := by exact_mod_cast hy_low
    norm_num at h ⊢
    linarith
  by_cases h1 : y ≤ (-1 / 2 : ℚ)
  · have h1r : (y : ℝ) ≤ (-1 / 2 : ℝ) := by
      have h : ((y : ℚ) : ℝ) ≤ ((-1 / 2 : ℚ) : ℝ) := by exact_mod_cast h1
      norm_num at h ⊢
      linarith
    have hb1 := exp_neg_half_bounds
    have hb2 := exp_neg_one_bounds
    have hmono1 : Real.exp (-1 : ℝ) ≤ Real.exp (y : ℝ) :=
      Real.exp_le_exp.mpr hlow_one
    have hmono2 : Real.exp (y : ℝ) ≤ Real.exp (-1 / 2 : ℝ) :=
      Real.exp_le_exp.mpr h1r
    unfold expTightLow expTightHigh
    rw [ite_eq_left h1, ite_eq_left h1]
    norm_num
    constructor <;> linarith [hb1.1, hb1.2, hb2.1, hb2.2, hmono1, hmono2]
  · by_cases h2 : y ≤ 0
    · have h1r : (-1 / 2 : ℝ) < (y : ℝ) := by
        have h : ((-1 / 2 : ℚ) : ℝ) < ((y : ℚ) : ℝ) := by
          exact_mod_cast (lt_of_not_ge h1)
        norm_num at h ⊢
        linarith
      have h2r : (y : ℝ) ≤ 0 := by
        have h : ((y : ℚ) : ℝ) ≤ ((0 : ℚ) : ℝ) := by exact_mod_cast h2
        norm_num at h ⊢
        linarith
      have hb := exp_neg_half_bounds
      have hmono1 : Real.exp (-1 / 2 : ℝ) ≤ Real.exp (y : ℝ) :=
        Real.exp_le_exp.mpr (le_of_lt h1r)
      have hmono2 : Real.exp (y : ℝ) ≤ Real.exp (0 : ℝ) :=
        Real.exp_le_exp.mpr h2r
      have hzero : Real.exp (0 : ℝ) = 1 := by simp
      unfold expTightLow expTightHigh
      rw [ite_eq_right h1, ite_eq_left h2, ite_eq_right h1, ite_eq_left h2]
      norm_num
      constructor <;> linarith [hb.1, hb.2, hmono1, hmono2, hzero]
    · by_cases h3 : y ≤ (1 / 2 : ℚ)
      · have h2r : (0 : ℝ) < (y : ℝ) := by
          have h : ((0 : ℚ) : ℝ) < ((y : ℚ) : ℝ) := by
            exact_mod_cast (lt_of_not_ge h2)
          norm_num at h ⊢
          linarith
        have h3r : (y : ℝ) ≤ (1 / 2 : ℝ) := by
          have h : ((y : ℚ) : ℝ) ≤ ((1 / 2 : ℚ) : ℝ) := by exact_mod_cast h3
          norm_num at h ⊢
          linarith
        have hb := exp_half_bounds
        have hmono1 : Real.exp (0 : ℝ) ≤ Real.exp (y : ℝ) :=
          Real.exp_le_exp.mpr (le_of_lt h2r)
        have hmono2 : Real.exp (y : ℝ) ≤ Real.exp (1 / 2 : ℝ) :=
          Real.exp_le_exp.mpr h3r
        have hzero : Real.exp (0 : ℝ) = 1 := by simp
        unfold expTightLow expTightHigh
        rw [ite_eq_right h1, ite_eq_right h2, ite_eq_left h3,
          ite_eq_right h1, ite_eq_right h2, ite_eq_left h3]
        norm_num
        constructor <;> linarith [hb.1, hb.2, hmono1, hmono2, hzero]
      · have h3r : (1 / 2 : ℝ) < (y : ℝ) := by
          have h : ((1 / 2 : ℚ) : ℝ) < ((y : ℚ) : ℝ) := by
            exact_mod_cast (lt_of_not_ge h3)
          norm_num at h ⊢
          linarith
        have hhigh : (y : ℝ) ≤ 1 := by
          have h : ((y : ℚ) : ℝ) ≤ ((1 : ℚ) : ℝ) := by exact_mod_cast hy_high
          norm_num at h ⊢
          linarith
        have hb := exp_half_bounds
        have hmono1 : Real.exp (1 / 2 : ℝ) ≤ Real.exp (y : ℝ) :=
          Real.exp_le_exp.mpr (le_of_lt h3r)
        have hmono2 : Real.exp (y : ℝ) ≤ Real.exp (1 : ℝ) :=
          Real.exp_le_exp.mpr hhigh
        unfold expTightLow expTightHigh
        rw [ite_eq_right h1, ite_eq_right h2, ite_eq_right h3,
          ite_eq_right h1, ite_eq_right h2, ite_eq_right h3]
        norm_num
        constructor <;>
          linarith [hb.1, hb.2, Real.exp_one_lt_three, hmono1, hmono2]

/-- The lower branch bound is nonnegative. -/
theorem expTightLow_nonneg (y : ℚ) : (0 : ℚ) ≤ expTightLow y := by
  unfold expTightLow
  split_ifs <;> norm_num

/-- The upper branch bound is nonnegative. -/
theorem expTightHigh_nonneg (y : ℚ) : (0 : ℚ) ≤ expTightHigh y := by
  unfold expTightHigh
  split_ifs <;> norm_num

/-- Tight full-range outward enclosure for `Real.exp` with computed rational
endpoints rounded directly. -/
theorem exp_tight_full_outward_enclosure
    (format : RoundingFormat) (x y : ℚ) (k : ℕ)
    (split : x = y * (2 : ℚ) ^ k)
    (abs_y : |y| ≤ 1)
    (low_in_range : inRange format (expTightLow y ^ (2 ^ k)))
    (high_in_range : inRange format (expTightHigh y ^ (2 ^ k))) :
    roundDown format (expTightLow y ^ (2 ^ k)) ≤ Real.exp (x : ℝ) ∧
      Real.exp (x : ℝ) ≤
        roundUp format (expTightHigh y ^ (2 ^ k)) := by
  have hb := exp_tight_bracket y abs_y
  have hx := exp_doubling_reduction x y k split
  have hlow_nonneg : (0 : ℚ) ≤ expTightLow y := expTightLow_nonneg y
  have hhigh_nonneg : (0 : ℚ) ≤ expTightHigh y := expTightHigh_nonneg y
  have hpow_lo :
      (expTightLow y : ℝ) ^ (2 ^ k) ≤
        (Real.exp (y : ℝ)) ^ (2 ^ k) :=
    pow_le_pow_left₀ (by exact_mod_cast hlow_nonneg) hb.1 (2 ^ k)
  have hpow_hi :
      (Real.exp (y : ℝ)) ^ (2 ^ k) ≤
        (expTightHigh y : ℝ) ^ (2 ^ k) :=
    pow_le_pow_left₀ (le_of_lt (Real.exp_pos _)) hb.2 (2 ^ k)
  have hcast_lo :
      ((expTightLow y ^ (2 ^ k) : ℚ) : ℝ) =
        (expTightLow y : ℝ) ^ (2 ^ k) := by
    push_cast
    ring
  have hcast_hi :
      ((expTightHigh y ^ (2 ^ k) : ℚ) : ℝ) =
        (expTightHigh y : ℝ) ^ (2 ^ k) := by
    push_cast
    ring
  have hlo : ((expTightLow y ^ (2 ^ k) : ℚ) : ℝ) ≤ Real.exp (x : ℝ) := by
    rw [hcast_lo, hx]
    exact hpow_lo
  have hhi : Real.exp (x : ℝ) ≤ ((expTightHigh y ^ (2 ^ k) : ℚ) : ℝ) := by
    rw [hcast_hi, hx]
    exact hpow_hi
  have hrd :
      ((roundDown format (expTightLow y ^ (2 ^ k)) : ℚ) : ℝ) ≤
        ((expTightLow y ^ (2 ^ k) : ℚ) : ℝ) := by
    exact_mod_cast (roundDown_le format low_in_range)
  have hru :
      ((expTightHigh y ^ (2 ^ k) : ℚ) : ℝ) ≤
        ((roundUp format (expTightHigh y ^ (2 ^ k)) : ℚ) : ℝ) := by
    exact_mod_cast (le_roundUp format high_in_range)
  constructor
  · exact le_trans hrd hlo
  · exact le_trans hhi hru

end Elementary

end IntvalpyKernel
