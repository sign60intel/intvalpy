import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64CrossBinadeNegativeAddition

/-!
C4-strict slice 51: automatic binade selection for cross-binade
neg/neg addition.

For two negative normal binary64 patterns with (possibly different)
exponents `E1`, `E2` and a derived output binade `F`, the exact sum
`(-mL) + (-mR) = -(mL + mR)` is enclosed by the sign-flipped
order-swapped negative containers in binade `F`, provided the scaled
mantissa of the magnitude sum lies in the declared range.

The `automatic` in the name lives at the checker level: the Python
certificate checker reads `F` from the containers' exponent field and
verifies both containers agree (`output_exponent_consistent`) instead of
taking a separate `output_exponent` witness input. The Lean statement
takes `F` with the same scaled-mantissa range hypotheses as slice 36,
whose neg/neg addition theorem this mirrors (exactly as slice 15
restates the slice-10 core with derived-F checking in Python).

This covers only canonical negative normal inputs (`1 ≤ E1, E2 ≤ 2044`,
both `sign = true`, mantissas `< 2^52`) with `1 ≤ F ≤ 2045` and a checked
scaled-mantissa range `0 ≤ scaledMantissa F (magL + magR) ≤ 2^52 - 1`. It
does not claim the positive-operand case (slice 15), same-binade-only
neg/neg addition, auto neg/neg subtraction, multiplication, division,
mixed-sign operations, an automatic policy for choosing `F` beyond the
checked range, IEEE rounding-mode conformance, overflow/underflow,
subnormal, NaN/Infinity, `fenv` or compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Outward enclosure for the exact sum of two negative normal bit
patterns in (possibly different) input binades, with a derived output
binade `F`. The containers are the sign-flipped order-swapped negative
containers of the magnitude sum, reused from the accepted cross-binade
negative-addition core. -/
theorem binary64_automatic_binade_negative_addition_outward
    (E1 E2 F : Nat) (left right : Bits)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (left_sign : left.sign = true)
    (right_sign : right.sign = true)
    (left_exponent : left.exponent = E1)
    (right_exponent : right.exponent = E2)
    (left_mantissa_lt : left.mantissa < 2 ^ 52)
    (right_mantissa_lt : right.mantissa < 2 ^ 52)
    (scaled_nonneg : 0 ≤ scaledMantissa F (decodePositiveNormal left + decodePositiveNormal right))
    (scaled_le : scaledMantissa F (decodePositiveNormal left + decodePositiveNormal right) ≤ (2 ^ 52 : ℚ) - 1) :
    decodeSigned
        (crossBinadeNegAddDownBits F left right scaled_nonneg scaled_le) ≤
      decodeSigned left + decodeSigned right ∧
    decodeSigned left + decodeSigned right ≤
      decodeSigned
        (crossBinadeNegAddUpBits F left right scaled_nonneg scaled_le) := by
  exact binary64_cross_binade_negative_addition_outward E1 E2 F left right
    F_ge_one F_le_2045 left_sign right_sign left_exponent right_exponent
    left_mantissa_lt right_mantissa_lt scaled_nonneg scaled_le

end Binary64

end IntvalpyKernel
