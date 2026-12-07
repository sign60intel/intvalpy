import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64PositiveNormalSubtraction

/-!
C4-strict slice 3: outward enclosure for the exact difference of two
negative normal binary64 bit patterns in the same binade, for the
positive-result case.

For negative inputs, `decodeSigned left - decodeSigned right`
equals `mR - mL` where `mL`, `mR` are the magnitudes. When
`mL < mR` the signed result is positive, so no sign flip is needed:
swap the operand roles and reuse the accepted positive-normal
subtraction core (`subtraction_scaled_nonneg`,
`subtraction_scaled_le`, slice 3b rounding) on the magnitude
difference `mR - mL`. The nonpositive-result case (`mR ≤ mL`) is
covered by the separate C4-strict slice 2 theorem.

This covers only canonical negative normal inputs in one binade
(`1 ≤ E ≤ 2044`, `sign = true`, mantissas `< 2^52`) with
`left.mantissa < right.mantissa` and a checked shifted-difference
range. It does not claim zero or nonpositive differences, mixed-sign
arithmetic, multiplication, division, cross-binade renormalization,
IEEE rounding-mode conformance, overflow/underflow, subnormal,
NaN/Infinity, `fenv` or compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Downward closure bits for a positive difference of two same-binade
negative patterns: the positive downward container on the swapped pair. -/
def negSubPosDownBits
    (E F k : Nat) (left right : Bits)
    (EF : E = F + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (left_lt_right : left.mantissa < right.mantissa)
    (hlow : (2 ^ 52 : Nat) ≤ (right.mantissa - left.mantissa) * 2 ^ k)
    (hhigh : (right.mantissa - left.mantissa) * 2 ^ k ≤ (2 ^ 53 - 1 : Nat)) :
    Bits :=
  { (subtractionDownBits E F k right left EF right_exponent left_exponent
      (Nat.le_of_lt left_lt_right) hlow hhigh) with sign := false }

/-- Upward closure bits for a positive difference of two same-binade
negative patterns: the positive upward container on the swapped pair. -/
def negSubPosUpBits
    (E F k : Nat) (left right : Bits)
    (EF : E = F + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (left_lt_right : left.mantissa < right.mantissa)
    (hlow : (2 ^ 52 : Nat) ≤ (right.mantissa - left.mantissa) * 2 ^ k)
    (hhigh : (right.mantissa - left.mantissa) * 2 ^ k ≤ (2 ^ 53 - 1 : Nat)) :
    Bits :=
  { (subtractionUpBits E F k right left EF right_exponent left_exponent
      (Nat.le_of_lt left_lt_right) hlow hhigh) with sign := false }

/-- The positive down container decodes to the swapped positive down value. -/
theorem negSubPosDown_decode
    (E F k : Nat) (left right : Bits)
    (EF : E = F + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (left_lt_right : left.mantissa < right.mantissa)
    (hlow : (2 ^ 52 : Nat) ≤ (right.mantissa - left.mantissa) * 2 ^ k)
    (hhigh : (right.mantissa - left.mantissa) * 2 ^ k ≤ (2 ^ 53 - 1 : Nat)) :
    decodeSigned
        (negSubPosDownBits E F k left right EF left_exponent right_exponent
          left_lt_right hlow hhigh) =
      decodePositiveNormal
        (subtractionDownBits E F k right left EF right_exponent left_exponent
          (Nat.le_of_lt left_lt_right) hlow hhigh) := by
  simp [decodeSigned, negSubPosDownBits, decodePositiveNormal]

/-- The positive up container decodes to the swapped positive up value. -/
theorem negSubPosUp_decode
    (E F k : Nat) (left right : Bits)
    (EF : E = F + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (left_lt_right : left.mantissa < right.mantissa)
    (hlow : (2 ^ 52 : Nat) ≤ (right.mantissa - left.mantissa) * 2 ^ k)
    (hhigh : (right.mantissa - left.mantissa) * 2 ^ k ≤ (2 ^ 53 - 1 : Nat)) :
    decodeSigned
        (negSubPosUpBits E F k left right EF left_exponent right_exponent
          left_lt_right hlow hhigh) =
      decodePositiveNormal
        (subtractionUpBits E F k right left EF right_exponent left_exponent
          (Nat.le_of_lt left_lt_right) hlow hhigh) := by
  simp [decodeSigned, negSubPosUpBits, decodePositiveNormal]

/-- Outward enclosure for the exact positive difference of two negative
normal bit patterns in one binade, with the output binade supplied as a
witness. -/
theorem binary64_negative_normal_subtraction_positive_outward
    (E F k : Nat) (left right : Bits)
    (_exponent_ge_one : 1 ≤ E)
    (_exponent_le_2044 : E ≤ 2044)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (EF : E = F + k)
    (_left_sign : left.sign = true)
    (_right_sign : right.sign = true)
    (left_exponent : left.exponent = E)
    (right_exponent : right.exponent = E)
    (left_lt_right : left.mantissa < right.mantissa)
    (hlow : (2 ^ 52 : Nat) ≤ (right.mantissa - left.mantissa) * 2 ^ k)
    (hhigh : (right.mantissa - left.mantissa) * 2 ^ k ≤ (2 ^ 53 - 1 : Nat)) :
    decodeSigned
        (negSubPosDownBits E F k left right EF left_exponent right_exponent
          left_lt_right hlow hhigh) ≤
      decodeSigned left - decodeSigned right ∧
    decodeSigned left - decodeSigned right ≤
      decodeSigned
        (negSubPosUpBits E F k left right EF left_exponent right_exponent
          left_lt_right hlow hhigh) := by
  have hleft_le_right : left.mantissa ≤ right.mantissa :=
    Nat.le_of_lt left_lt_right
  obtain ⟨hlo, hhi⟩ :=
    binary64_positive_normal_outward_rounding F
      (decodePositiveNormal right - decodePositiveNormal left)
      F_ge_one F_le_2045
      (subtraction_scaled_nonneg E F k right left EF right_exponent
        left_exponent hleft_le_right hlow)
      (subtraction_scaled_le E F k right left EF right_exponent
        left_exponent hleft_le_right hhigh)
  have eup : decodePositiveNormal
        (subtractionUpBits E F k right left EF right_exponent left_exponent
          hleft_le_right hlow hhigh) =
      decodePositiveNormal
        (roundUpPositiveNormal F
          (decodePositiveNormal right - decodePositiveNormal left)
          (subtraction_scaled_nonneg E F k right left EF right_exponent
            left_exponent hleft_le_right hlow)
          (subtraction_scaled_le E F k right left EF right_exponent
            left_exponent hleft_le_right hhigh)) := rfl
  have edn : decodePositiveNormal
        (subtractionDownBits E F k right left EF right_exponent left_exponent
          hleft_le_right hlow hhigh) =
      decodePositiveNormal
        (roundDownPositiveNormal F
          (decodePositiveNormal right - decodePositiveNormal left)
          (subtraction_scaled_nonneg E F k right left EF right_exponent
            left_exponent hleft_le_right hlow)
          (subtraction_scaled_le E F k right left EF right_exponent
            left_exponent hleft_le_right hhigh)) := rfl
  rw [decodeSigned_of_sign_true left _left_sign,
    decodeSigned_of_sign_true right _right_sign,
    negSubPosDown_decode E F k left right EF left_exponent right_exponent
      left_lt_right hlow hhigh,
    negSubPosUp_decode E F k left right EF left_exponent right_exponent
      left_lt_right hlow hhigh,
    eup, edn]
  constructor <;> linarith

end Binary64

end IntvalpyKernel
