import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64CrossBinadeSubtractionPositive

/-!
C4-strict slice 60 (G5): outward enclosure for the exact positive
difference of two cross-binade negative normal binary64 patterns.

For two negative normal patterns with (possibly different) exponents
`E1`, `E2`, if the right magnitude exceeds the left magnitude, the exact
difference is positive:

```text
(-mL) - (-mR) = mR - mL > 0   (for mR > mL in magnitude)
```

The magnitude difference is exactly the accepted cross-binade
subtraction core (`binary64_cross_binade_subtraction_positive_outward`,
slice 12) on the swapped pair `(right, left)`, so the outward
containers are the positive floor/ceil containers of that difference in
the checked output binade `F`, with no sign flip. Unlike slice 53 (same
statement with derived-F checking), the output binade `F` is supplied
as a checked witness here; this closes the witnessed cross-binade
neg/neg family (slices 36–40) with its fifth member.

This covers only canonical negative normal inputs (`1 ≤ E1, E2 ≤ 2044`,
both `sign = true`, mantissas `< 2^52`) with `1 ≤ F ≤ 2045` and a checked
scaled-mantissa range `0 ≤ scaledMantissa F (mR - mL) ≤ 2^52 - 1` (hence
a strictly positive difference). It does not claim the
negative-difference case (slices 38/52), same-binade-only subtraction,
other operand orientations, auto neg/neg addition (slice 51),
multiplication, division, mixed-sign operations, an automatic policy for
choosing `F` beyond the checked range, IEEE rounding-mode conformance,
overflow/underflow, subnormal, NaN/Infinity, `fenv` or compiled
conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Outward enclosure for the exact positive difference of two negative
normal bit patterns in (possibly different) input binades, with the
output binade supplied as a witness. -/
theorem binary64_cross_binade_negative_normal_subtraction_positive_outward
    (E1 E2 F : Nat) (left right : Bits)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (left_sign : left.sign = true)
    (right_sign : right.sign = true)
    (left_exponent : left.exponent = E1)
    (right_exponent : right.exponent = E2)
    (_left_mantissa_lt : left.mantissa < 2 ^ 52)
    (_right_mantissa_lt : right.mantissa < 2 ^ 52)
    (scaled_nonneg : 0 ≤ scaledMantissa F (decodePositiveNormal right - decodePositiveNormal left))
    (scaled_le : scaledMantissa F (decodePositiveNormal right - decodePositiveNormal left) ≤ (2 ^ 52 : ℚ) - 1) :
    decodePositiveNormal
        (roundDownPositiveNormal F (decodePositiveNormal right - decodePositiveNormal left)
          scaled_nonneg scaled_le) ≤
      decodeSigned left - decodeSigned right ∧
    decodeSigned left - decodeSigned right ≤
      decodePositiveNormal
        (roundUpPositiveNormal F (decodePositiveNormal right - decodePositiveNormal left)
          scaled_nonneg scaled_le) := by
  -- The accepted slice-12 core takes no sign hypotheses: the swapped
  -- pair `(right, left)` feeds it directly (no sign-stripped copies as
  -- in slice 53). The bridge to the signed goal is linear.
  have hleft : decodeSigned left = -decodePositiveNormal left :=
    decodeSigned_of_sign_true left left_sign
  have hright : decodeSigned right = -decodePositiveNormal right :=
    decodeSigned_of_sign_true right right_sign
  have henc := binary64_cross_binade_subtraction_positive_outward E2 E1 F
    right left
    F_ge_one F_le_2045 right_exponent left_exponent
    _right_mantissa_lt _left_mantissa_lt scaled_nonneg scaled_le
  rw [hleft, hright]
  constructor
  · linarith [henc.1]
  · linarith [henc.2]

end Binary64

end IntvalpyKernel
