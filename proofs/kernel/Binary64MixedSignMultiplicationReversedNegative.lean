import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64PositiveNormalMultiplication

/-!
C4-strict slice 30: outward enclosure for the exact product of reversed
mixed-sign normal binary64 bit patterns in the same binade (left
positive, right negative).

The product of a positive and a negative value is negative:
`decodeSigned left * decodeSigned right`
equals `-(mL * mR)` where `mL`, `mR` are the magnitudes. The magnitude
product is exactly the positive-normal multiplication core, so the
outward containers are its sign-flipped, order-swapped floor/ceil
containers:

```text
mL * (-mR) = -(mL * mR)
```

This covers only canonical mixed-sign normal inputs in one binade
(`1 ≤ E ≤ 2044`, left `sign = false`, right `sign = true`,
mantissas `< 2^52`) with a checked output-binade witness
`F + 1075 = 2 * E + k` and a checked rational significand-product range.
It does not claim the left-negative orientation (slice 29), same-sign
multiplication, division, addition, subtraction, cross-binade
renormalization, exact product representability, IEEE rounding-mode
conformance, overflow/underflow, subnormal, NaN/Infinity, `fenv` or
compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Downward closure bits for the product of a reversed mixed-sign pair
in one binade: the sign-flipped positive upward container of the
magnitude product. -/
def mixedMulRevDownBits
    (E F k : Nat) (left right : Bits)
    (hrel : F + 1075 = 2 * E + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (hlow : (2 ^ 52 : ℚ) ≤
      ((((2 ^ 52 + left.mantissa) * (2 ^ 52 + right.mantissa) : Nat) : ℚ) /
        (2 : ℚ) ^ k))
    (hhigh : ((((2 ^ 52 + left.mantissa) * (2 ^ 52 + right.mantissa) : Nat) : ℚ) /
        (2 : ℚ) ^ k) ≤ (2 ^ 53 : ℚ) - 1) : Bits :=
  { (multiplicationUpBits E F k left right hrel left_exponent
      right_exponent hlow hhigh) with sign := true }

/-- Upward closure bits for the product of a reversed mixed-sign pair in
one binade: the sign-flipped positive downward container of the
magnitude product. -/
def mixedMulRevUpBits
    (E F k : Nat) (left right : Bits)
    (hrel : F + 1075 = 2 * E + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (hlow : (2 ^ 52 : ℚ) ≤
      ((((2 ^ 52 + left.mantissa) * (2 ^ 52 + right.mantissa) : Nat) : ℚ) /
        (2 : ℚ) ^ k))
    (hhigh : ((((2 ^ 52 + left.mantissa) * (2 ^ 52 + right.mantissa) : Nat) : ℚ) /
        (2 : ℚ) ^ k) ≤ (2 ^ 53 : ℚ) - 1) : Bits :=
  { (multiplicationDownBits E F k left right hrel left_exponent
      right_exponent hlow hhigh) with sign := true }

/-- The sign-flipped down container decodes to the negated magnitude
product up value. -/
theorem mixedMulRevDown_decode
    (E F k : Nat) (left right : Bits)
    (hrel : F + 1075 = 2 * E + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (hlow : (2 ^ 52 : ℚ) ≤
      ((((2 ^ 52 + left.mantissa) * (2 ^ 52 + right.mantissa) : Nat) : ℚ) /
        (2 : ℚ) ^ k))
    (hhigh : ((((2 ^ 52 + left.mantissa) * (2 ^ 52 + right.mantissa) : Nat) : ℚ) /
        (2 : ℚ) ^ k) ≤ (2 ^ 53 : ℚ) - 1) :
    decodeSigned
        (mixedMulRevDownBits E F k left right hrel left_exponent right_exponent
          hlow hhigh) =
      -decodePositiveNormal
        (multiplicationUpBits E F k left right hrel left_exponent
          right_exponent hlow hhigh) := by
  simp [decodeSigned, mixedMulRevDownBits, decodePositiveNormal]

/-- The sign-flipped up container decodes to the negated magnitude
product down value. -/
theorem mixedMulRevUp_decode
    (E F k : Nat) (left right : Bits)
    (hrel : F + 1075 = 2 * E + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (hlow : (2 ^ 52 : ℚ) ≤
      ((((2 ^ 52 + left.mantissa) * (2 ^ 52 + right.mantissa) : Nat) : ℚ) /
        (2 : ℚ) ^ k))
    (hhigh : ((((2 ^ 52 + left.mantissa) * (2 ^ 52 + right.mantissa) : Nat) : ℚ) /
        (2 : ℚ) ^ k) ≤ (2 ^ 53 : ℚ) - 1) :
    decodeSigned
        (mixedMulRevUpBits E F k left right hrel left_exponent right_exponent
          hlow hhigh) =
      -decodePositiveNormal
        (multiplicationDownBits E F k left right hrel left_exponent
          right_exponent hlow hhigh) := by
  simp [decodeSigned, mixedMulRevUpBits, decodePositiveNormal]

/-- Outward enclosure for the exact product of a reversed mixed-sign
normal bit pattern pair (left positive, right negative) in one binade,
with the output binade supplied as a witness. -/
theorem binary64_mixed_sign_multiplication_reversed_negative_outward
    (E F k : Nat) (left right : Bits)
    (_exponent_ge_one : 1 ≤ E)
    (_exponent_le_2044 : E ≤ 2044)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (hrel : F + 1075 = 2 * E + k)
    (_left_sign : left.sign = false)
    (_right_sign : right.sign = true)
    (left_exponent : left.exponent = E)
    (right_exponent : right.exponent = E)
    (hlow : (2 ^ 52 : ℚ) ≤
      ((((2 ^ 52 + left.mantissa) * (2 ^ 52 + right.mantissa) : Nat) : ℚ) /
        (2 : ℚ) ^ k))
    (hhigh : ((((2 ^ 52 + left.mantissa) * (2 ^ 52 + right.mantissa) : Nat) : ℚ) /
        (2 : ℚ) ^ k) ≤ (2 ^ 53 : ℚ) - 1) :
    decodeSigned
        (mixedMulRevDownBits E F k left right hrel left_exponent right_exponent
          hlow hhigh) ≤
      decodeSigned left * decodeSigned right ∧
    decodeSigned left * decodeSigned right ≤
      decodeSigned
        (mixedMulRevUpBits E F k left right hrel left_exponent right_exponent
          hlow hhigh) := by
  obtain ⟨hlo, hhi⟩ :=
    binary64_positive_normal_outward_rounding F
      (decodePositiveNormal left * decodePositiveNormal right)
      F_ge_one F_le_2045
      (multiplication_scaled_nonneg E F k left right hrel left_exponent
        right_exponent hlow)
      (multiplication_scaled_le E F k left right hrel left_exponent
        right_exponent hhigh)
  have eup : decodePositiveNormal
        (multiplicationUpBits E F k left right hrel left_exponent
          right_exponent hlow hhigh) =
      decodePositiveNormal
        (roundUpPositiveNormal F
          (decodePositiveNormal left * decodePositiveNormal right)
          (multiplication_scaled_nonneg E F k left right hrel left_exponent
            right_exponent hlow)
          (multiplication_scaled_le E F k left right hrel left_exponent
            right_exponent hhigh)) := rfl
  have edn : decodePositiveNormal
        (multiplicationDownBits E F k left right hrel left_exponent
          right_exponent hlow hhigh) =
      decodePositiveNormal
        (roundDownPositiveNormal F
          (decodePositiveNormal left * decodePositiveNormal right)
          (multiplication_scaled_nonneg E F k left right hrel left_exponent
            right_exponent hlow)
          (multiplication_scaled_le E F k left right hrel left_exponent
            right_exponent hhigh)) := rfl
  have hprod : decodePositiveNormal left * (-decodePositiveNormal right)
      = -(decodePositiveNormal left * decodePositiveNormal right) := by ring
  rw [decodeSigned_of_sign_false left _left_sign,
    decodeSigned_of_sign_true right _right_sign,
    mixedMulRevDown_decode E F k left right hrel left_exponent right_exponent
      hlow hhigh,
    mixedMulRevUp_decode E F k left right hrel left_exponent right_exponent
      hlow hhigh,
    eup, edn, hprod]
  constructor <;> linarith

end Binary64

end IntvalpyKernel
