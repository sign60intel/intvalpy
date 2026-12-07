import kernel.KernelMathlib
import kernel.Binary64PositiveNormal
import kernel.Binary64OutwardRounding

/-!
C4-strict slice 12: cross-binade subtraction enclosure (positive result).

For two positive normal binary64 patterns with (possibly different)
exponents `E1`, `E2` and a checked output binade `F`, if the exact
difference is positive and its scaled mantissa lies in the declared range,
it is enclosed by the floor/ceil containers in binade `F`. The output
binade is supplied as a checked witness.

This covers only canonical positive normal inputs (`1 ≤ E1, E2 ≤ 2044`,
`sign = false`, mantissas `< 2^52`) with `1 ≤ F ≤ 2045` and a checked
scaled-mantissa range `0 ≤ scaledMantissa F (left - right) ≤ 2^52 - 1`,
and `left > right` (positive result). It does not claim the nonpositive
result, same-binade-only addition, multiplication, division, IEEE
rounding-mode conformance, overflow/underflow, subnormal, NaN/Infinity,
`fenv` or compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Outward enclosure for the exact positive difference of two positive
normal bit patterns whose (possibly different) input binades are
renormalized into the checked output binade `F`. -/
theorem binary64_cross_binade_subtraction_positive_outward
    (E1 E2 F : Nat) (left right : Bits)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (_left_exponent : left.exponent = E1)
    (_right_exponent : right.exponent = E2)
    (_left_mantissa_lt : left.mantissa < 2 ^ 52)
    (_right_mantissa_lt : right.mantissa < 2 ^ 52)
    (scaled_nonneg : 0 ≤ scaledMantissa F (decodePositiveNormal left - decodePositiveNormal right))
    (scaled_le : scaledMantissa F (decodePositiveNormal left - decodePositiveNormal right) ≤ (2 ^ 52 : ℚ) - 1) :
    decodePositiveNormal
        (roundDownPositiveNormal F (decodePositiveNormal left - decodePositiveNormal right)
          scaled_nonneg scaled_le) ≤
      decodePositiveNormal left - decodePositiveNormal right ∧
    decodePositiveNormal left - decodePositiveNormal right ≤
      decodePositiveNormal
        (roundUpPositiveNormal F (decodePositiveNormal left - decodePositiveNormal right)
          scaled_nonneg scaled_le) := by
  exact binary64_positive_normal_outward_rounding F
    (decodePositiveNormal left - decodePositiveNormal right)
    F_ge_one F_le_2045 scaled_nonneg scaled_le

end Binary64

end IntvalpyKernel
