import kernel.KernelMathlib
import kernel.Binary64OutwardRounding

/-!
WP-3 slice 3c2: outward enclosure for the exact difference of two positive
normal binary64 bit patterns in the same binade. The output binade is supplied
as a checked natural witness `F` with `E = F + k`; the accepted slice 3b theorem
encloses the difference in that binade.

This covers only canonical positive normal inputs with exponent field
`1 ≤ E ≤ 2044`, `sign = false`, `mR ≤ mL < 2^52` and a checked shifted-difference
range `2^52 ≤ (mL - mR) * 2^k ≤ 2^53 - 1`. It does not claim full binary64
subtraction, zero or negative differences, general renormalization, addition,
multiplication, division, IEEE rounding-mode conformance, overflow/underflow,
subnormal, NaN/Infinity, process `fenv` or compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Doubling the exponent difference multiplies the step by a power of two. -/
lemma zpow_shift (F k : Nat) :
    (2 : ℚ) ^ ((F : ℤ) + (k : ℤ) - 1075) =
      (2 : ℚ) ^ k * (2 : ℚ) ^ ((F : ℤ) - 1075) := by
  rw [show (F : ℤ) + (k : ℤ) - 1075 = ((F : ℤ) - 1075) + (k : ℤ) by omega]
  rw [zpow_add₀ (by norm_num : (2 : ℚ) ≠ 0)]
  rw [zpow_natCast]
  ring_nf

/-- Step decomposition for the checked binade witness `E = F + k`. -/
lemma subtraction_step_decomp (F k : Nat) :
    positiveNormalStep (F + k) = (2 : ℚ) ^ k * positiveNormalStep F := by
  dsimp [positiveNormalStep]
  simpa using zpow_shift F k

/-- Scaled significand of the difference in the witness binade. -/
lemma subtraction_scaled_mantissa
    (E F k : Nat) (left right : Bits)
    (hEF : E = F + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (hright_le_left : right.mantissa ≤ left.mantissa) :
    scaledMantissa F (decodePositiveNormal left - decodePositiveNormal right) =
      ((left.mantissa - right.mantissa : Nat) : ℚ) * (2 : ℚ) ^ k - (2 ^ 52 : ℚ) := by
  dsimp [scaledMantissa, decodePositiveNormal, positiveNormalStep]
  rw [left_exponent, right_exponent, hEF]
  rw [show ((F + k : Nat) : ℤ) = (F : ℤ) + (k : ℤ) by norm_num]
  rw [zpow_shift F k]
  have hcast_sub : ((left.mantissa - right.mantissa : Nat) : ℚ) =
      (left.mantissa : ℚ) - (right.mantissa : ℚ) := by
    exact_mod_cast (Nat.cast_sub hright_le_left :
      ((left.mantissa - right.mantissa : Nat) : ℚ) =
        (left.mantissa : ℚ) - (right.mantissa : ℚ))
  have hpow_pos : 0 < (2 : ℚ) ^ k := by positivity
  have hzpow_pos : 0 < (2 : ℚ) ^ ((F : ℤ) - 1075) := by positivity
  field_simp [ne_of_gt hpow_pos, ne_of_gt hzpow_pos]
  rw [hcast_sub]
  norm_num

/-- Nonnegativity from the lower bound on the shifted integer difference. -/
lemma subtraction_scaled_nonneg
    (E F k : Nat) (left right : Bits)
    (hEF : E = F + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (hright_le_left : right.mantissa ≤ left.mantissa)
    (hlow : (2 ^ 52 : Nat) ≤ (left.mantissa - right.mantissa) * 2 ^ k) :
    0 ≤ scaledMantissa F (decodePositiveNormal left - decodePositiveNormal right) := by
  rw [subtraction_scaled_mantissa E F k left right hEF left_exponent right_exponent hright_le_left]
  have hlow_q : (2 ^ 52 : ℚ) ≤ ((left.mantissa - right.mantissa : Nat) : ℚ) * (2 : ℚ) ^ k := by
    exact_mod_cast hlow
  nlinarith

/-- Upper bound from the upper bound on the shifted integer difference. -/
lemma subtraction_scaled_le
    (E F k : Nat) (left right : Bits)
    (hEF : E = F + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (hright_le_left : right.mantissa ≤ left.mantissa)
    (hhigh : (left.mantissa - right.mantissa) * 2 ^ k ≤ (2 ^ 53 - 1 : Nat)) :
    scaledMantissa F (decodePositiveNormal left - decodePositiveNormal right) ≤ (2 ^ 52 : ℚ) - 1 := by
  rw [subtraction_scaled_mantissa E F k left right hEF left_exponent right_exponent hright_le_left]
  have hhigh_q0 : (((left.mantissa - right.mantissa) * 2 ^ k : Nat) : ℚ) ≤ ((2 ^ 53 - 1 : Nat) : ℚ) := by
    exact_mod_cast hhigh
  have hhigh_q : ((left.mantissa - right.mantissa : Nat) : ℚ) * (2 : ℚ) ^ k ≤ (9007199254740991 : ℚ) := by
    norm_num at hhigh_q0 ⊢
    simpa using hhigh_q0
  norm_num at ⊢
  nlinarith

/-- Downward closure bits in the checked output binade. -/
def subtractionDownBits
    (E F k : Nat) (left right : Bits)
    (EF : E = F + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (right_le_left : right.mantissa ≤ left.mantissa)
    (hlow : (2 ^ 52 : Nat) ≤ (left.mantissa - right.mantissa) * 2 ^ k)
    (hhigh : (left.mantissa - right.mantissa) * 2 ^ k ≤ (2 ^ 53 - 1 : Nat)) : Bits :=
  roundDownPositiveNormal F
    (decodePositiveNormal left - decodePositiveNormal right)
    (subtraction_scaled_nonneg E F k left right EF left_exponent right_exponent right_le_left hlow)
    (subtraction_scaled_le E F k left right EF left_exponent right_exponent right_le_left hhigh)

/-- Upward closure bits in the checked output binade. -/
def subtractionUpBits
    (E F k : Nat) (left right : Bits)
    (EF : E = F + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (right_le_left : right.mantissa ≤ left.mantissa)
    (hlow : (2 ^ 52 : Nat) ≤ (left.mantissa - right.mantissa) * 2 ^ k)
    (hhigh : (left.mantissa - right.mantissa) * 2 ^ k ≤ (2 ^ 53 - 1 : Nat)) : Bits :=
  roundUpPositiveNormal F
    (decodePositiveNormal left - decodePositiveNormal right)
    (subtraction_scaled_nonneg E F k left right EF left_exponent right_exponent right_le_left hlow)
    (subtraction_scaled_le E F k left right EF left_exponent right_exponent right_le_left hhigh)

/-- Outward enclosure for the exact difference of two positive normal bit
patterns in one binade, with the output binade supplied as a witness. -/
theorem binary64_positive_normal_subtraction_outward
    (E F k : Nat) (left right : Bits)
    (_exponent_ge_one : 1 ≤ E)
    (_exponent_le_2044 : E ≤ 2044)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (EF : E = F + k)
    (_left_sign : left.sign = false)
    (_right_sign : right.sign = false)
    (left_exponent : left.exponent = E)
    (right_exponent : right.exponent = E)
    (_left_mantissa_lt : left.mantissa < 2 ^ 52)
    (_right_mantissa_lt : right.mantissa < 2 ^ 52)
    (right_le_left : right.mantissa ≤ left.mantissa)
    (hlow : (2 ^ 52 : Nat) ≤ (left.mantissa - right.mantissa) * 2 ^ k)
    (hhigh : (left.mantissa - right.mantissa) * 2 ^ k ≤ (2 ^ 53 - 1 : Nat)) :
    decodePositiveNormal
        (subtractionDownBits E F k left right EF left_exponent right_exponent
          right_le_left hlow hhigh) ≤
      decodePositiveNormal left - decodePositiveNormal right ∧
    decodePositiveNormal left - decodePositiveNormal right ≤
      decodePositiveNormal
        (subtractionUpBits E F k left right EF left_exponent right_exponent
          right_le_left hlow hhigh) := by
  exact binary64_positive_normal_outward_rounding F
    (decodePositiveNormal left - decodePositiveNormal right)
    F_ge_one F_le_2045
    (subtraction_scaled_nonneg E F k left right EF left_exponent right_exponent right_le_left hlow)
    (subtraction_scaled_le E F k left right EF left_exponent right_exponent right_le_left hhigh)

end Binary64

end IntvalpyKernel
