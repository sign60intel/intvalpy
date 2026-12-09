import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64CrossBinadeDivision

/-!
C4-strict slice 50: automatic binade selection for cross-binade
mixed-sign division (reversed orientation), negative result.

For a positive left operand (`sign = false`, exponent `E1`) and a
negative right operand (`sign = true`, exponent `E2`, possibly
`E2 ≠ E1`), the exact quotient is negative:

```text
mL / (-mR) = -(mL / mR) < 0
```

The magnitude quotient is the accepted cross-binade division core
(`binary64_cross_binade_division_outward`, slice 14) on the sign-stripped
pair `(left, right)`, and the outward containers are its sign-flipped,
order-swapped containers in the output binade `F`: the down container is
the negated ceil container, the up container is the negated floor
container. The right magnitude is a positive normal decode, hence
nonzero.

The `automatic` in the name lives at the checker level: the Python
certificate checker reads `F` from the containers' exponent field and
verifies both containers agree (`output_exponent_consistent`) instead of
taking a separate `output_exponent` witness input. The Lean statement
takes `F` with the same scaled-mantissa range hypotheses as slice 24,
whose reversed negative-result theorem this mirrors.

This covers only canonical mixed-sign normal inputs (`1 ≤ E1, E2 ≤ 2044`,
left `sign = false`, right `sign = true`, mantissas `< 2^52`) with
`1 ≤ F ≤ 2045` and a checked scaled-mantissa range
`0 ≤ scaledMantissa F (mL / mR) ≤ 2^52 - 1` (hence a strictly negative
result). It does not claim the non-reversed orientation (slice 49),
same-binade-only mixed-sign arithmetic, cross-binade mixed-sign
addition, subtraction, multiplication, an automatic policy for choosing
`F` beyond the checked range, IEEE rounding-mode conformance,
overflow/underflow, subnormal, NaN/Infinity, `fenv` or compiled
conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Outward enclosure for the exact negative quotient of a positive left
operand and a negative right operand in (possibly different) input
binades, with a derived output binade `F`. The
containers are the sign-flipped floor/ceil containers of the magnitude
quotient `left / right`, reused from the accepted cross-binade
division core. -/
theorem binary64_automatic_binade_mixed_sign_division_reversed_negative_outward
    (E1 E2 F : Nat) (left right : Bits)
    (F_ge_one : 1 ≤ F)
    (F_le_2045 : F ≤ 2045)
    (left_sign : left.sign = false)
    (right_sign : right.sign = true)
    (left_exponent : left.exponent = E1)
    (right_exponent : right.exponent = E2)
    (_left_mantissa_lt : left.mantissa < 2 ^ 52)
    (_right_mantissa_lt : right.mantissa < 2 ^ 52)
    (scaled_nonneg : 0 ≤ scaledMantissa F (decodePositiveNormal left / decodePositiveNormal right))
    (scaled_le : scaledMantissa F (decodePositiveNormal left / decodePositiveNormal right) ≤ (2 ^ 52 : ℚ) - 1) :
    decodeSigned
        ({ (roundUpPositiveNormal F (decodePositiveNormal left / decodePositiveNormal right)
          scaled_nonneg scaled_le) with sign := true }) ≤
      decodeSigned left / decodeSigned right ∧
    decodeSigned left / decodeSigned right ≤
      decodeSigned
        ({ (roundDownPositiveNormal F (decodePositiveNormal left / decodePositiveNormal right)
          scaled_nonneg scaled_le) with sign := true }) := by
  -- Sign-stripped copies feed the accepted slice-14 core. As in slices
  -- 19–23, no `rw` over magnitudes is used past this point: the 3b-style
  -- containers carry magnitude-mentioning proof arguments and `rw`
  -- through them loops the unifier (`whnf` timeout). The bridge to
  -- `henc` below is by definitional unfolding plus proof irrelevance.
  let leftPos : Bits := { left with sign := false }
  let rightPos : Bits := { right with sign := false }
  have hleftPos_exp : leftPos.exponent = E1 := left_exponent
  have hrightPos_exp : rightPos.exponent = E2 := right_exponent
  have hleftPos_mag : decodePositiveNormal leftPos = decodePositiveNormal left := rfl
  have hrightPos_mag : decodePositiveNormal rightPos = decodePositiveNormal right := rfl
  have hleft : decodeSigned left = decodePositiveNormal left :=
    decodeSigned_of_sign_false left left_sign
  have hright : decodeSigned right = -decodePositiveNormal right :=
    decodeSigned_of_sign_true right right_sign
  have hscaled_nonneg : 0 ≤ scaledMantissa F (decodePositiveNormal leftPos / decodePositiveNormal rightPos) := by
    rw [hleftPos_mag, hrightPos_mag]
    exact scaled_nonneg
  have hscaled_le : scaledMantissa F (decodePositiveNormal leftPos / decodePositiveNormal rightPos) ≤ (2 ^ 52 : ℚ) - 1 := by
    rw [hleftPos_mag, hrightPos_mag]
    exact scaled_le
  have henc := binary64_cross_binade_division_outward E1 E2 F leftPos rightPos
    F_ge_one F_le_2045 hleftPos_exp hrightPos_exp
    _left_mantissa_lt _right_mantissa_lt hscaled_nonneg hscaled_le
  -- henc: divDown ≤ magL / magR ≤ divUp.
  have hdown_eq : decodeSigned ({ (roundUpPositiveNormal F (decodePositiveNormal left / decodePositiveNormal right) scaled_nonneg scaled_le) with sign := true }) =
      -decodePositiveNormal (roundUpPositiveNormal F (decodePositiveNormal left / decodePositiveNormal right) scaled_nonneg scaled_le) := by
    apply decodeSigned_of_sign_true
    rfl
  have hup_eq : decodeSigned ({ (roundDownPositiveNormal F (decodePositiveNormal left / decodePositiveNormal right) scaled_nonneg scaled_le) with sign := true }) =
      -decodePositiveNormal (roundDownPositiveNormal F (decodePositiveNormal left / decodePositiveNormal right) scaled_nonneg scaled_le) := by
    apply decodeSigned_of_sign_true
    rfl
  have hlo : -decodePositiveNormal (roundUpPositiveNormal F (decodePositiveNormal left / decodePositiveNormal right) scaled_nonneg scaled_le) ≤ decodeSigned left / decodeSigned right := by
    rw [hleft, hright]
    rw [show decodePositiveNormal left / (-decodePositiveNormal right) = -(decodePositiveNormal left / decodePositiveNormal right) by ring]
    exact neg_le_neg henc.2
  have hhi : decodeSigned left / decodeSigned right ≤ -decodePositiveNormal (roundDownPositiveNormal F (decodePositiveNormal left / decodePositiveNormal right) scaled_nonneg scaled_le) := by
    rw [hleft, hright]
    rw [show decodePositiveNormal left / (-decodePositiveNormal right) = -(decodePositiveNormal left / decodePositiveNormal right) by ring]
    exact neg_le_neg henc.1
  rw [hdown_eq, hup_eq]
  exact ⟨hlo, hhi⟩

end Binary64

end IntvalpyKernel
