import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64CrossBinadeSubtractionPositive

/-!
C4-strict slice 42: automatic binade selection for cross-binade
mixed-sign addition, nonpositive result.

For a negative left operand (`sign = true`, exponent `E1`) and a
positive right operand (`sign = false`, exponent `E2`, possibly
`E2 ≠ E1`) whose magnitude does not exceed the left magnitude, the exact
sum is nonpositive:

```text
(-mL) + mR = -(mL - mR) ≤ 0
```

The magnitude difference is exactly the accepted cross-binade
subtraction core (`binary64_cross_binade_subtraction_positive_outward`,
slice 12) on the sign-stripped pair `(left, right)`, and the outward
containers are its sign-flipped, order-swapped containers in the output
binade `F`: the down container is the negated ceil container, the up
container is the negated floor container.

The `automatic` in the name lives at the checker level: the Python
certificate checker reads `F` from the containers' exponent field and
verifies both containers agree (`output_exponent_consistent`) instead of
taking a separate `output_exponent` witness input. The Lean statement
takes `F` with the same scaled-mantissa range hypotheses as slice 27,
whose nonpositive-result theorem this mirrors.

The equality case (`mL = mR`) is possible only when `E1 = E2` with equal
mantissas; there `scaledMantissa F 0 = -2^52`, violating `scaled_nonneg`.
Exact zero is the domain of slice 6 and is excluded here by the checked
scaled-mantissa range — exactly as slice 8 excludes it via `hlow`.

This covers only canonical mixed-sign normal inputs (`1 ≤ E1, E2 ≤ 2044`,
left `sign = true`, right `sign = false`, mantissas `< 2^52`) with
`1 ≤ F ≤ 2045` and a checked scaled-mantissa range
`0 ≤ scaledMantissa F (mL - mR) ≤ 2^52 - 1` (hence a strictly negative
result in practice). It does not claim the positive-result case
(slice 41), the reversed orientation, same-binade-only mixed-sign
arithmetic, cross-binade mixed-sign subtraction, multiplication,
division, an automatic policy for choosing `F` beyond the checked
range, IEEE rounding-mode conformance, overflow/underflow, subnormal,
NaN/Infinity, `fenv` or compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Outward enclosure for the exact nonpositive sum of a negative left
operand and a positive right operand in (possibly different) input
binades, with a derived output binade `F`. The
containers are the sign-flipped floor/ceil containers of the magnitude
difference `left - right`, reused from the accepted cross-binade
subtraction core. -/
theorem binary64_automatic_binade_mixed_sign_addition_nonpositive_outward
    (E1 E2 F : Nat) (left right : Bits)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (left_sign : left.sign = true)
    (right_sign : right.sign = false)
    (left_exponent : left.exponent = E1)
    (right_exponent : right.exponent = E2)
    (_left_mantissa_lt : left.mantissa < 2 ^ 52)
    (_right_mantissa_lt : right.mantissa < 2 ^ 52)
    (scaled_nonneg : 0 ≤ scaledMantissa F (decodePositiveNormal left - decodePositiveNormal right))
    (scaled_le : scaledMantissa F (decodePositiveNormal left - decodePositiveNormal right) ≤ (2 ^ 52 : ℚ) - 1) :
    decodeSigned
        ({ (roundUpPositiveNormal F (decodePositiveNormal left - decodePositiveNormal right)
          scaled_nonneg scaled_le) with sign := true }) ≤
      decodeSigned left + decodeSigned right ∧
    decodeSigned left + decodeSigned right ≤
      decodeSigned
        ({ (roundDownPositiveNormal F (decodePositiveNormal left - decodePositiveNormal right)
          scaled_nonneg scaled_le) with sign := true }) := by
  -- Sign-stripped copies feed the accepted slice-12 core. As in slices
  -- 19–26, no `rw` over magnitudes is used past this point: the 3b-style
  -- containers carry magnitude-mentioning proof arguments and `rw`
  -- through them loops the unifier (`whnf` timeout). The bridge to
  -- `henc` below is by definitional unfolding plus proof irrelevance.
  let leftPos : Bits := { left with sign := false }
  let rightPos : Bits := { right with sign := false }
  have hleftPos_exp : leftPos.exponent = E1 := left_exponent
  have hrightPos_exp : rightPos.exponent = E2 := right_exponent
  have hleftPos_mag : decodePositiveNormal leftPos = decodePositiveNormal left := rfl
  have hrightPos_mag : decodePositiveNormal rightPos = decodePositiveNormal right := rfl
  have hleft : decodeSigned left = -decodePositiveNormal left :=
    decodeSigned_of_sign_true left left_sign
  have hright : decodeSigned right = decodePositiveNormal right :=
    decodeSigned_of_sign_false right right_sign
  have hscaled_nonneg : 0 ≤ scaledMantissa F (decodePositiveNormal leftPos - decodePositiveNormal rightPos) := by
    rw [hleftPos_mag, hrightPos_mag]
    exact scaled_nonneg
  have hscaled_le : scaledMantissa F (decodePositiveNormal leftPos - decodePositiveNormal rightPos) ≤ (2 ^ 52 : ℚ) - 1 := by
    rw [hleftPos_mag, hrightPos_mag]
    exact scaled_le
  have henc := binary64_cross_binade_subtraction_positive_outward E1 E2 F leftPos rightPos
    F_ge_one F_le_2045 hleftPos_exp hrightPos_exp
    _left_mantissa_lt _right_mantissa_lt hscaled_nonneg hscaled_le
  -- henc: subDown ≤ magL - magR ≤ subUp.
  have hdown_eq : decodeSigned ({ (roundUpPositiveNormal F (decodePositiveNormal left - decodePositiveNormal right) scaled_nonneg scaled_le) with sign := true }) =
      -decodePositiveNormal (roundUpPositiveNormal F (decodePositiveNormal left - decodePositiveNormal right) scaled_nonneg scaled_le) := by
    apply decodeSigned_of_sign_true
    rfl
  have hup_eq : decodeSigned ({ (roundDownPositiveNormal F (decodePositiveNormal left - decodePositiveNormal right) scaled_nonneg scaled_le) with sign := true }) =
      -decodePositiveNormal (roundDownPositiveNormal F (decodePositiveNormal left - decodePositiveNormal right) scaled_nonneg scaled_le) := by
    apply decodeSigned_of_sign_true
    rfl
  have hlo : -decodePositiveNormal (roundUpPositiveNormal F (decodePositiveNormal left - decodePositiveNormal right) scaled_nonneg scaled_le) ≤ decodeSigned left + decodeSigned right := by
    rw [hleft, hright]
    rw [show (-decodePositiveNormal left) + decodePositiveNormal right = -(decodePositiveNormal left - decodePositiveNormal right) by ring]
    exact neg_le_neg henc.2
  have hhi : decodeSigned left + decodeSigned right ≤ -decodePositiveNormal (roundDownPositiveNormal F (decodePositiveNormal left - decodePositiveNormal right) scaled_nonneg scaled_le) := by
    rw [hleft, hright]
    rw [show (-decodePositiveNormal left) + decodePositiveNormal right = -(decodePositiveNormal left - decodePositiveNormal right) by ring]
    exact neg_le_neg henc.1
  rw [hdown_eq, hup_eq]
  exact ⟨hlo, hhi⟩

end Binary64

end IntvalpyKernel
