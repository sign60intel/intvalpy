import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64PositiveNormalAddition

/-!
C4-strict slice 9: mixed-sign subtraction, positive result.

For a positive left operand and a negative right operand in the same binade,
the exact difference is positive:

```text
a - (-b) = a + b > 0
```

The magnitude sum is the accepted positive-normal addition core
(`binary64_positive_normal_addition_outward`) on the sign-stripped pair, so
the outward containers are the positive floor/ceil containers of that sum in
binade `E + 1`, with no sign flip.

This covers only canonical mixed-sign normal inputs in one binade
(`1 ≤ E ≤ 2044`, left `sign = false`, right `sign = true`,
mantissas `< 2^52`). It does not claim the nonpositive-result case, mixed-
sign addition, multiplication, division, cross-binade renormalization,
IEEE rounding-mode conformance, overflow/underflow, subnormal, NaN/Infinity,
`fenv` or compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Outward enclosure for the exact positive difference of a positive left
operand and a negative right operand in one binade. The containers are the
positive floor/ceil containers of the magnitude sum, reused from the accepted
positive-normal addition core. -/
theorem binary64_mixed_sign_subtraction_positive_outward
    (E : Nat) (left right : Bits)
    (_exponent_ge_one : 1 ≤ E)
    (_exponent_le_2044 : E ≤ 2044)
    (left_sign : left.sign = false)
    (right_sign : right.sign = true)
    (left_exponent : left.exponent = E)
    (right_exponent : right.exponent = E)
    (left_mantissa_lt : left.mantissa < 2 ^ 52)
    (right_mantissa_lt : right.mantissa < 2 ^ 52) :
    decodePositiveNormal
        (additionDownBits E left right left_exponent right_exponent
          left_mantissa_lt right_mantissa_lt) ≤
      decodeSigned left - decodeSigned right ∧
    decodeSigned left - decodeSigned right ≤
      decodePositiveNormal
        (additionUpBits E left right left_exponent right_exponent
          left_mantissa_lt right_mantissa_lt) := by
  let rightPos : Bits := { right with sign := false }
  have hrightPos_exp : rightPos.exponent = E := right_exponent
  have hrightPos_mag : decodePositiveNormal rightPos = decodePositiveNormal right := rfl
  have hleft : decodeSigned left = decodePositiveNormal left :=
    decodeSigned_of_sign_false left left_sign
  have hright : decodeSigned right = -decodePositiveNormal right :=
    decodeSigned_of_sign_true right right_sign
  have henc := binary64_positive_normal_addition_outward E left rightPos
    _exponent_ge_one _exponent_le_2044 left_sign (by simp [rightPos])
    left_exponent hrightPos_exp left_mantissa_lt right_mantissa_lt
  rw [hrightPos_mag] at henc
  have hlo := henc.1
  have hhi := henc.2
  rw [hleft, hright]
  rw [sub_neg_eq_add]
  constructor
  · exact hlo
  · exact hhi

end Binary64

end IntvalpyKernel
