import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64PositiveNormal
import kernel.Binary64OutwardRounding

/-!
C4-strict slice 54: automatic binade selection for cross-binade
neg/neg multiplication.

For two negative normal binary64 patterns with (possibly different)
exponents `E1`, `E2` and a derived output binade `F`, the exact product
`(-mL) * (-mR) = mL * mR` is positive and, if its scaled mantissa lies in
the declared range, it is enclosed by the floor/ceil containers in binade
`F`.

The `automatic` in the name lives at the checker level: the Python
certificate checker reads `F` from the containers' exponent field and
verifies both containers agree (`output_exponent_consistent`) instead of
taking a separate `output_exponent` witness input. The Lean statement
takes `F` with the same scaled-mantissa range hypotheses as slice 39,
whose neg/neg multiplication theorem this mirrors (exactly as slice 15
restates the slice-10 core with derived-F checking in Python).

This covers only canonical negative normal inputs (`1 ≤ E1, E2 ≤ 2044`,
both `sign = true`, mantissas `< 2^52`) with `1 ≤ F ≤ 2045` and a checked
scaled-mantissa range `0 ≤ scaledMantissa F (magL * magR) ≤ 2^52 - 1`. It
does not claim the mixed-sign or positive-operand cases, same-binade-only
multiplication, auto neg/neg addition (slice 51), subtraction
(slices 52/53), division, an automatic policy for choosing `F` beyond the
checked range, IEEE rounding-mode conformance, overflow/underflow,
subnormal, NaN/Infinity, `fenv` or compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Outward enclosure for the exact product of two negative normal bit
patterns whose (possibly different) input binades are renormalized into a derived output binade `F`. The product of two negatives is the positive
product of the magnitudes. -/
theorem binary64_automatic_binade_negative_normal_multiplication_outward
    (E1 E2 F : Nat) (left right : Bits)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (left_sign : left.sign = true)
    (right_sign : right.sign = true)
    (_left_exponent : left.exponent = E1)
    (_right_exponent : right.exponent = E2)
    (_left_mantissa_lt : left.mantissa < 2 ^ 52)
    (_right_mantissa_lt : right.mantissa < 2 ^ 52)
    (scaled_nonneg : 0 ≤ scaledMantissa F (decodePositiveNormal left * decodePositiveNormal right))
    (scaled_le : scaledMantissa F (decodePositiveNormal left * decodePositiveNormal right) ≤ (2 ^ 52 : ℚ) - 1) :
    decodePositiveNormal
        (roundDownPositiveNormal F (decodePositiveNormal left * decodePositiveNormal right)
          scaled_nonneg scaled_le) ≤
      decodeSigned left * decodeSigned right ∧
    decodeSigned left * decodeSigned right ≤
      decodePositiveNormal
        (roundUpPositiveNormal F (decodePositiveNormal left * decodePositiveNormal right)
          scaled_nonneg scaled_le) := by
  have hleft : decodeSigned left = -decodePositiveNormal left :=
    decodeSigned_of_sign_true left left_sign
  have hright : decodeSigned right = -decodePositiveNormal right :=
    decodeSigned_of_sign_true right right_sign
  have henc := binary64_positive_normal_outward_rounding F
    (decodePositiveNormal left * decodePositiveNormal right)
    F_ge_one F_le_2045 scaled_nonneg scaled_le
  rw [hleft, hright, neg_mul_neg]
  exact henc

end Binary64

end IntvalpyKernel
