import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64PositiveNormal
import kernel.Binary64OutwardRounding
import kernel.Binary64CrossBinadeNegativeNormalSubtraction

/-!
C4-strict slice 52: automatic binade selection for cross-binade
neg/neg subtraction (negative difference).

For two negative normal binary64 patterns with (possibly different)
exponents `E1`, `E2` and a derived output binade `F`, if the exact
difference is negative it is enclosed by the sign-flipped order-swapped
negative containers in binade `F`:

```text
(-mL) - (-mR) = -(mL - mR) ≤ 0   (for mL ≥ mR in magnitude)
```

The magnitude difference is enclosed by the accepted slice-38 core on
the sign-stripped pair, reusing its container definitions. The output
binade is derived, not witnessed.

The `automatic` in the name lives at the checker level: the Python
certificate checker reads `F` from the containers' exponent field and
verifies both containers agree (`output_exponent_consistent`) instead of
taking a separate `output_exponent` witness input. The Lean statement
takes `F` with the same scaled-mantissa range hypotheses as slice 38,
whose neg/neg negative-difference theorem this mirrors (exactly as
slice 15 restates the slice-10 core with derived-F checking in Python).

This covers only canonical negative normal inputs (`1 ≤ E1, E2 ≤ 2044`,
both `sign = true`, mantissas `< 2^52`) with `1 ≤ F ≤ 2045` and a checked
scaled-mantissa range `0 ≤ scaledMantissa F (magL - magR) ≤ 2^52 - 1`. It
does not claim the positive-difference case, other operand orientations,
same-binade-only subtraction, auto neg/neg addition (slice 51),
multiplication, division, mixed-sign operations, an automatic policy for
choosing `F` beyond the checked range, IEEE rounding-mode conformance,
overflow/underflow, subnormal, NaN/Infinity, `fenv` or compiled
conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Outward enclosure for the exact negative difference of two negative
normal bit patterns in (possibly different) input binades, with a
derived output binade `F`. The containers are the sign-flipped
order-swapped negative containers of the magnitude difference, reused
from the accepted cross-binade negative-normal subtraction core. -/
theorem binary64_automatic_binade_negative_normal_subtraction_outward
    (E1 E2 F : Nat) (left right : Bits)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (left_sign : left.sign = true)
    (right_sign : right.sign = true)
    (left_exponent : left.exponent = E1)
    (right_exponent : right.exponent = E2)
    (left_mantissa_lt : left.mantissa < 2 ^ 52)
    (right_mantissa_lt : right.mantissa < 2 ^ 52)
    (scaled_nonneg : 0 ≤ scaledMantissa F (decodePositiveNormal left - decodePositiveNormal right))
    (scaled_le : scaledMantissa F (decodePositiveNormal left - decodePositiveNormal right) ≤ (2 ^ 52 : ℚ) - 1) :
    decodeSigned
        (crossBinadeNegNormalSubDownBits F left right scaled_nonneg scaled_le) ≤
      decodeSigned left - decodeSigned right ∧
    decodeSigned left - decodeSigned right ≤
      decodeSigned
        (crossBinadeNegNormalSubUpBits F left right scaled_nonneg scaled_le) := by
  exact binary64_cross_binade_negative_normal_subtraction_outward E1 E2 F left right
    F_ge_one F_le_2045 left_sign right_sign left_exponent right_exponent
    left_mantissa_lt right_mantissa_lt scaled_nonneg scaled_le

end Binary64

end IntvalpyKernel
