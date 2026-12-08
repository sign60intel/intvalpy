import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64PositiveNormalSubtraction

/-!
C4-strict slice 34: mixed-sign addition, reversed orientation, nonpositive
result.

For a positive left operand and a negative right operand in the same binade
with `left.mantissa ≤ right.mantissa`, the exact sum is nonpositive:

```text
mL + (-mR) = -(mR - mL) ≤ 0
```

The magnitude difference is the accepted positive-normal subtraction core
(`binary64_positive_normal_subtraction_outward`) on the swapped
sign-stripped pair `(right, left)`, and the outward containers are its
sign-flipped, order-swapped containers (down is the negation of the upward
magnitude container).

The equality case (`left.mantissa = right.mantissa`) is the exact zero
difference covered by slice 6; it is not part of this slice's checked
shifted-difference range.

This covers only canonical mixed-sign normal inputs in one binade
(`1 ≤ E ≤ 2044`, left `sign = false`, right `sign = true`,
mantissas `< 2^52`) with `left.mantissa ≤ right.mantissa` and a checked
output-binade witness `E = F + k` and a checked shifted-difference range.
It does not claim the positive-result case (slice 33), the left-negative
orientation (slices 7–8), mixed-sign subtraction, multiplication, division,
cross-binade renormalization, IEEE rounding-mode conformance,
overflow/underflow, subnormal, NaN/Infinity, `fenv` or compiled
conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Downward (more negative) closure bits: sign-flipped upward magnitude
container. -/
def mixedAddReversedNonposDownBits
    (E F k : Nat) (left right : Bits)
    (EF : E = F + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (left_le_right : left.mantissa ≤ right.mantissa)
    (hlow : (2 ^ 52 : Nat) ≤ (right.mantissa - left.mantissa) * 2 ^ k)
    (hhigh : (right.mantissa - left.mantissa) * 2 ^ k ≤ (2 ^ 53 - 1 : Nat)) : Bits :=
  { (subtractionUpBits E F k right left EF right_exponent left_exponent
      left_le_right hlow hhigh) with sign := true }

/-- Upward (less negative) closure bits: sign-flipped downward magnitude
container. -/
def mixedAddReversedNonposUpBits
    (E F k : Nat) (left right : Bits)
    (EF : E = F + k)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (left_le_right : left.mantissa ≤ right.mantissa)
    (hlow : (2 ^ 52 : Nat) ≤ (right.mantissa - left.mantissa) * 2 ^ k)
    (hhigh : (right.mantissa - left.mantissa) * 2 ^ k ≤ (2 ^ 53 - 1 : Nat)) : Bits :=
  { (subtractionDownBits E F k right left EF right_exponent left_exponent
      left_le_right hlow hhigh) with sign := true }

/-- Outward enclosure for the exact nonpositive sum of a positive left
operand and a negative right operand in one binade, with the output binade
supplied as a witness. -/
theorem binary64_mixed_sign_addition_reversed_nonpositive_outward
    (E F k : Nat) (left right : Bits)
    (_exponent_ge_one : 1 ≤ E)
    (_exponent_le_2044 : E ≤ 2044)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (EF : E = F + k)
    (left_sign : left.sign = false)
    (right_sign : right.sign = true)
    (left_exponent : left.exponent = E)
    (right_exponent : right.exponent = E)
    (_left_mantissa_lt : left.mantissa < 2 ^ 52)
    (_right_mantissa_lt : right.mantissa < 2 ^ 52)
    (left_le_right : left.mantissa ≤ right.mantissa)
    (hlow : (2 ^ 52 : Nat) ≤ (right.mantissa - left.mantissa) * 2 ^ k)
    (hhigh : (right.mantissa - left.mantissa) * 2 ^ k ≤ (2 ^ 53 - 1 : Nat)) :
    decodeSigned
        (mixedAddReversedNonposDownBits E F k left right EF left_exponent right_exponent
          left_le_right hlow hhigh) ≤
      decodeSigned left + decodeSigned right ∧
    decodeSigned left + decodeSigned right ≤
      decodeSigned
        (mixedAddReversedNonposUpBits E F k left right EF left_exponent right_exponent
          left_le_right hlow hhigh) := by
  let leftPos : Bits := { left with sign := false }
  let rightPos : Bits := { right with sign := false }
  have hleftPos_exp : leftPos.exponent = E := left_exponent
  have hrightPos_exp : rightPos.exponent = E := right_exponent
  have hleftPos_mag : decodePositiveNormal leftPos = decodePositiveNormal left := rfl
  have hrightPos_mag : decodePositiveNormal rightPos = decodePositiveNormal right := rfl
  have hleft : decodeSigned left = decodePositiveNormal left :=
    decodeSigned_of_sign_false left left_sign
  have hright : decodeSigned right = -decodePositiveNormal right :=
    decodeSigned_of_sign_true right right_sign
  have henc := binary64_positive_normal_subtraction_outward E F k rightPos leftPos
    _exponent_ge_one _exponent_le_2044 F_ge_one F_le_2045 EF
    (by simp [rightPos]) (by simp [leftPos])
    hrightPos_exp hleftPos_exp
    _right_mantissa_lt _left_mantissa_lt left_le_right hlow hhigh
  rw [hleftPos_mag, hrightPos_mag] at henc
  -- henc: downPos ≤ D ≤ upPos where D = magR - magL.
  let downBits := mixedAddReversedNonposDownBits E F k left right EF left_exponent
    right_exponent left_le_right hlow hhigh
  let upBits := mixedAddReversedNonposUpBits E F k left right EF left_exponent
    right_exponent left_le_right hlow hhigh
  let downPos := subtractionDownBits E F k right left EF right_exponent
    left_exponent left_le_right hlow hhigh
  let upPos := subtractionUpBits E F k right left EF right_exponent
    left_exponent left_le_right hlow hhigh
  have hdown_eq : decodeSigned downBits = -decodePositiveNormal upPos := by
    simp [decodeSigned, downBits, mixedAddReversedNonposDownBits, upPos, subtractionUpBits, roundUpPositiveNormal, encodeMantissa, decodePositiveNormal]
  have hup_eq : decodeSigned upBits = -decodePositiveNormal downPos := by
    simp [decodeSigned, upBits, mixedAddReversedNonposUpBits, downPos, subtractionDownBits, roundDownPositiveNormal, encodeMantissa, decodePositiveNormal]
  have hlo : -decodePositiveNormal upPos ≤ -(decodePositiveNormal right - decodePositiveNormal left) := by
    exact neg_le_neg henc.2
  have hhi : -(decodePositiveNormal right - decodePositiveNormal left) ≤ -decodePositiveNormal downPos := by
    exact neg_le_neg henc.1
  rw [hleft, hright, hdown_eq, hup_eq]
  constructor
  · linarith [hlo]
  · linarith [hhi]

end Binary64

end IntvalpyKernel
