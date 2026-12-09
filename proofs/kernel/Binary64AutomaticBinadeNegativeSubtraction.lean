import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64PositiveNormal
import kernel.Binary64OutwardRounding

/-!
C4-strict slice 61 (G6): automatic binade selection for cross-binade
negative subtraction.

For two positive normal binary64 patterns with (possibly different)
exponents `E1`, `E2`, if the exact difference is negative and the
scaled mantissa of the magnitude difference lies in the declared range,
the difference `mL - mR = -(mR - mL)` is enclosed by the sign-flipped
order-swapped negative containers in the derived binade `F`.

The `automatic` in the name lives at the checker level: the Python
certificate checker reads `F` from the containers' exponent field and
verifies both containers agree (`output_exponent_consistent`) instead of
taking a separate `output_exponent` witness input. The Lean statement
takes `F` with the same scaled-mantissa range hypotheses as slice 37,
whose positive-operand negative-result theorem this mirrors
(exactly as slice 15 restates the slice-10 core with derived-F checking
in Python).

This covers only canonical positive normal inputs (`1 ≤ E1, E2 ≤ 2044`,
both `sign = false`, mantissas `< 2^52`) with `1 ≤ F ≤ 2045` and a checked
scaled-mantissa range `0 ≤ scaledMantissa F (magR - magL) ≤ 2^52 - 1`. It
does not claim the positive-result case (slice 12), the negative-operand
orientations, same-binade-only subtraction, addition, multiplication,
division, mixed-sign operations, an automatic policy for choosing `F`
beyond the checked range, IEEE rounding-mode conformance,
overflow/underflow, subnormal, NaN/Infinity, `fenv` or compiled
conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Downward (more negative) closure bits: sign-flipped upward magnitude
container. -/
def autoBinadeNegSubDownBits
    (F : Nat) (left right : Bits)
    (scaled_nonneg : 0 ≤ scaledMantissa F (decodePositiveNormal right - decodePositiveNormal left))
    (scaled_le : scaledMantissa F (decodePositiveNormal right - decodePositiveNormal left) ≤ (2 ^ 52 : ℚ) - 1) : Bits :=
  { (roundUpPositiveNormal F (decodePositiveNormal right - decodePositiveNormal left)
      scaled_nonneg scaled_le) with sign := true }

/-- Upward (less negative) closure bits: sign-flipped downward magnitude
container. -/
def autoBinadeNegSubUpBits
    (F : Nat) (left right : Bits)
    (scaled_nonneg : 0 ≤ scaledMantissa F (decodePositiveNormal right - decodePositiveNormal left))
    (scaled_le : scaledMantissa F (decodePositiveNormal right - decodePositiveNormal left) ≤ (2 ^ 52 : ℚ) - 1) : Bits :=
  { (roundDownPositiveNormal F (decodePositiveNormal right - decodePositiveNormal left)
      scaled_nonneg scaled_le) with sign := true }

/-- Outward enclosure for the exact negative difference of two positive
normal bit patterns whose (possibly different) input binades are
renormalized into a derived output binade `F`. -/
theorem binary64_automatic_binade_negative_subtraction_outward
    (E1 E2 F : Nat) (left right : Bits)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (left_sign : left.sign = false)
    (right_sign : right.sign = false)
    (_left_exponent : left.exponent = E1)
    (_right_exponent : right.exponent = E2)
    (_left_mantissa_lt : left.mantissa < 2 ^ 52)
    (_right_mantissa_lt : right.mantissa < 2 ^ 52)
    (scaled_nonneg : 0 ≤ scaledMantissa F (decodePositiveNormal right - decodePositiveNormal left))
    (scaled_le : scaledMantissa F (decodePositiveNormal right - decodePositiveNormal left) ≤ (2 ^ 52 : ℚ) - 1) :
    decodeSigned
        (autoBinadeNegSubDownBits F left right scaled_nonneg scaled_le) ≤
      decodeSigned left - decodeSigned right ∧
    decodeSigned left - decodeSigned right ≤
      decodeSigned
        (autoBinadeNegSubUpBits F left right scaled_nonneg scaled_le) := by
  have hleft : decodeSigned left = decodePositiveNormal left :=
    decodeSigned_of_sign_false left left_sign
  have hright : decodeSigned right = decodePositiveNormal right :=
    decodeSigned_of_sign_false right right_sign
  have henc := binary64_positive_normal_outward_rounding F
    (decodePositiveNormal right - decodePositiveNormal left)
    F_ge_one F_le_2045 scaled_nonneg scaled_le
  -- henc: downPos ≤ D ≤ upPos where D = magR - magL.
  let downBits := autoBinadeNegSubDownBits F left right scaled_nonneg scaled_le
  let upBits := autoBinadeNegSubUpBits F left right scaled_nonneg scaled_le
  let downPos := roundDownPositiveNormal F
    (decodePositiveNormal right - decodePositiveNormal left) scaled_nonneg scaled_le
  let upPos := roundUpPositiveNormal F
    (decodePositiveNormal right - decodePositiveNormal left) scaled_nonneg scaled_le
  have hdown_eq : decodeSigned downBits = -decodePositiveNormal upPos := by
    simp [decodeSigned, downBits, autoBinadeNegSubDownBits, upPos, roundUpPositiveNormal, encodeMantissa, decodePositiveNormal]
  have hup_eq : decodeSigned upBits = -decodePositiveNormal downPos := by
    simp [decodeSigned, upBits, autoBinadeNegSubUpBits, downPos, roundDownPositiveNormal, encodeMantissa, decodePositiveNormal]
  have hlo : -decodePositiveNormal upPos ≤ -(decodePositiveNormal right - decodePositiveNormal left) := by
    exact neg_le_neg henc.2
  have hhi : -(decodePositiveNormal right - decodePositiveNormal left) ≤ -decodePositiveNormal downPos := by
    exact neg_le_neg henc.1
  rw [hleft, hright, hdown_eq, hup_eq]
  constructor
  · linarith [hlo]
  · linarith [hhi]

end Binary64

end IntvalpyKernel
