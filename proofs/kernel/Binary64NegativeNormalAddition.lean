import kernel.KernelMathlib
import kernel.Binary64PositiveNormalAddition

/-!
C4-strict slice 1: outward enclosure for the exact sum of two negative
normal binary64 bit patterns in the same binade.

The WP-3 slices 3c1–3c4 cover positive normals (`sign = false`) only.
This slice adds the signed-magnitude decode
`decodeSigned bits = (if bits.sign then -1 else 1) * decodePositiveNormal bits`
and proves the negative case by negation symmetry, reusing the accepted
positive-normal addition theorem: the exact sum of two negatives is the
negation of the magnitude sum, so the outward containers are the
sign-flipped positive floor/ceil containers (down/up swapped).

This covers only canonical negative normal inputs in one binade
(`1 ≤ E ≤ 2044`, `sign = true`, mantissas `< 2^52`). It does not claim
mixed-sign arithmetic, subtraction, multiplication, division,
cross-binade renormalization, IEEE rounding-mode conformance,
overflow/underflow, subnormal, NaN/Infinity, `fenv` or compiled
conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Signed-magnitude decode: negation of the magnitude decode for `sign = true`. -/
def decodeSigned (bits : Bits) : ℚ :=
  (if bits.sign then -1 else 1) * decodePositiveNormal bits

/-- The signed decode of a negative pattern is the negated magnitude. -/
theorem decodeSigned_of_sign_true (bits : Bits) (hsign : bits.sign = true) :
    decodeSigned bits = -decodePositiveNormal bits := by
  simp [decodeSigned, hsign]

/-- The signed decode of a positive pattern is the magnitude. -/
theorem decodeSigned_of_sign_false (bits : Bits) (hsign : bits.sign = false) :
    decodeSigned bits = decodePositiveNormal bits := by
  simp [decodeSigned, hsign]

/-- Downward closure bits for the sum of two same-binade negative patterns:
    the sign-flipped positive upward container. -/
def negAdditionDownBits
    (E : Nat) (left right : Bits)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (left_mantissa_lt : left.mantissa < 2 ^ 52)
    (right_mantissa_lt : right.mantissa < 2 ^ 52) : Bits :=
  { (additionUpBits E left right left_exponent right_exponent
      left_mantissa_lt right_mantissa_lt) with sign := true }

/-- Upward closure bits for the sum of two same-binade negative patterns:
    the sign-flipped positive downward container. -/
def negAdditionUpBits
    (E : Nat) (left right : Bits)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (left_mantissa_lt : left.mantissa < 2 ^ 52)
    (right_mantissa_lt : right.mantissa < 2 ^ 52) : Bits :=
  { (additionDownBits E left right left_exponent right_exponent
      left_mantissa_lt right_mantissa_lt) with sign := true }

/-- The negated down container decodes to the negated positive up value. -/
theorem negAdditionDown_decode
    (E : Nat) (left right : Bits)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (left_mantissa_lt : left.mantissa < 2 ^ 52)
    (right_mantissa_lt : right.mantissa < 2 ^ 52) :
    decodeSigned
        (negAdditionDownBits E left right left_exponent right_exponent
          left_mantissa_lt right_mantissa_lt) =
      -decodePositiveNormal
        (additionUpBits E left right left_exponent right_exponent
          left_mantissa_lt right_mantissa_lt) := by
  simp [decodeSigned, negAdditionDownBits, decodePositiveNormal]

/-- The negated up container decodes to the negated positive down value. -/
theorem negAdditionUp_decode
    (E : Nat) (left right : Bits)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (left_mantissa_lt : left.mantissa < 2 ^ 52)
    (right_mantissa_lt : right.mantissa < 2 ^ 52) :
    decodeSigned
        (negAdditionUpBits E left right left_exponent right_exponent
          left_mantissa_lt right_mantissa_lt) =
      -decodePositiveNormal
        (additionDownBits E left right left_exponent right_exponent
          left_mantissa_lt right_mantissa_lt) := by
  simp [decodeSigned, negAdditionUpBits, decodePositiveNormal]

/-- Outward enclosure for the exact sum of two negative normal bit patterns
in one binade. The returned patterns live in binade `E + 1` with `sign = true`. -/
theorem binary64_negative_normal_addition_outward
    (E : Nat) (left right : Bits)
    (_exponent_ge_one : 1 ≤ E)
    (_exponent_le_2044 : E ≤ 2044)
    (_left_sign : left.sign = true)
    (_right_sign : right.sign = true)
    (left_exponent : left.exponent = E)
    (right_exponent : right.exponent = E)
    (left_mantissa_lt : left.mantissa < 2 ^ 52)
    (right_mantissa_lt : right.mantissa < 2 ^ 52) :
    decodeSigned
        (negAdditionDownBits E left right left_exponent right_exponent
          left_mantissa_lt right_mantissa_lt) ≤
      decodeSigned left + decodeSigned right ∧
    decodeSigned left + decodeSigned right ≤
      decodeSigned
        (negAdditionUpBits E left right left_exponent right_exponent
          left_mantissa_lt right_mantissa_lt) := by
  obtain ⟨hlo, hhi⟩ :=
    binary64_positive_normal_outward_rounding
      (E + 1)
      (decodePositiveNormal left + decodePositiveNormal right)
      (by omega) (by omega)
      (addition_scaled_nonneg E left right left_exponent right_exponent)
      (addition_scaled_le E left right left_exponent right_exponent
        left_mantissa_lt right_mantissa_lt)
  -- The positive containers in the conclusion are definitionally the
  -- magnitude parts of the sign-flipped negative containers.
  have eup : decodePositiveNormal
        (additionUpBits E left right left_exponent right_exponent
          left_mantissa_lt right_mantissa_lt) =
      decodePositiveNormal
        (roundUpPositiveNormal (E + 1)
          (decodePositiveNormal left + decodePositiveNormal right)
          (addition_scaled_nonneg E left right left_exponent right_exponent)
          (addition_scaled_le E left right left_exponent right_exponent
            left_mantissa_lt right_mantissa_lt)) := rfl
  have edn : decodePositiveNormal
        (additionDownBits E left right left_exponent right_exponent
          left_mantissa_lt right_mantissa_lt) =
      decodePositiveNormal
        (roundDownPositiveNormal (E + 1)
          (decodePositiveNormal left + decodePositiveNormal right)
          (addition_scaled_nonneg E left right left_exponent right_exponent)
          (addition_scaled_le E left right left_exponent right_exponent
            left_mantissa_lt right_mantissa_lt)) := rfl
  rw [decodeSigned_of_sign_true left _left_sign,
    decodeSigned_of_sign_true right _right_sign,
    negAdditionDown_decode E left right left_exponent right_exponent
      left_mantissa_lt right_mantissa_lt,
    negAdditionUp_decode E left right left_exponent right_exponent
      left_mantissa_lt right_mantissa_lt,
    eup, edn]
  constructor <;> linarith

end Binary64

end IntvalpyKernel
