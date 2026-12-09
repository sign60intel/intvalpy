import kernel.KernelMathlib
import kernel.Binary64NegativeNormalAddition
import kernel.Binary64ZeroSubnormal

/-!
C4-strict slice 62: zero-difference boundary for two positive normal binary64
bit patterns in the same binade (G7a, mirror of slice 6).

When the two patterns share the same exponent field and mantissa, the exact
signed difference is zero:

```text
mL - mL = 0
```

The canonical positive zero container is `sign = false`, `exponent = 0`,
`mantissa = 0`, decoded on the zero/subnormal grid. Both endpoints of the
enclosure are that zero container, so the difference is enclosed exactly.

This covers only canonical positive normal inputs in one binade
(`1 ≤ E ≤ 2044`, `sign = false`, mantissas `< 2^52`) with equal mantissas. It
does not claim nonzero difference, mixed-sign arithmetic, signed-zero
semantics, multiplication, division, cross-binade renormalization, IEEE
rounding-mode conformance, overflow/underflow, subnormal arithmetic,
NaN/Infinity, `fenv` or compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Canonical positive zero container on the zero/subnormal grid. -/
def zeroDifferenceBits : Bits where
  sign := false
  exponent := 0
  mantissa := 0

/-- The canonical zero container decodes to the exact rational zero. -/
theorem decodeSubnormal_zeroDifferenceBits :
    decodeSubnormal zeroDifferenceBits = 0 := by
  simp [decodeSubnormal, zeroDifferenceBits]

/-- Outward enclosure of the exact zero difference of two positive normal
patterns in one binade with equal mantissas. -/
theorem binary64_positive_normal_zero_difference_outward
    (E : Nat) (left right : Bits)
    (_exponent_ge_one : 1 ≤ E)
    (_exponent_le_2044 : E ≤ 2044)
    (left_sign : left.sign = false)
    (right_sign : right.sign = false)
    (left_exponent : left.exponent = E)
    (right_exponent : right.exponent = E)
    (_left_mantissa_lt : left.mantissa < 2 ^ 52)
    (_right_mantissa_lt : right.mantissa < 2 ^ 52)
    (mantissa_eq : left.mantissa = right.mantissa) :
    decodeSubnormal zeroDifferenceBits ≤
        decodeSigned left - decodeSigned right ∧
      decodeSigned left - decodeSigned right ≤
        decodeSubnormal zeroDifferenceBits := by
  have hleft : decodeSigned left = decodePositiveNormal left :=
    decodeSigned_of_sign_false left left_sign
  have hright : decodeSigned right = decodePositiveNormal right :=
    decodeSigned_of_sign_false right right_sign
  have hmag : decodePositiveNormal left = decodePositiveNormal right := by
    simp [decodePositiveNormal, left_exponent, right_exponent, mantissa_eq]
  rw [decodeSubnormal_zeroDifferenceBits, hleft, hright, hmag]
  constructor <;> linarith

end Binary64

end IntvalpyKernel
