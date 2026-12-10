import kernel.KernelMathlib
import kernel.Binary64NegativeNormalZeroDifference

/-!
C4-strict slice 63: exact zero sum for two mixed-sign normal binary64 bit
patterns in the same binade with equal mantissas (G7b).

Exactly one pattern is negative and one is positive; when they share the
exponent field and the mantissa, the exact signed sum is zero:

```text
(-mL) + mL = 0
mL + (-mL) = 0
```

The canonical positive zero container is `sign = false`, `exponent = 0`,
`mantissa = 0`, decoded on the zero/subnormal grid. Both endpoints of the
enclosure are that zero container, so the sum is enclosed exactly.

The statement is orientation-free: the mixed-sign hypothesis is
`left.sign ≠ right.sign`, so a single theorem covers both operand orders
(addition is commutative). The certificate shape is the same-binade
one-exponent shape, mirroring the zero-difference family of slice 6; the
cross-binade and automatic mixed-sign addition claims continue to reject the
exact-zero sub-case through their shifted-range checks, and those shapes are
not claims of this slice.

This covers only canonical mixed-sign normal inputs in one binade
(`1 ≤ E ≤ 2044`, mantissas `< 2^52`) with equal mantissas. It does not claim
nonzero sums, same-sign addition, subtraction, multiplication, division,
signed-zero semantics, cross-binade renormalization, IEEE rounding-mode
conformance, overflow/underflow, subnormal arithmetic, NaN/Infinity, `fenv`
or compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Outward enclosure of the exact zero sum of two mixed-sign normal patterns
in one binade with equal mantissas. -/
theorem binary64_mixed_sign_zero_sum_outward
    (E : Nat) (left right : Bits)
    (_exponent_ge_one : 1 ≤ E)
    (_exponent_le_2044 : E ≤ 2044)
    (left_exponent : left.exponent = E)
    (right_exponent : right.exponent = E)
    (_left_mantissa_lt : left.mantissa < 2 ^ 52)
    (_right_mantissa_lt : right.mantissa < 2 ^ 52)
    (mantissa_eq : left.mantissa = right.mantissa)
    (mixed_sign : left.sign ≠ right.sign) :
    decodeSubnormal zeroDifferenceBits ≤
        decodeSigned left + decodeSigned right ∧
      decodeSigned left + decodeSigned right ≤
        decodeSubnormal zeroDifferenceBits := by
  have hmag : decodePositiveNormal left = decodePositiveNormal right := by
    simp [decodePositiveNormal, left_exponent, right_exponent, mantissa_eq]
  cases hl : left.sign
  · have hr : right.sign = true := by
      cases hr' : right.sign <;> simp_all
    have hleft : decodeSigned left = decodePositiveNormal left :=
      decodeSigned_of_sign_false left hl
    have hright : decodeSigned right = -decodePositiveNormal right :=
      decodeSigned_of_sign_true right hr
    rw [decodeSubnormal_zeroDifferenceBits, hleft, hright, hmag]
    constructor <;> linarith
  · have hr : right.sign = false := by
      cases hr' : right.sign <;> simp_all
    have hleft : decodeSigned left = -decodePositiveNormal left :=
      decodeSigned_of_sign_true left hl
    have hright : decodeSigned right = decodePositiveNormal right :=
      decodeSigned_of_sign_false right hr
    rw [decodeSubnormal_zeroDifferenceBits, hleft, hright, hmag]
    constructor <;> linarith

end Binary64

end IntvalpyKernel
