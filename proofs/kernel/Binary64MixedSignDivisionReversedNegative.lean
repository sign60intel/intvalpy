import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64PositiveNormalDivision

/-!
C4-strict slice 32: outward enclosure for the exact quotient of reversed
mixed-sign normal binary64 bit patterns in the same binade (left
positive, right negative).

The quotient of a positive and a negative value is negative:
`decodeSigned left / decodeSigned right`
equals `-(mL / mR)` where `mL`, `mR` are the magnitudes. The magnitude
quotient is exactly the positive-normal division core, so the outward
containers are its sign-flipped, order-swapped floor/ceil containers:

```text
mL / (-mR) = -(mL / mR)
```

The right magnitude is a positive normal decode, hence nonzero. This
covers only canonical mixed-sign normal inputs in one binade
(`1 ≤ E ≤ 2044`, left `sign = false`, right `sign = true`,
mantissas `< 2^52`) with a checked output-binade witness
`F + k = 1023` and a checked rational shifted-quotient range. It does
not claim the left-negative orientation (slice 31), same-sign division,
multiplication, addition, subtraction, division by zero, improper
denominators, cross-binade renormalization, exact-quotient
representability, IEEE rounding-mode conformance, overflow/underflow,
subnormal, NaN/Infinity, `fenv` or compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Downward closure bits for the quotient of a reversed mixed-sign pair
in one binade: the sign-flipped positive upward container of the
magnitude quotient. -/
def mixedDivRevDownBits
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
      right_exponent hlow hhigh) with sign := true }

/-- Upward closure bits for the quotient of a reversed mixed-sign pair in
one binade: the sign-flipped positive downward container of the
magnitude quotient. -/
def mixedDivRevUpBits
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
      right_exponent hlow hhigh) with sign := true }

/-- The sign-flipped down container decodes to the negated magnitude
quotient up value. -/
theorem mixedDivRevDown_decode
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
        (mixedDivRevDownBits E F k left right hrel left_exponent right_exponent
          hlow hhigh) =
      -decodePositiveNormal
        (divisionUpBits E F k left right hrel left_exponent
          right_exponent hlow hhigh) := by
  simp [decodeSigned, mixedDivRevDownBits, decodePositiveNormal]

/-- The sign-flipped up container decodes to the negated magnitude
quotient down value. -/
theorem mixedDivRevUp_decode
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
        (mixedDivRevUpBits E F k left right hrel left_exponent right_exponent
          hlow hhigh) =
      -decodePositiveNormal
        (divisionDownBits E F k left right hrel left_exponent
          right_exponent hlow hhigh) := by
  simp [decodeSigned, mixedDivRevUpBits, decodePositiveNormal]

/-- Outward enclosure for the exact quotient of a reversed mixed-sign
normal bit pattern pair (left positive, right negative) in one binade,
with the output binade supplied as a witness. -/
theorem binary64_mixed_sign_division_reversed_negative_outward
    (E F k : Nat) (left right : Bits)
    (_exponent_ge_one : 1 ≤ E)
    (_exponent_le_2044 : E ≤ 2044)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (hrel : F + k = 1023)
    (_left_sign : left.sign = false)
    (_right_sign : right.sign = true)
    (left_exponent : left.exponent = E)
    (right_exponent : right.exponent = E)
    (hlow : (2 ^ 52 : ℚ) ≤
      (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ)))
    (hhigh : (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ)) ≤ (2 ^ 53 : ℚ) - 1) :
    decodeSigned
        (mixedDivRevDownBits E F k left right hrel left_exponent right_exponent
          hlow hhigh) ≤
      decodeSigned left / decodeSigned right ∧
    decodeSigned left / decodeSigned right ≤
      decodeSigned
        (mixedDivRevUpBits E F k left right hrel left_exponent right_exponent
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
  have hquot : decodePositiveNormal left / (-decodePositiveNormal right)
      = -(decodePositiveNormal left / decodePositiveNormal right) := by ring
  rw [decodeSigned_of_sign_false left _left_sign,
    decodeSigned_of_sign_true right _right_sign,
    mixedDivRevDown_decode E F k left right hrel left_exponent right_exponent
      hlow hhigh,
    mixedDivRevUp_decode E F k left right hrel left_exponent right_exponent
      hlow hhigh,
    eup, edn, hquot]
  constructor <;> linarith

end Binary64

end IntvalpyKernel
