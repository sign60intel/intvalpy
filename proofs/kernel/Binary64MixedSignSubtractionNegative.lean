import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64PositiveNormalAddition

/-!
C4-strict slice 11: mixed-sign subtraction, negative result.

For a negative left operand and a positive right operand in the same binade,
the exact difference is negative:

```text
(-a) - b = -(a + b) < 0
```

The magnitude sum is the accepted positive-normal addition core
(`binary64_positive_normal_addition_outward`) on the sign-stripped pair, and
the outward containers are its sign-flipped, order-swapped containers in
binade `E + 1`.

This covers only canonical mixed-sign normal inputs in one binade
(`1 ≤ E ≤ 2044`, left `sign = true`, right `sign = false`,
mantissas `< 2^52`). It does not claim the positive-result case, mixed-sign
addition, multiplication, division, cross-binade renormalization, IEEE
rounding-mode conformance, overflow/underflow, subnormal, NaN/Infinity,
`fenv` or compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Outward enclosure for the exact negative difference of a negative left
operand and a positive right operand in one binade. The containers are the
sign-flipped floor/ceil containers of the magnitude sum, reused from the
accepted positive-normal addition core. -/
theorem binary64_mixed_sign_subtraction_negative_outward
    (E : Nat) (left right : Bits)
    (_exponent_ge_one : 1 ≤ E)
    (_exponent_le_2044 : E ≤ 2044)
    (left_sign : left.sign = true)
    (right_sign : right.sign = false)
    (left_exponent : left.exponent = E)
    (right_exponent : right.exponent = E)
    (left_mantissa_lt : left.mantissa < 2 ^ 52)
    (right_mantissa_lt : right.mantissa < 2 ^ 52) :
    decodeSigned
        ({ (additionUpBits E { left with sign := false } { right with sign := false }
              left_exponent right_exponent left_mantissa_lt right_mantissa_lt) with sign := true }) ≤
      decodeSigned left - decodeSigned right ∧
    decodeSigned left - decodeSigned right ≤
      decodeSigned
        ({ (additionDownBits E { left with sign := false } { right with sign := false }
              left_exponent right_exponent left_mantissa_lt right_mantissa_lt) with sign := true }) := by
  have hleft : decodeSigned left = -decodePositiveNormal left :=
    decodeSigned_of_sign_true left left_sign
  have hright : decodeSigned right = decodePositiveNormal right :=
    decodeSigned_of_sign_false right right_sign
  have henc := binary64_positive_normal_addition_outward E { left with sign := false } { right with sign := false }
    _exponent_ge_one _exponent_le_2044 (by simp) (by simp)
    left_exponent right_exponent left_mantissa_lt right_mantissa_lt
  -- henc: addDown ≤ magL + magR ≤ addUp.
  have hdown_eq : decodeSigned { (additionUpBits E { left with sign := false } { right with sign := false }
      left_exponent right_exponent left_mantissa_lt right_mantissa_lt) with sign := true } =
      -decodePositiveNormal (additionUpBits E { left with sign := false } { right with sign := false }
        left_exponent right_exponent left_mantissa_lt right_mantissa_lt) := by
    apply decodeSigned_of_sign_true
    rfl
  have hup_eq : decodeSigned { (additionDownBits E { left with sign := false } { right with sign := false }
      left_exponent right_exponent left_mantissa_lt right_mantissa_lt) with sign := true } =
      -decodePositiveNormal (additionDownBits E { left with sign := false } { right with sign := false }
        left_exponent right_exponent left_mantissa_lt right_mantissa_lt) := by
    apply decodeSigned_of_sign_true
    rfl
  rw [hleft, hright, hdown_eq, hup_eq]
  rw [show (-decodePositiveNormal left) - decodePositiveNormal right = -(decodePositiveNormal left + decodePositiveNormal right) by ring]
  constructor
  · exact neg_le_neg henc.2
  · exact neg_le_neg henc.1

end Binary64

end IntvalpyKernel
