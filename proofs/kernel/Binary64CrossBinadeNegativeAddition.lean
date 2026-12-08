import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64PositiveNormal
import kernel.Binary64OutwardRounding

/-!
C4-strict slice 36: cross-binade negative addition enclosure.

For two negative normal binary64 patterns with (possibly different)
exponents `E1`, `E2` and a checked output binade `F`, the exact sum
`(-mL) + (-mR) = -(mL + mR)` is enclosed by the sign-flipped order-swapped
negative containers in binade `F`, provided the scaled mantissa of the
magnitude sum lies in the declared range. The output binade is supplied
as a checked witness; this slice does not claim an automatic
binade-selection policy.

This covers only canonical negative normal inputs (`1 ≤ E1, E2 ≤ 2044`,
both `sign = true`, mantissas `< 2^52`) with `1 ≤ F ≤ 2045` and a checked
scaled-mantissa range `0 ≤ scaledMantissa F (magL + magR) ≤ 2^52 - 1`. It
does not claim the positive-operand case (slice 10), same-binade-only
neg/neg addition, subtraction, multiplication, division, mixed-sign
operations, IEEE rounding-mode conformance, overflow/underflow, subnormal,
NaN/Infinity, `fenv` or compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Downward (more negative) closure bits: sign-flipped upward magnitude
container. -/
def crossBinadeNegAddDownBits
    (F : Nat) (left right : Bits)
    (scaled_nonneg : 0 ≤ scaledMantissa F (decodePositiveNormal left + decodePositiveNormal right))
    (scaled_le : scaledMantissa F (decodePositiveNormal left + decodePositiveNormal right) ≤ (2 ^ 52 : ℚ) - 1) : Bits :=
  { (roundUpPositiveNormal F (decodePositiveNormal left + decodePositiveNormal right)
      scaled_nonneg scaled_le) with sign := true }

/-- Upward (less negative) closure bits: sign-flipped downward magnitude
container. -/
def crossBinadeNegAddUpBits
    (F : Nat) (left right : Bits)
    (scaled_nonneg : 0 ≤ scaledMantissa F (decodePositiveNormal left + decodePositiveNormal right))
    (scaled_le : scaledMantissa F (decodePositiveNormal left + decodePositiveNormal right) ≤ (2 ^ 52 : ℚ) - 1) : Bits :=
  { (roundDownPositiveNormal F (decodePositiveNormal left + decodePositiveNormal right)
      scaled_nonneg scaled_le) with sign := true }

/-- Outward enclosure for the exact sum of two negative normal bit patterns
whose (possibly different) input binades are renormalized into the checked
output binade `F`. -/
theorem binary64_cross_binade_negative_addition_outward
    (E1 E2 F : Nat) (left right : Bits)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (left_sign : left.sign = true)
    (right_sign : right.sign = true)
    (_left_exponent : left.exponent = E1)
    (_right_exponent : right.exponent = E2)
    (_left_mantissa_lt : left.mantissa < 2 ^ 52)
    (_right_mantissa_lt : right.mantissa < 2 ^ 52)
    (scaled_nonneg : 0 ≤ scaledMantissa F (decodePositiveNormal left + decodePositiveNormal right))
    (scaled_le : scaledMantissa F (decodePositiveNormal left + decodePositiveNormal right) ≤ (2 ^ 52 : ℚ) - 1) :
    decodeSigned
        (crossBinadeNegAddDownBits F left right scaled_nonneg scaled_le) ≤
      decodeSigned left + decodeSigned right ∧
    decodeSigned left + decodeSigned right ≤
      decodeSigned
        (crossBinadeNegAddUpBits F left right scaled_nonneg scaled_le) := by
  have hleft : decodeSigned left = -decodePositiveNormal left :=
    decodeSigned_of_sign_true left left_sign
  have hright : decodeSigned right = -decodePositiveNormal right :=
    decodeSigned_of_sign_true right right_sign
  have henc := binary64_positive_normal_outward_rounding F
    (decodePositiveNormal left + decodePositiveNormal right)
    F_ge_one F_le_2045 scaled_nonneg scaled_le
  -- henc: downPos ≤ D ≤ upPos where D = magL + magR.
  let downBits := crossBinadeNegAddDownBits F left right scaled_nonneg scaled_le
  let upBits := crossBinadeNegAddUpBits F left right scaled_nonneg scaled_le
  let downPos := roundDownPositiveNormal F
    (decodePositiveNormal left + decodePositiveNormal right) scaled_nonneg scaled_le
  let upPos := roundUpPositiveNormal F
    (decodePositiveNormal left + decodePositiveNormal right) scaled_nonneg scaled_le
  have hdown_eq : decodeSigned downBits = -decodePositiveNormal upPos := by
    simp [decodeSigned, downBits, crossBinadeNegAddDownBits, upPos, roundUpPositiveNormal, encodeMantissa, decodePositiveNormal]
  have hup_eq : decodeSigned upBits = -decodePositiveNormal downPos := by
    simp [decodeSigned, upBits, crossBinadeNegAddUpBits, downPos, roundDownPositiveNormal, encodeMantissa, decodePositiveNormal]
  have hlo : -decodePositiveNormal upPos ≤ -(decodePositiveNormal left + decodePositiveNormal right) := by
    exact neg_le_neg henc.2
  have hhi : -(decodePositiveNormal left + decodePositiveNormal right) ≤ -decodePositiveNormal downPos := by
    exact neg_le_neg henc.1
  rw [hleft, hright, hdown_eq, hup_eq]
  constructor
  · linarith [hlo]
  · linarith [hhi]

end Binary64

end IntvalpyKernel
