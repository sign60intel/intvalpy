import kernel.KernelMathlib
import kernel.Binary64OutwardRounding

/-!
WP-3 slice 3c1: outward enclosure for the exact sum of two positive normal
binary64 bit patterns in the same binade. The result is enclosed in the next
binade by the canonical floor/ceil bit containers of slice 3b.

This covers only canonical positive normal inputs with exponent field
`1 ≤ E ≤ 2044`. It does not claim full binary64 addition, subtraction,
multiplication, division, renormalization, IEEE rounding-mode conformance,
overflow/underflow, subnormal, NaN/Infinity, process `fenv` or compiled
conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- The positive normal step doubles when the exponent field increases by one. -/
lemma addition_step_succ (E : Nat) :
    positiveNormalStep (E + 1) = 2 * positiveNormalStep E := by
  dsimp [positiveNormalStep]
  have h : (E : ℤ) + 1 - 1075 = (E : ℤ) - 1075 + 1 := by omega
  rw [h]
  rw [zpow_add₀ (by norm_num : (2 : ℚ) ≠ 0)]
  norm_num
  ring

/-- Scaled significand of the sum in the next binade is the average of the two
input significands. -/
lemma addition_scaled_mantissa
    (E : Nat) (left right : Bits)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E) :
    scaledMantissa (E + 1)
        (decodePositiveNormal left + decodePositiveNormal right) =
      ((left.mantissa : ℚ) + (right.mantissa : ℚ)) / 2 := by
  dsimp [scaledMantissa, decodePositiveNormal, positiveNormalStep]
  have h : (E : ℤ) + 1 - 1075 = (E : ℤ) - 1075 + 1 := by omega
  rw [left_exponent, right_exponent, h]
  rw [zpow_add₀ (by norm_num : (2 : ℚ) ≠ 0)]
  field_simp [show (2 : ℚ) ≠ 0 by norm_num]
  norm_num
  ring

/-- Nonnegativity of the scaled sum significand follows from Nat mantissas. -/
lemma addition_scaled_nonneg
    (E : Nat) (left right : Bits)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E) :
    0 ≤ scaledMantissa (E + 1)
        (decodePositiveNormal left + decodePositiveNormal right) := by
  rw [addition_scaled_mantissa E left right left_exponent right_exponent]
  positivity

/-- The scaled sum significand stays below the top of the next binade. -/
lemma addition_scaled_le
    (E : Nat) (left right : Bits)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (left_mantissa_lt : left.mantissa < 2 ^ 52)
    (right_mantissa_lt : right.mantissa < 2 ^ 52) :
    scaledMantissa (E + 1)
        (decodePositiveNormal left + decodePositiveNormal right) ≤
      (2 ^ 52 : ℚ) - 1 := by
  rw [addition_scaled_mantissa E left right left_exponent right_exponent]
  have hmL_nat : left.mantissa ≤ 2 ^ 52 - 1 :=
    Nat.le_sub_one_of_lt left_mantissa_lt
  have hmR_nat : right.mantissa ≤ 2 ^ 52 - 1 :=
    Nat.le_sub_one_of_lt right_mantissa_lt
  have hmL : (left.mantissa : ℚ) ≤ ((2 ^ 52 - 1 : Nat) : ℚ) := by
    exact_mod_cast hmL_nat
  have hmR : (right.mantissa : ℚ) ≤ ((2 ^ 52 - 1 : Nat) : ℚ) := by
    exact_mod_cast hmR_nat
  have hmL' : (left.mantissa : ℚ) ≤ (4503599627370495 : ℚ) := by
    norm_num at hmL ⊢
    exact hmL
  have hmR' : (right.mantissa : ℚ) ≤ (4503599627370495 : ℚ) := by
    norm_num at hmR ⊢
    exact hmR
  norm_num at ⊢
  nlinarith [hmL', hmR']

/-- Downward closure bits for the sum of two same-binade positive patterns. -/
def additionDownBits
    (E : Nat) (left right : Bits)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (left_mantissa_lt : left.mantissa < 2 ^ 52)
    (right_mantissa_lt : right.mantissa < 2 ^ 52) : Bits :=
  roundDownPositiveNormal (E + 1)
    (decodePositiveNormal left + decodePositiveNormal right)
    (addition_scaled_nonneg E left right left_exponent right_exponent)
    (addition_scaled_le E left right left_exponent right_exponent
      left_mantissa_lt right_mantissa_lt)

/-- Upward closure bits for the sum of two same-binade positive patterns. -/
def additionUpBits
    (E : Nat) (left right : Bits)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (left_mantissa_lt : left.mantissa < 2 ^ 52)
    (right_mantissa_lt : right.mantissa < 2 ^ 52) : Bits :=
  roundUpPositiveNormal (E + 1)
    (decodePositiveNormal left + decodePositiveNormal right)
    (addition_scaled_nonneg E left right left_exponent right_exponent)
    (addition_scaled_le E left right left_exponent right_exponent
      left_mantissa_lt right_mantissa_lt)

/-- Outward enclosure for the exact sum of two positive normal bit patterns in
one binade. The returned patterns live in binade `E + 1`. -/
theorem binary64_positive_normal_addition_outward
    (E : Nat) (left right : Bits)
    (_exponent_ge_one : 1 ≤ E)
    (_exponent_le_2044 : E ≤ 2044)
    (_left_sign : left.sign = false)
    (_right_sign : right.sign = false)
    (left_exponent : left.exponent = E)
    (right_exponent : right.exponent = E)
    (left_mantissa_lt : left.mantissa < 2 ^ 52)
    (right_mantissa_lt : right.mantissa < 2 ^ 52) :
    decodePositiveNormal
        (additionDownBits E left right left_exponent right_exponent
          left_mantissa_lt right_mantissa_lt) ≤
      decodePositiveNormal left + decodePositiveNormal right ∧
    decodePositiveNormal left + decodePositiveNormal right ≤
      decodePositiveNormal
        (additionUpBits E left right left_exponent right_exponent
          left_mantissa_lt right_mantissa_lt) := by
  exact binary64_positive_normal_outward_rounding
    (E + 1)
    (decodePositiveNormal left + decodePositiveNormal right)
    (by omega) (by omega)
    (addition_scaled_nonneg E left right left_exponent right_exponent)
    (addition_scaled_le E left right left_exponent right_exponent
      left_mantissa_lt right_mantissa_lt)

end Binary64

end IntvalpyKernel
