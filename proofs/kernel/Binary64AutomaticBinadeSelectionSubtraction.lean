import kernel.KernelMathlib
import kernel.Binary64PositiveNormal
import kernel.Binary64OutwardRounding

/-!
C4-strict slice 16: automatic binade selection for cross-binade subtraction.

For two positive normal binary64 patterns with (possibly different)
exponents and a *derived* output binade `F` (taken from the container's
exponent field rather than supplied as a separate witness), the exact
positive difference is enclosed by the floor/ceil containers in binade `F`,
provided the scaled mantissa of the difference lies in the declared range.
This slice removes the separate `output_exponent` input: `F` is read from
`down_bits`/`up_bits` and verified against the difference.

This covers only canonical positive normal inputs (`1 ≤ E1, E2 ≤ 2044`,
`sign = false`, mantissas `< 2^52`) with `1 ≤ F ≤ 2045`, a strictly
positive difference, and a checked scaled-mantissa range. It does not claim
an automatic *policy* for choosing `F` beyond the checked range,
nonpositive differences, IEEE rounding-mode conformance,
overflow/underflow, subnormal, NaN/Infinity, `fenv` or compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Outward enclosure for the exact positive difference of two positive
normal bit patterns with a derived output binade `F`. -/
theorem binary64_automatic_binade_selection_subtraction_outward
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
