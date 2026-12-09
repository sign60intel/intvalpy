import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64PositiveNormalSubtraction

/-!
C4-strict slice 57 (G2): outward enclosure for the exact positive
difference of two same-binade positive normal binary64 bit patterns.

For positive inputs in one binade with `right.mantissa < left.mantissa`,
the signed difference `decodeSigned left - decodeSigned right` equals
the magnitude difference `mL - mR > 0`, so no operand swap and no sign
flip is needed: the statement restates the accepted positive-normal
subtraction core (`binary64_positive_normal_subtraction_outward`,
slice 3c2) through the identity sign bridge
(`decodeSigned_of_sign_false`). The output binade is supplied as a
checked witness `F` with `E = F + k`.

This covers only canonical positive normal inputs in one binade
(`1 ≤ E ≤ 2044`, both `sign = false`, `right.mantissa < left.mantissa`)
with a checked shifted-difference range
`2^52 ≤ (mL - mR) * 2^k ≤ 2^53 - 1`. It does not claim zero or negative
differences (slices 35 / G7a domain), the negative-operand case
(slice 3), mixed-sign arithmetic, multiplication, division,
cross-binade renormalization, an automatic policy for choosing the
output binade, IEEE rounding-mode conformance, overflow/underflow,
subnormal, NaN/Infinity, `fenv` or compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Outward enclosure for the exact positive difference of two
same-binade positive normal bit patterns, with the output binade
supplied as a witness. -/
theorem binary64_positive_same_binade_subtraction_positive_outward
    (E F k : Nat) (left right : Bits)
    (_exponent_ge_one : 1 ≤ E)
    (_exponent_le_2044 : E ≤ 2044)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (EF : E = F + k)
    (_left_sign : left.sign = false)
    (_right_sign : right.sign = false)
    (left_exponent : left.exponent = E)
    (right_exponent : right.exponent = E)
    (_left_mantissa_lt : left.mantissa < 2 ^ 52)
    (_right_mantissa_lt : right.mantissa < 2 ^ 52)
    (right_lt_left : right.mantissa < left.mantissa)
    (hlow : (2 ^ 52 : Nat) ≤ (left.mantissa - right.mantissa) * 2 ^ k)
    (hhigh : (left.mantissa - right.mantissa) * 2 ^ k ≤ (2 ^ 53 - 1 : Nat)) :
    decodePositiveNormal
        (subtractionDownBits E F k left right EF left_exponent
          right_exponent (Nat.le_of_lt right_lt_left) hlow hhigh) ≤
      decodeSigned left - decodeSigned right ∧
    decodeSigned left - decodeSigned right ≤
      decodePositiveNormal
        (subtractionUpBits E F k left right EF left_exponent
          right_exponent (Nat.le_of_lt right_lt_left) hlow hhigh) := by
  rw [decodeSigned_of_sign_false left _left_sign,
    decodeSigned_of_sign_false right _right_sign]
  exact binary64_positive_normal_subtraction_outward E F k left right
    _exponent_ge_one _exponent_le_2044 F_ge_one F_le_2045 EF
    _left_sign _right_sign left_exponent right_exponent
    _left_mantissa_lt _right_mantissa_lt (Nat.le_of_lt right_lt_left)
    hlow hhigh

end Binary64

end IntvalpyKernel
