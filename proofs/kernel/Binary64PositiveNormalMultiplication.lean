import kernel.KernelMathlib
import kernel.Binary64OutwardRounding

/-!
WP-3 slice 3c3: outward enclosure for the exact product of two positive
normal binary64 bit patterns in the same binade. The output binade is supplied
as a checked natural witness `F` with `F + 1075 = 2 * E + k`; the accepted
slice 3b theorem encloses the product in that binade.

This covers only canonical positive normal inputs with exponent field
`1 ≤ E ≤ 2044`, `sign = false`, mantissas `< 2^52` and a checked rational
significand-product range `2^52 ≤ P / 2^k ≤ 2^53 - 1`. It does not claim full
binary64 multiplication, arithmetic, exact product representability,
addition, subtraction, division, general renormalization, IEEE rounding-mode
conformance, overflow/underflow, subnormal, NaN/Infinity, process `fenv` or
compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Square of one input step divided by the output step for the binade witness. -/
lemma multiplication_zpow_identity (E F k : Nat)
    (hrel : F + 1075 = 2 * E + k) :
    (2 : ℚ) ^ ((E : ℤ) - 1075) * (2 : ℚ) ^ ((E : ℤ) - 1075) /
      (2 : ℚ) ^ ((F : ℤ) - 1075) = (2 : ℚ) ^ (-(k : ℤ)) := by
  have hrelz : (F : ℤ) + 1075 = 2 * (E : ℤ) + (k : ℤ) := by omega
  rw [← zpow_add₀ (by norm_num : (2 : ℚ) ≠ 0)]
  rw [← zpow_sub₀ (by norm_num : (2 : ℚ) ≠ 0)]
  rw [show ((E : ℤ) - 1075) + ((E : ℤ) - 1075) - ((F : ℤ) - 1075) = -(k : ℤ) by omega]

/-- Scaled significand of the product in the checked output binade. -/
lemma multiplication_scaled_mantissa
    (E F k : Nat) (left right : Bits)
    (hrel : F + 1075 = 2 * E + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E) :
    scaledMantissa F (decodePositiveNormal left * decodePositiveNormal right) =
      ((((2 ^ 52 + left.mantissa) * (2 ^ 52 + right.mantissa) : Nat) : ℚ) /
        (2 : ℚ) ^ k) - (2 ^ 52 : ℚ) := by
  dsimp [scaledMantissa, decodePositiveNormal, positiveNormalStep]
  rw [left_exponent, right_exponent]
  norm_num
  rw [show
      ((4503599627370496 + (left.mantissa : ℚ)) * (2 : ℚ) ^ ((E : ℤ) - 1075) *
          ((4503599627370496 + (right.mantissa : ℚ)) * (2 : ℚ) ^ ((E : ℤ) - 1075))) /
          (2 : ℚ) ^ ((F : ℤ) - 1075) =
        ((4503599627370496 + (left.mantissa : ℚ)) *
          (4503599627370496 + (right.mantissa : ℚ))) *
          (((2 : ℚ) ^ ((E : ℤ) - 1075) * (2 : ℚ) ^ ((E : ℤ) - 1075)) /
            (2 : ℚ) ^ ((F : ℤ) - 1075)) by ring]
  rw [multiplication_zpow_identity E F k hrel]
  rw [zpow_neg, zpow_natCast]
  rw [div_eq_mul_inv]

/-- Nonnegativity from the lower bound on the shifted significand product. -/
lemma multiplication_scaled_nonneg
    (E F k : Nat) (left right : Bits)
    (hrel : F + 1075 = 2 * E + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (hlow : (2 ^ 52 : ℚ) ≤
      ((((2 ^ 52 + left.mantissa) * (2 ^ 52 + right.mantissa) : Nat) : ℚ) /
        (2 : ℚ) ^ k)) :
    0 ≤ scaledMantissa F (decodePositiveNormal left * decodePositiveNormal right) := by
  rw [multiplication_scaled_mantissa E F k left right hrel left_exponent right_exponent]
  norm_num at hlow ⊢
  linarith

/-- Upper bound from the upper bound on the shifted significand product. -/
lemma multiplication_scaled_le
    (E F k : Nat) (left right : Bits)
    (hrel : F + 1075 = 2 * E + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (hhigh : ((((2 ^ 52 + left.mantissa) * (2 ^ 52 + right.mantissa) : Nat) : ℚ) /
        (2 : ℚ) ^ k) ≤ (2 ^ 53 : ℚ) - 1) :
    scaledMantissa F (decodePositiveNormal left * decodePositiveNormal right) ≤ (2 ^ 52 : ℚ) - 1 := by
  rw [multiplication_scaled_mantissa E F k left right hrel left_exponent right_exponent]
  norm_num at hhigh ⊢
  linarith

/-- Downward closure bits in the checked output binade. -/
def multiplicationDownBits
    (E F k : Nat) (left right : Bits)
    (hrel : F + 1075 = 2 * E + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (hlow : (2 ^ 52 : ℚ) ≤
      ((((2 ^ 52 + left.mantissa) * (2 ^ 52 + right.mantissa) : Nat) : ℚ) /
        (2 : ℚ) ^ k))
    (hhigh : ((((2 ^ 52 + left.mantissa) * (2 ^ 52 + right.mantissa) : Nat) : ℚ) /
        (2 : ℚ) ^ k) ≤ (2 ^ 53 : ℚ) - 1) : Bits :=
  roundDownPositiveNormal F
    (decodePositiveNormal left * decodePositiveNormal right)
    (multiplication_scaled_nonneg E F k left right hrel left_exponent right_exponent hlow)
    (multiplication_scaled_le E F k left right hrel left_exponent right_exponent hhigh)

/-- Upward closure bits in the checked output binade. -/
def multiplicationUpBits
    (E F k : Nat) (left right : Bits)
    (hrel : F + 1075 = 2 * E + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (hlow : (2 ^ 52 : ℚ) ≤
      ((((2 ^ 52 + left.mantissa) * (2 ^ 52 + right.mantissa) : Nat) : ℚ) /
        (2 : ℚ) ^ k))
    (hhigh : ((((2 ^ 52 + left.mantissa) * (2 ^ 52 + right.mantissa) : Nat) : ℚ) /
        (2 : ℚ) ^ k) ≤ (2 ^ 53 : ℚ) - 1) : Bits :=
  roundUpPositiveNormal F
    (decodePositiveNormal left * decodePositiveNormal right)
    (multiplication_scaled_nonneg E F k left right hrel left_exponent right_exponent hlow)
    (multiplication_scaled_le E F k left right hrel left_exponent right_exponent hhigh)

/-- Outward enclosure for the exact product of two positive normal bit
patterns in one binade, with the output binade supplied as a witness. -/
theorem binary64_positive_normal_multiplication_outward
    (E F k : Nat) (left right : Bits)
    (_exponent_ge_one : 1 ≤ E)
    (_exponent_le_2044 : E ≤ 2044)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (hrel : F + 1075 = 2 * E + k)
    (_left_sign : left.sign = false)
    (_right_sign : right.sign = false)
    (left_exponent : left.exponent = E)
    (right_exponent : right.exponent = E)
    (_left_mantissa_lt : left.mantissa < 2 ^ 52)
    (_right_mantissa_lt : right.mantissa < 2 ^ 52)
    (hlow : (2 ^ 52 : ℚ) ≤
      ((((2 ^ 52 + left.mantissa) * (2 ^ 52 + right.mantissa) : Nat) : ℚ) /
        (2 : ℚ) ^ k))
    (hhigh : ((((2 ^ 52 + left.mantissa) * (2 ^ 52 + right.mantissa) : Nat) : ℚ) /
        (2 : ℚ) ^ k) ≤ (2 ^ 53 : ℚ) - 1) :
    decodePositiveNormal
        (multiplicationDownBits E F k left right hrel left_exponent right_exponent
          hlow hhigh) ≤
      decodePositiveNormal left * decodePositiveNormal right ∧
    decodePositiveNormal left * decodePositiveNormal right ≤
      decodePositiveNormal
        (multiplicationUpBits E F k left right hrel left_exponent right_exponent
          hlow hhigh) := by
  exact binary64_positive_normal_outward_rounding F
    (decodePositiveNormal left * decodePositiveNormal right)
    F_ge_one F_le_2045
    (multiplication_scaled_nonneg E F k left right hrel left_exponent right_exponent hlow)
    (multiplication_scaled_le E F k left right hrel left_exponent right_exponent hhigh)

end Binary64

end IntvalpyKernel
