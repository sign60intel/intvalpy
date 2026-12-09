import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64PositiveNormalAddition

/-!
C4-strict slice 56 (G1): outward enclosure for the exact sum of two
same-binade positive normal binary64 bit patterns.

For two positive normal patterns with a shared input exponent `E`, the
exact sum is enclosed in the next binade `E + 1` by the canonical
positive floor/ceil containers. The statement restates the accepted
WP-3 core `binary64_positive_normal_addition_outward` (slice 3c1) with a
Python-checkable certificate: the sign bridge is the identity
(`decodeSigned_of_sign_false`), so no container swap is needed — down
holds the magnitude floor, up holds the magnitude ceil.

This covers only canonical positive normal inputs in one binade
(`1 ≤ E ≤ 2044`, both `sign = false`, mantissas `< 2^52`). It does not
claim the negative-operand case (slice 1), mixed-sign arithmetic,
subtraction, multiplication, division, cross-binade renormalization, an
automatic policy for choosing the output binade, IEEE rounding-mode
conformance, overflow/underflow, subnormal, NaN/Infinity, `fenv` or
compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Outward enclosure for the exact sum of two same-binade positive
normal bit patterns. The returned patterns live in binade `E + 1`
with `sign = false`. -/
theorem binary64_positive_same_binade_addition_outward
    (E : Nat) (left right : Bits)
    (_exponent_ge_one : 1 ≤ E)
    (_exponent_le_2044 : E ≤ 2044)
    (_left_sign : left.sign = false)
    (_right_sign : right.sign = false)
    (left_exponent : left.exponent = E)
    (right_exponent : right.exponent = E)
    (left_mantissa_lt : left.mantissa < 2 ^ 52)
    (right_mantissa_lt : right.mantissa < 2 ^ 52) :
    decodePositiveNormal
        (additionDownBits E left right left_exponent right_exponent
          left_mantissa_lt right_mantissa_lt) ≤
      decodeSigned left + decodeSigned right ∧
    decodeSigned left + decodeSigned right ≤
      decodePositiveNormal
        (additionUpBits E left right left_exponent right_exponent
          left_mantissa_lt right_mantissa_lt) := by
  rw [decodeSigned_of_sign_false left _left_sign,
    decodeSigned_of_sign_false right _right_sign]
  exact binary64_positive_normal_addition_outward E left right
    _exponent_ge_one _exponent_le_2044 _left_sign _right_sign
    left_exponent right_exponent left_mantissa_lt right_mantissa_lt

end Binary64

end IntvalpyKernel
