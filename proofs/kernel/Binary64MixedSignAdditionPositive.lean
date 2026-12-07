import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64PositiveNormalSubtraction

/-!
C4-strict slice 7: mixed-sign addition, positive result.

For a negative left operand and a positive right operand in the same binade
with `left.mantissa < right.mantissa`, the exact sum is positive:

```text
(-mL) + mR = mR - mL > 0
```

The magnitude difference is exactly the accepted positive-normal subtraction
core (`binary64_positive_normal_subtraction_outward`) on the sign-stripped
pair `(right, left)`, so the outward containers are the positive floor/ceil
containers of that difference, with no sign flip.

This covers only canonical mixed-sign normal inputs in one binade
(`1 ≤ E ≤ 2044`, left `sign = true`, right `sign = false`,
mantissas `< 2^52`) with `left.mantissa < right.mantissa` and a checked
output-binade witness `E = F + k` and a checked shifted-difference range.
It does not claim the nonpositive-result case (separate slice), mixed-sign
subtraction, multiplication, division, cross-binade renormalization,
IEEE rounding-mode conformance, overflow/underflow, subnormal, NaN/Infinity,
`fenv` or compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Outward enclosure for the exact positive sum of a negative left operand
and a positive right operand in one binade, with the output binade supplied
as a witness. The containers are the positive floor/ceil containers of the
magnitude difference `right - left`, reused from the accepted positive-normal
subtraction core. -/
theorem binary64_mixed_sign_addition_positive_outward
    (E F k : Nat) (left right : Bits)
    (_exponent_ge_one : 1 ≤ E)
    (_exponent_le_2044 : E ≤ 2044)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (EF : E = F + k)
    (left_sign : left.sign = true)
    (right_sign : right.sign = false)
    (left_exponent : left.exponent = E)
    (right_exponent : right.exponent = E)
    (_left_mantissa_lt : left.mantissa < 2 ^ 52)
    (_right_mantissa_lt : right.mantissa < 2 ^ 52)
    (left_lt_right : left.mantissa < right.mantissa)
    (hlow : (2 ^ 52 : Nat) ≤ (right.mantissa - left.mantissa) * 2 ^ k)
    (hhigh : (right.mantissa - left.mantissa) * 2 ^ k ≤ (2 ^ 53 - 1 : Nat)) :
    decodeSigned
        (subtractionDownBits E F k right left EF right_exponent left_exponent
          (Nat.le_of_lt left_lt_right) hlow hhigh) ≤
      decodeSigned left + decodeSigned right ∧
    decodeSigned left + decodeSigned right ≤
      decodeSigned
        (subtractionUpBits E F k right left EF right_exponent left_exponent
          (Nat.le_of_lt left_lt_right) hlow hhigh) := by
  let leftPos : Bits := { left with sign := false }
  let rightPos : Bits := { right with sign := false }
  have hleftPos_exp : leftPos.exponent = E := left_exponent
  have hrightPos_exp : rightPos.exponent = E := right_exponent
  have hleftPos_mag : decodePositiveNormal leftPos = decodePositiveNormal left := rfl
  have hrightPos_mag : decodePositiveNormal rightPos = decodePositiveNormal right := rfl
  have hleft : decodeSigned left = -decodePositiveNormal left :=
    decodeSigned_of_sign_true left left_sign
  have hright : decodeSigned right = decodePositiveNormal right :=
    decodeSigned_of_sign_false right right_sign
  have henc := binary64_positive_normal_subtraction_outward E F k rightPos leftPos
    _exponent_ge_one _exponent_le_2044 F_ge_one F_le_2045 EF
    (by simp [rightPos]) (by simp [leftPos])
    hrightPos_exp hleftPos_exp
    _right_mantissa_lt _left_mantissa_lt (Nat.le_of_lt left_lt_right) hlow hhigh
  rw [hleftPos_mag, hrightPos_mag] at henc
  let downBits := subtractionDownBits E F k right left EF right_exponent left_exponent
    (Nat.le_of_lt left_lt_right) hlow hhigh
  let upBits := subtractionUpBits E F k right left EF right_exponent left_exponent
    (Nat.le_of_lt left_lt_right) hlow hhigh
  have hdown_eq : decodeSigned downBits = decodePositiveNormal downBits := by
    apply decodeSigned_of_sign_false
    dsimp [downBits, subtractionDownBits, roundDownPositiveNormal, encodeMantissa]
  have hup_eq : decodeSigned upBits = decodePositiveNormal upBits := by
    apply decodeSigned_of_sign_false
    dsimp [upBits, subtractionUpBits, roundUpPositiveNormal, encodeMantissa]
  have hlo : decodePositiveNormal downBits ≤ decodePositiveNormal right - decodePositiveNormal left :=
    henc.1
  have hhi : decodePositiveNormal right - decodePositiveNormal left ≤ decodePositiveNormal upBits :=
    henc.2
  rw [hleft, hright, hdown_eq, hup_eq]
  constructor
  · linarith [hlo]
  · linarith [hhi]

end Binary64

end IntvalpyKernel
