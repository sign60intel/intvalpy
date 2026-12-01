import kernel.KernelMathlib
import kernel.Binary64OutwardRounding

/-!
WP-3 slice 3c4: outward enclosure for the exact quotient of two positive
normal binary64 bit patterns in the same binade. The output binade is supplied
as a checked natural witness `F` with `F + k = 1023`; the accepted
slice 3b theorem encloses the quotient in that binade.

This covers only canonical positive normal inputs with exponent field
`1 ≤ E ≤ 2044`, `sign = false`, mantissas `< 2^52` and a checked rational
shifted-quotient range `2^52 ≤ 2^(52 + k) * (s + mL)/(s + mR) ≤ 2^53 - 1`.
It does not claim full binary64 division, arithmetic, exact quotient
representability, division by zero, improper denominators, multiplication,
addition, subtraction, general renormalization, IEEE rounding-mode
conformance, overflow/underflow, subnormal, NaN/Infinity, process `fenv` or
compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Reciprocal of one output step for the binade witness. -/
lemma division_zpow_identity (F k : Nat) (hrel : F + k = 1023) :
    (1 : ℚ) / (2 : ℚ) ^ ((F : ℤ) - 1075) = (2 : ℚ) ^ (52 + k : Nat) := by
  rw [one_div, ← zpow_neg]
  rw [show -((F : ℤ) - 1075) = ((52 + k : Nat) : ℤ) by omega]
  rw [zpow_natCast]

/-- Scaled significand of the quotient in the checked output binade. -/
lemma division_scaled_mantissa
    (E F k : Nat) (left right : Bits)
    (hrel : F + k = 1023)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E) :
    scaledMantissa F (decodePositiveNormal left / decodePositiveNormal right) =
      (2 : ℚ) ^ (52 + k : Nat) *
          (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
            ((2 ^ 52 + right.mantissa : Nat) : ℚ)) - (2 ^ 52 : ℚ) := by
  dsimp [scaledMantissa, decodePositiveNormal, positiveNormalStep]
  rw [left_exponent, right_exponent]
  norm_num
  have hstep_ne : (2 : ℚ) ^ ((E : ℤ) - 1075) ≠ 0 := by positivity
  have hstepF_ne : (2 : ℚ) ^ ((F : ℤ) - 1075) ≠ 0 := by positivity
  have hright_ne : (4503599627370496 + (right.mantissa : ℚ)) ≠ 0 := by positivity
  field_simp [hstep_ne, hstepF_ne, hright_ne]
  symm
  rw [← zpow_natCast]
  rw [← zpow_add₀ (by norm_num : (2 : ℚ) ≠ 0)]
  rw [show ((F : ℤ) - 1075) + ((52 + k : Nat) : ℤ) = 0 by omega]
  norm_num

/-- Nonnegativity from the lower bound on the shifted quotient. -/
lemma division_scaled_nonneg
    (E F k : Nat) (left right : Bits)
    (hrel : F + k = 1023)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (hlow : (2 ^ 52 : ℚ) ≤
      (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ))) :
    0 ≤ scaledMantissa F (decodePositiveNormal left / decodePositiveNormal right) := by
  rw [division_scaled_mantissa E F k left right hrel left_exponent right_exponent]
  norm_num at hlow ⊢
  linarith

/-- Upper bound from the upper bound on the shifted quotient. -/
lemma division_scaled_le
    (E F k : Nat) (left right : Bits)
    (hrel : F + k = 1023)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (hhigh : (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ)) ≤ (2 ^ 53 : ℚ) - 1) :
    scaledMantissa F (decodePositiveNormal left / decodePositiveNormal right) ≤ (2 ^ 52 : ℚ) - 1 := by
  rw [division_scaled_mantissa E F k left right hrel left_exponent right_exponent]
  norm_num at hhigh ⊢
  linarith

/-- Downward closure bits in the checked output binade. -/
def divisionDownBits
    (E F k : Nat) (left right : Bits)
    (hrel : F + k = 1023)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (hlow : (2 ^ 52 : ℚ) ≤
      (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ)))
    (hhigh : (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ)) ≤ (2 ^ 53 : ℚ) - 1) : Bits :=
  roundDownPositiveNormal F
    (decodePositiveNormal left / decodePositiveNormal right)
    (division_scaled_nonneg E F k left right hrel left_exponent right_exponent hlow)
    (division_scaled_le E F k left right hrel left_exponent right_exponent hhigh)

/-- Upward closure bits in the checked output binade. -/
def divisionUpBits
    (E F k : Nat) (left right : Bits)
    (hrel : F + k = 1023)
    (left_exponent : left.exponent = E) (right_exponent : right.exponent = E)
    (hlow : (2 ^ 52 : ℚ) ≤
      (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ)))
    (hhigh : (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ)) ≤ (2 ^ 53 : ℚ) - 1) : Bits :=
  roundUpPositiveNormal F
    (decodePositiveNormal left / decodePositiveNormal right)
    (division_scaled_nonneg E F k left right hrel left_exponent right_exponent hlow)
    (division_scaled_le E F k left right hrel left_exponent right_exponent hhigh)

/-- Outward enclosure for the exact quotient of two positive normal bit
patterns in one binade, with the output binade supplied as a witness. -/
theorem binary64_positive_normal_division_outward
    (E F k : Nat) (left right : Bits)
    (_exponent_ge_one : 1 ≤ E)
    (_exponent_le_2044 : E ≤ 2044)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (hrel : F + k = 1023)
    (_left_sign : left.sign = false)
    (_right_sign : right.sign = false)
    (left_exponent : left.exponent = E)
    (right_exponent : right.exponent = E)
    (_left_mantissa_lt : left.mantissa < 2 ^ 52)
    (_right_mantissa_lt : right.mantissa < 2 ^ 52)
    (hlow : (2 ^ 52 : ℚ) ≤
      (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ)))
    (hhigh : (2 : ℚ) ^ (52 + k : Nat) *
        (((2 ^ 52 + left.mantissa : Nat) : ℚ) /
          ((2 ^ 52 + right.mantissa : Nat) : ℚ)) ≤ (2 ^ 53 : ℚ) - 1) :
    decodePositiveNormal
        (divisionDownBits E F k left right hrel left_exponent right_exponent
          hlow hhigh) ≤
      decodePositiveNormal left / decodePositiveNormal right ∧
    decodePositiveNormal left / decodePositiveNormal right ≤
      decodePositiveNormal
        (divisionUpBits E F k left right hrel left_exponent right_exponent
          hlow hhigh) := by
  exact binary64_positive_normal_outward_rounding F
    (decodePositiveNormal left / decodePositiveNormal right)
    F_ge_one F_le_2045
    (division_scaled_nonneg E F k left right hrel left_exponent right_exponent hlow)
    (division_scaled_le E F k left right hrel left_exponent right_exponent hhigh)

end Binary64

end IntvalpyKernel
