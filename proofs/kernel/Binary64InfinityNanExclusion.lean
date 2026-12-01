import kernel.KernelMathlib
import kernel.Binary64OutOfRangeBoundary

/-!
WP-3 slice 3d3: explicit exclusion of the `exponent = 2047` reserved patterns
from the positive finite binary64 decode domain. The tags below are syntactic
labels for the zero/nonzero mantissa distinction only. They carry no rational
value, no IEEE infinity/NaN semantics, no payload distinction and no exception,
arithmetic, rounding, `fenv` or compiled-conformance claim.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Syntactic tag for a reserved exponent-zero-mantissa or nonzero-mantissa
pattern. This is not a numeric value and not an IEEE infinity/NaN model. -/
inductive NonFiniteTag where
  | infinity
  | nan
  deriving DecidableEq

/-- Reserved positive pattern: positive sign, reserved exponent and a valid
52-bit mantissa field. -/
def reservedPositivePattern (bits : Bits) : Prop :=
  bits.sign = false ∧ bits.exponent = 2047 ∧ bits.mantissa < 2 ^ 52

/-- Zero/nonzero mantissa classification of a reserved pattern. No decode into
`ℚ`, `Float` or any numeric domain is defined for this tag. -/
def classifyReserved (bits : Bits) : NonFiniteTag :=
  if bits.mantissa = 0 then NonFiniteTag.infinity else NonFiniteTag.nan

/-- Reserved-pattern exclusion: a valid reserved pattern is outside the 3d2
finite decode domain, and the syntactic tag is exactly determined by whether
the mantissa is zero. -/
theorem binary64_infinity_nan_exclusion (bits : Bits)
    (hreserved : reservedPositivePattern bits) :
    ¬ validPositiveFinite bits ∧
    (bits.mantissa = 0 ↔ classifyReserved bits = NonFiniteTag.infinity) ∧
    (bits.mantissa ≠ 0 ↔ classifyReserved bits = NonFiniteTag.nan) := by
  rcases hreserved with ⟨_hs, hE, _hm⟩
  constructor
  · intro hv
    rcases hv with ⟨_, hsub | hnorm⟩
    · omega
    · omega
  · constructor
    · unfold classifyReserved
      by_cases hm0 : bits.mantissa = 0
      · simp [hm0]
      · simp [hm0]
    · unfold classifyReserved
      by_cases hm0 : bits.mantissa = 0
      · simp [hm0]
      · simp [hm0]

end Binary64

end IntvalpyKernel
