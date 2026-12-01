import kernel.KernelMathlib

/-!
WP-3 slice 3a: an executable bitwise container for positive normal binary64
patterns and an exact rational decode/encode round-trip. The model stores only
`Bool` and natural fields; it does not use Lean `Float` and does not claim IEEE
rounding, arithmetic, subnormal, overflow/underflow, NaN/Infinity, `fenv` or
compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Raw binary64-style fields. Validity is supplied by the constructors and
proof arguments of each slice; this slice covers positive normal fields only. -/
structure Bits where
  sign : Bool
  exponent : Nat
  mantissa : Nat

/-- Canonical container for a positive normal finite pattern. -/
def encodePositiveNormal
    (exponent mantissa : Nat)
    (_exponent_ge_one : 1 ≤ exponent)
    (_exponent_le_2046 : exponent ≤ 2046)
    (_mantissa_lt : mantissa < 2 ^ 52) : Bits where
  sign := false
  exponent := exponent
  mantissa := mantissa

/-- Exact rational value of a binary64-style pattern under the normal finite
formula. The theorem below applies this definition only to positive normal
patterns; this total definition does not assert anything about other classes. -/
def decodePositiveNormal (bits : Bits) : ℚ :=
  ((2 ^ 52 + bits.mantissa : Nat) : ℚ) *
    (2 : ℚ) ^ ((bits.exponent : ℤ) - 1075)

/-- Decode of the canonical positive normal container is the exact rational
value `(2^52 + mantissa) * 2^(exponent - 1075)`, with the exponent computed in
`ℤ` so that negative exponents are not saturated by `Nat` subtraction. -/
theorem binary64_positive_normal_decode_encode
    (exponent mantissa : Nat)
    (_exponent_ge_one : 1 ≤ exponent)
    (_exponent_le_2046 : exponent ≤ 2046)
    (_mantissa_lt : mantissa < 2 ^ 52) :
  decodePositiveNormal
      (encodePositiveNormal exponent mantissa
        _exponent_ge_one _exponent_le_2046 _mantissa_lt) =
    ((2 ^ 52 + mantissa : Nat) : ℚ) *
      (2 : ℚ) ^ ((exponent : ℤ) - 1075) := by
  rfl

end Binary64

end IntvalpyKernel
