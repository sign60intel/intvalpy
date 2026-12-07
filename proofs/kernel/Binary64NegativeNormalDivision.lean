import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64PositiveNormalDivision

/-!
C4-strict slice 5: outward enclosure for the exact quotient of two negative
normal binary64 bit patterns in the same binade.

The quotient of two negative values is positive:

```text
(-mL) / (-mR) = mL / mR
```

where `mL`, `mR` are the magnitudes. The magnitude quotient is exactly the
positive-normal division core, so the containers are the positive floor/ceil
containers of the accepted WP-3 slice 3c4 theorem, without any sign flip or
swap.

This covers only canonical negative normal inputs in one binade
(`1 ≤ E ≤ 2044`, `sign = true`, mantissas `< 2^52`) with a checked
output-binade witness `F + k = 1023` and a checked rational shifted-quotient
range. It does not claim mixed-sign division, multiplication, addition,
subtraction, division by zero, improper denominators, cross-binade
renormalization, exact-quotient representability, IEEE rounding-mode
conformance, overflow/underflow, subnormal, NaN/Infinity, `fenv` or compiled
conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Downward closure bits for the quotient of two same-binade negative
patterns: the positive downward container of the magnitude quotient. -/
def negDivDownBits
    (E F k : Nat) (left right : Bits)
    (hrel : F + k = 1023)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (hlow : (2 ^ 52 : ℚ) ≤
      (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ)))
    (hhigh : (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ)) ≤ (2 ^ 53 : ℚ) - 1) : Bits :=
  { (divisionDownBits E F k left right hrel left_exponent
      right_exponent hlow hhigh) with sign := false }

/-- Upward closure bits for the quotient of two same-binade negative
patterns: the positive upward container of the magnitude quotient. -/
def negDivUpBits
    (E F k : Nat) (left right : Bits)
    (hrel : F + k = 1023)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (hlow : (2 ^ 52 : ℚ) ≤
      (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ)))
    (hhigh : (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ)) ≤ (2 ^ 53 : ℚ) - 1) : Bits :=
  { (divisionUpBits E F k left right hrel left_exponent
      right_exponent hlow hhigh) with sign := false }

/-- The positive down container decodes to the magnitude quotient down value. -/
theorem negDivDown_decode
    (E F k : Nat) (left right : Bits)
    (hrel : F + k = 1023)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (hlow : (2 ^ 52 : ℚ) ≤
      (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ)))
    (hhigh : (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ)) ≤ (2 ^ 53 : ℚ) - 1) :
    decodeSigned
        (negDivDownBits E F k left right hrel left_exponent right_exponent
          hlow hhigh) =
      decodePositiveNormal
        (divisionDownBits E F k left right hrel left_exponent
          right_exponent hlow hhigh) := by
  simp [decodeSigned, negDivDownBits, decodePositiveNormal]

/-- The positive up container decodes to the magnitude quotient up value. -/
theorem negDivUp_decode
    (E F k : Nat) (left right : Bits)
    (hrel : F + k = 1023)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (hlow : (2 ^ 52 : ℚ) ≤
      (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ)))
    (hhigh : (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ)) ≤ (2 ^ 53 : ℚ) - 1) :
    decodeSigned
        (negDivUpBits E F k left right hrel left_exponent right_exponent
          hlow hhigh) =
      decodePositiveNormal
        (divisionUpBits E F k left right hrel left_exponent
          right_exponent hlow hhigh) := by
  simp [decodeSigned, negDivUpBits, decodePositiveNormal]

/-- Outward enclosure for the exact quotient of two negative normal bit
patterns in one binade, with the output binade supplied as a witness. -/
theorem binary64_negative_normal_division_outward
    (E F k : Nat) (left right : Bits)
    (_exponent_ge_one : 1 ≤ E)
    (_exponent_le_2044 : E ≤ 2044)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (hrel : F + k = 1023)
    (_left_sign : left.sign = true)
    (_right_sign : right.sign = true)
    (left_exponent : left.exponent = E)
    (right_exponent : right.exponent = E)
    (_left_mantissa_lt : left.mantissa < 2 ^ 52)
    (_right_mantissa_lt : right.mantissa < 2 ^ 52)
    (hlow : (2 ^ 52 : ℚ) ≤
      (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ)))
    (hhigh : (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ)) ≤ (2 ^ 53 : ℚ) - 1) :
    decodeSigned
        (negDivDownBits E F k left right hrel left_exponent right_exponent
          hlow hhigh) ≤
      decodeSigned left / decodeSigned right ∧
    decodeSigned left / decodeSigned right ≤
      decodeSigned
        (negDivUpBits E F k left right hrel left_exponent right_exponent
          hlow hhigh) := by
  obtain ⟨hlo, hhi⟩ :=
    binary64_positive_normal_outward_rounding F
      (decodePositiveNormal left / decodePositiveNormal right)
      F_ge_one F_le_2045
      (division_scaled_nonneg E F k left right hrel left_exponent
        right_exponent hlow)
      (division_scaled_le E F k left right hrel left_exponent
        right_exponent hhigh)
  have eup : decodePositiveNormal
        (divisionUpBits E F k left right hrel left_exponent
          right_exponent hlow hhigh) =
      decodePositiveNormal
        (roundUpPositiveNormal F
          (decodePositiveNormal left / decodePositiveNormal right)
          (division_scaled_nonneg E F k left right hrel left_exponent
            right_exponent hlow)
          (division_scaled_le E F k left right hrel left_exponent
            right_exponent hhigh)) := rfl
  have edn : decodePositiveNormal
        (divisionDownBits E F k left right hrel left_exponent
          right_exponent hlow hhigh) =
      decodePositiveNormal
        (roundDownPositiveNormal F
          (decodePositiveNormal left / decodePositiveNormal right)
          (division_scaled_nonneg E F k left right hrel left_exponent
            right_exponent hlow)
          (division_scaled_le E F k left right hrel left_exponent
            right_exponent hhigh)) := rfl
  have hquot : (-decodePositiveNormal left) / (-decodePositiveNormal right)
      = decodePositiveNormal left / decodePositiveNormal right := by ring
  rw [decodeSigned_of_sign_true left _left_sign,
    decodeSigned_of_sign_true right _right_sign,
    negDivDown_decode E F k left right hrel left_exponent right_exponent
      hlow hhigh,
    negDivUp_decode E F k left right hrel left_exponent right_exponent
      hlow hhigh,
    eup, edn, hquot]
  constructor <;> linarith

end Binary64

end IntvalpyKernel
