import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64PositiveNormalDivision

/-!
C4-strict slice 59 (G4): outward enclosure for the exact quotient of two
same-binade positive normal binary64 bit patterns.

For positive inputs in one binade, the signed quotient
`decodeSigned left / decodeSigned right` equals the magnitude quotient
`mL / mR > 0`, so no sign flip or swap is needed: the statement restates
the accepted positive-normal division core
(`binary64_positive_normal_division_outward`, slice 3c4) through the
identity sign bridge (`decodeSigned_of_sign_false`). The output binade
is supplied as a checked witness `F` with `F + k = 1023`.

This covers only canonical positive normal inputs in one binade
(`1 ≤ E ≤ 2044`, both `sign = false`, mantissas `< 2^52`) with a checked
output-binade witness `F + k = 1023` and a checked rational
shifted-quotient range `2^52 ≤ 2^(52+k) * (mL / mR) ≤ 2^53 - 1`. It does
not claim the negative-operand case (slice 5), mixed-sign division,
multiplication, addition, subtraction, division by zero, improper
denominators, cross-binade renormalization, exact-quotient
representability, an automatic policy for choosing the output binade,
IEEE rounding-mode conformance, overflow/underflow, subnormal,
NaN/Infinity, `fenv` or compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Outward enclosure for the exact quotient of two same-binade positive
normal bit patterns, with the output binade supplied as a witness. -/
theorem binary64_positive_same_binade_division_outward
    (E F k : Nat) (left right : Bits)
    (_exponent_ge_one : 1 ≤ E)
    (_exponent_le_2044 : E ≤ 2044)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (hrel : F + k = 1023)
    (_left_sign : left.sign = false)
    (_right_sign : right.sign = false)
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
    decodePositiveNormal
        (divisionDownBits E F k left right hrel left_exponent
          right_exponent hlow hhigh) ≤
      decodeSigned left / decodeSigned right ∧
    decodeSigned left / decodeSigned right ≤
      decodePositiveNormal
        (divisionUpBits E F k left right hrel left_exponent
          right_exponent hlow hhigh) := by
  rw [decodeSigned_of_sign_false left _left_sign,
    decodeSigned_of_sign_false right _right_sign]
  exact binary64_positive_normal_division_outward E F k left right
    _exponent_ge_one _exponent_le_2044 F_ge_one F_le_2045 hrel
    _left_sign _right_sign left_exponent right_exponent
    _left_mantissa_lt _right_mantissa_lt hlow hhigh

end Binary64

end IntvalpyKernel
