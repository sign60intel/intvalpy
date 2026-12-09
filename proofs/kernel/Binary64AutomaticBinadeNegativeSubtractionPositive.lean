import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64CrossBinadeSubtractionPositive

/-!
C4-strict slice 53: automatic binade selection for cross-binade
neg/neg subtraction, positive difference.

For two negative normal binary64 patterns with (possibly different)
exponents `E1`, `E2`, if the left magnitude is smaller than the right
magnitude, the exact difference is positive:

```text
(-mL) - (-mR) = mR - mL > 0   (for mR > mL in magnitude)
```

The magnitude difference is exactly the accepted cross-binade
subtraction core (`binary64_cross_binade_subtraction_positive_outward`,
slice 12) on the sign-stripped pair `(right, left)`, so the outward
containers are the positive floor/ceil containers of that difference in
the output binade `F`, with no sign flip. This case has no witnessed
cross-binade mirror (slices 37/38 cover other sign patterns); the proof
is a fresh composition of the accepted slice-12 core with the same
sign-bridge technique as slices 19-28.

The `automatic` in the name lives at the checker level: the Python
certificate checker reads `F` from the containers' exponent field and
verifies both containers agree (`output_exponent_consistent`) instead of
taking a separate `output_exponent` witness input.

This covers only canonical negative normal inputs (`1 ≤ E1, E2 ≤ 2044`,
both `sign = true`, mantissas `< 2^52`) with `1 ≤ F ≤ 2045` and a checked
scaled-mantissa range `0 ≤ scaledMantissa F (mR - mL) ≤ 2^52 - 1` (hence
a strictly positive difference). It does not claim the
negative-difference case (slice 52), other operand orientations,
same-binade-only subtraction, auto neg/neg addition (slice 51),
multiplication, division, mixed-sign operations, an automatic policy for
choosing `F` beyond the checked range, IEEE rounding-mode conformance,
overflow/underflow, subnormal, NaN/Infinity, `fenv` or compiled
conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Outward enclosure for the exact positive difference of two negative
operands in (possibly different) input binades, with a derived output
binade `F`. The containers are the positive floor/ceil containers of
the magnitude difference `right - left`, reused from the accepted
cross-binade subtraction core. -/
theorem binary64_automatic_binade_negative_subtraction_positive_outward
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
    decodeSigned
        (roundDownPositiveNormal F (decodePositiveNormal right - decodePositiveNormal left)
          scaled_nonneg scaled_le) ≤
      decodeSigned left - decodeSigned right ∧
    decodeSigned left - decodeSigned right ≤
      decodeSigned
        (roundUpPositiveNormal F (decodePositiveNormal right - decodePositiveNormal left)
          scaled_nonneg scaled_le) := by
  -- Sign-stripped copies feed the accepted slice-12 core. The stripped
  -- magnitudes are `rfl`-equal to the originals (`decodePositiveNormal`
  -- ignores `sign`), and the bridge to `henc` below is by definitional
  -- unfolding plus proof irrelevance: no `rw` over magnitudes is used,
  -- because the 3b-style containers carry magnitude-mentioning proof
  -- arguments and `rw` through them loops the unifier (`whnf` timeout).
  let leftPos : Bits := { left with sign := false }
  let rightPos : Bits := { right with sign := false }
  have hleftPos_exp : leftPos.exponent = E1 := left_exponent
  have hrightPos_exp : rightPos.exponent = E2 := right_exponent
  have hleftPos_mag : decodePositiveNormal leftPos = decodePositiveNormal left := rfl
  have hrightPos_mag : decodePositiveNormal rightPos = decodePositiveNormal right := rfl
  have hleft : decodeSigned left = -decodePositiveNormal left :=
    decodeSigned_of_sign_true left left_sign
  have hright : decodeSigned right = -decodePositiveNormal right :=
    decodeSigned_of_sign_true right right_sign
  have hscaled_nonneg : 0 ≤ scaledMantissa F (decodePositiveNormal rightPos - decodePositiveNormal leftPos) := by
    rw [hrightPos_mag, hleftPos_mag]
    exact scaled_nonneg
  have hscaled_le : scaledMantissa F (decodePositiveNormal rightPos - decodePositiveNormal leftPos) ≤ (2 ^ 52 : ℚ) - 1 := by
    rw [hrightPos_mag, hleftPos_mag]
    exact scaled_le
  have henc := binary64_cross_binade_subtraction_positive_outward E2 E1 F rightPos leftPos
    F_ge_one F_le_2045 hrightPos_exp hleftPos_exp
    _right_mantissa_lt _left_mantissa_lt hscaled_nonneg hscaled_le
  have hdown_eq : decodeSigned (roundDownPositiveNormal F (decodePositiveNormal right - decodePositiveNormal left) scaled_nonneg scaled_le) = decodePositiveNormal (roundDownPositiveNormal F (decodePositiveNormal right - decodePositiveNormal left) scaled_nonneg scaled_le) := by
    apply decodeSigned_of_sign_false
    rfl
  have hup_eq : decodeSigned (roundUpPositiveNormal F (decodePositiveNormal right - decodePositiveNormal left) scaled_nonneg scaled_le) = decodePositiveNormal (roundUpPositiveNormal F (decodePositiveNormal right - decodePositiveNormal left) scaled_nonneg scaled_le) := by
    apply decodeSigned_of_sign_false
    rfl
  have hlo : decodePositiveNormal (roundDownPositiveNormal F (decodePositiveNormal right - decodePositiveNormal left) scaled_nonneg scaled_le) ≤ decodePositiveNormal right - decodePositiveNormal left :=
    henc.1
  have hhi : decodePositiveNormal right - decodePositiveNormal left ≤ decodePositiveNormal (roundUpPositiveNormal F (decodePositiveNormal right - decodePositiveNormal left) scaled_nonneg scaled_le) :=
    henc.2
  rw [hleft, hright, hdown_eq, hup_eq]
  constructor
  · linarith [hlo]
  · linarith [hhi]

end Binary64

end IntvalpyKernel
