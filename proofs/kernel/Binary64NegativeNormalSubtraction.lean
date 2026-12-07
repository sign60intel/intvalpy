import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64PositiveNormalSubtraction

/-!
C4-strict slice 2: outward enclosure for the exact difference of two
negative normal binary64 bit patterns in the same binade, for the
nonpositive-result case.

For negative inputs, `decodeSigned left - decodeSigned right`
equals `-(mL - mR)` where `mL`, `mR` are the magnitudes. When
`mR ≤ mL` the signed result is nonpositive and negation symmetry
applies: reuse the accepted positive-normal subtraction core
(`subtraction_scaled_nonneg`, `subtraction_scaled_le`, slice 3b
rounding) on the magnitude difference, then negate and swap the
containers. The positive-result case (`mL < mR`) reduces to the
positive core with swapped roles and is a separate slice.

This covers only canonical negative normal inputs in one binade
(`1 ≤ E ≤ 2044`, `sign = true`, mantissas `< 2^52`) with
`right.mantissa ≤ left.mantissa` and a checked shifted-difference
range. It does not claim positive-result differences, mixed-sign
arithmetic, multiplication, division, cross-binade renormalization,
IEEE rounding-mode conformance, overflow/underflow, subnormal,
NaN/Infinity, `fenv` or compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Downward closure bits for a nonpositive difference of two same-binade
negative patterns: the sign-flipped positive upward container. -/
def negSubDownBits
    (E F k : Nat) (left right : Bits)
    (EF : E = F + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (right_le_left : right.mantissa ≤ left.mantissa)
    (hlow : (2 ^ 52 : Nat) ≤ (left.mantissa - right.mantissa) * 2 ^ k)
    (hhigh : (left.mantissa - right.mantissa) * 2 ^ k ≤ (2 ^ 53 - 1 : Nat)) :
    Bits :=
  { (subtractionUpBits E F k left right EF left_exponent right_exponent
      right_le_left hlow hhigh) with sign := true }

/-- Upward closure bits for a nonpositive difference of two same-binade
negative patterns: the sign-flipped positive downward container. -/
def negSubUpBits
    (E F k : Nat) (left right : Bits)
    (EF : E = F + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (right_le_left : right.mantissa ≤ left.mantissa)
    (hlow : (2 ^ 52 : Nat) ≤ (left.mantissa - right.mantissa) * 2 ^ k)
    (hhigh : (left.mantissa - right.mantissa) * 2 ^ k ≤ (2 ^ 53 - 1 : Nat)) :
    Bits :=
  { (subtractionDownBits E F k left right EF left_exponent right_exponent
      right_le_left hlow hhigh) with sign := true }

/-- The negated down container decodes to the negated positive up value. -/
theorem negSubDown_decode
    (E F k : Nat) (left right : Bits)
    (EF : E = F + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (right_le_left : right.mantissa ≤ left.mantissa)
    (hlow : (2 ^ 52 : Nat) ≤ (left.mantissa - right.mantissa) * 2 ^ k)
    (hhigh : (left.mantissa - right.mantissa) * 2 ^ k ≤ (2 ^ 53 - 1 : Nat)) :
    decodeSigned
        (negSubDownBits E F k left right EF left_exponent right_exponent
          right_le_left hlow hhigh) =
      -decodePositiveNormal
        (subtractionUpBits E F k left right EF left_exponent right_exponent
          right_le_left hlow hhigh) := by
  simp [decodeSigned, negSubDownBits, decodePositiveNormal]

/-- The negated up container decodes to the negated positive down value. -/
theorem negSubUp_decode
    (E F k : Nat) (left right : Bits)
    (EF : E = F + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (right_le_left : right.mantissa ≤ left.mantissa)
    (hlow : (2 ^ 52 : Nat) ≤ (left.mantissa - right.mantissa) * 2 ^ k)
    (hhigh : (left.mantissa - right.mantissa) * 2 ^ k ≤ (2 ^ 53 - 1 : Nat)) :
    decodeSigned
        (negSubUpBits E F k left right EF left_exponent right_exponent
          right_le_left hlow hhigh) =
      -decodePositiveNormal
        (subtractionDownBits E F k left right EF left_exponent right_exponent
          right_le_left hlow hhigh) := by
  simp [decodeSigned, negSubUpBits, decodePositiveNormal]

/-- Outward enclosure for the exact nonpositive difference of two negative
normal bit patterns in one binade, with the output binade supplied as a
witness. -/
theorem binary64_negative_normal_subtraction_outward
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
    (right_le_left : right.mantissa ≤ left.mantissa)
    (hlow : (2 ^ 52 : Nat) ≤ (left.mantissa - right.mantissa) * 2 ^ k)
    (hhigh : (left.mantissa - right.mantissa) * 2 ^ k ≤ (2 ^ 53 - 1 : Nat)) :
    decodeSigned
        (negSubDownBits E F k left right EF left_exponent right_exponent
          right_le_left hlow hhigh) ≤
      decodeSigned left - decodeSigned right ∧
    decodeSigned left - decodeSigned right ≤
      decodeSigned
        (negSubUpBits E F k left right EF left_exponent right_exponent
          right_le_left hlow hhigh) := by
  obtain ⟨hlo, hhi⟩ :=
    binary64_positive_normal_outward_rounding F
      (decodePositiveNormal left - decodePositiveNormal right)
      F_ge_one F_le_2045
      (subtraction_scaled_nonneg E F k left right EF left_exponent
        right_exponent right_le_left hlow)
      (subtraction_scaled_le E F k left right EF left_exponent
        right_exponent right_le_left hhigh)
  have eup : decodePositiveNormal
        (subtractionUpBits E F k left right EF left_exponent right_exponent
          right_le_left hlow hhigh) =
      decodePositiveNormal
        (roundUpPositiveNormal F
          (decodePositiveNormal left - decodePositiveNormal right)
          (subtraction_scaled_nonneg E F k left right EF left_exponent
            right_exponent right_le_left hlow)
          (subtraction_scaled_le E F k left right EF left_exponent
            right_exponent right_le_left hhigh)) := rfl
  have edn : decodePositiveNormal
        (subtractionDownBits E F k left right EF left_exponent right_exponent
          right_le_left hlow hhigh) =
      decodePositiveNormal
        (roundDownPositiveNormal F
          (decodePositiveNormal left - decodePositiveNormal right)
          (subtraction_scaled_nonneg E F k left right EF left_exponent
            right_exponent right_le_left hlow)
          (subtraction_scaled_le E F k left right EF left_exponent
            right_exponent right_le_left hhigh)) := rfl
  rw [decodeSigned_of_sign_true left _left_sign,
    decodeSigned_of_sign_true right _right_sign,
    negSubDown_decode E F k left right EF left_exponent right_exponent
      right_le_left hlow hhigh,
    negSubUp_decode E F k left right EF left_exponent right_exponent
      right_le_left hlow hhigh,
    eup, edn]
  constructor <;> linarith

end Binary64

end IntvalpyKernel
