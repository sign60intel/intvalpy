import kernel.KernelMathlib
import kernel.Binary64PositiveNormal

set_option exponentiation.threshold 2048

/-!
WP-3 slice 3d1: outward enclosure for exact rational values on the positive
zero/subnormal binary64 grid. Mantissa `0` is positive zero and mantissas
`1 ... 2^52 - 1` are positive subnormal values. The model stores only `Bool`
and natural fields; it does not claim the normal/subnormal transition,
overflow/underflow policy, NaN/Infinity, arithmetic, IEEE rounding-mode
conformance, process `fenv` or compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Spacing of positive zero/subnormal binary64 values. -/
def subnormalStep : ℚ :=
  (2 : ℚ) ^ (-1074 : ℤ)

/-- Number of subnormal steps needed to represent an exact rational value. -/
def scaledSubnormal (x : ℚ) : ℚ :=
  x / subnormalStep

/-- Canonical positive zero/subnormal container from an integer significand. -/
def encodeSubnormalMantissa
    (m : ℤ) (_hm0 : 0 ≤ m) (_hm : m < 2 ^ 52) : Bits where
  sign := false
  exponent := 0
  mantissa := m.toNat

/-- Exact rational decode of a zero/subnormal-style bit container. This total
definition does not by itself assert that the pattern is in the declared range. -/
def decodeSubnormal (bits : Bits) : ℚ :=
  (bits.mantissa : ℚ) * subnormalStep

/-- The floor significand is nonnegative when the scaled value is nonnegative. -/
lemma subnormal_floor_nonneg (x : ℚ) (h : 0 ≤ scaledSubnormal x) :
    0 ≤ Int.floor (scaledSubnormal x) :=
  Int.floor_nonneg.mpr h

/-- The ceiling significand stays below `2^52` at the declared upper bound. -/
lemma subnormal_ceil_le_bound (x : ℚ)
    (h : scaledSubnormal x ≤ (2 ^ 52 : ℚ) - 1) :
    Int.ceil (scaledSubnormal x) ≤ (2 ^ 52 - 1 : ℤ) := by
  rw [Int.ceil_le]
  norm_num at h ⊢
  exact h

/-- The floor significand stays below `2^52` at the declared upper bound. -/
lemma subnormal_floor_lt_bound (x : ℚ)
    (h : scaledSubnormal x ≤ (2 ^ 52 : ℚ) - 1) :
    Int.floor (scaledSubnormal x) < 2 ^ 52 := by
  have hle := Int.floor_le_ceil (scaledSubnormal x)
  have hc := subnormal_ceil_le_bound x h
  omega

/-- The ceiling significand is nonnegative when the scaled value is nonnegative. -/
lemma subnormal_ceil_nonneg (x : ℚ) (h : 0 ≤ scaledSubnormal x) :
    0 ≤ Int.ceil (scaledSubnormal x) :=
  le_trans (subnormal_floor_nonneg x h) (Int.floor_le_ceil (scaledSubnormal x))

/-- The ceiling significand stays below `2^52` at the declared upper bound. -/
lemma subnormal_ceil_lt_bound (x : ℚ)
    (h : scaledSubnormal x ≤ (2 ^ 52 : ℚ) - 1) :
    Int.ceil (scaledSubnormal x) < 2 ^ 52 := by
  have hc := subnormal_ceil_le_bound x h
  omega

/-- Canonical lower endpoint container for the declared scaled range. -/
def roundDownSubnormal (x : ℚ)
    (h0 : 0 ≤ scaledSubnormal x)
    (hle : scaledSubnormal x ≤ (2 ^ 52 : ℚ) - 1) : Bits :=
  encodeSubnormalMantissa (Int.floor (scaledSubnormal x))
    (subnormal_floor_nonneg x h0) (subnormal_floor_lt_bound x hle)

/-- Canonical upper endpoint container for the declared scaled range. -/
def roundUpSubnormal (x : ℚ)
    (h0 : 0 ≤ scaledSubnormal x)
    (hle : scaledSubnormal x ≤ (2 ^ 52 : ℚ) - 1) : Bits :=
  encodeSubnormalMantissa (Int.ceil (scaledSubnormal x))
    (subnormal_ceil_nonneg x h0) (subnormal_ceil_lt_bound x hle)

/-- Decoding a canonical significand recovers exactly `m * step0`. -/
lemma decode_encode_subnormal (m : ℤ) (hm0 : 0 ≤ m) (hm : m < 2 ^ 52) :
    decodeSubnormal (encodeSubnormalMantissa m hm0 hm) = (m : ℚ) * subnormalStep := by
  have hm_cast : ((m.toNat : Nat) : ℚ) = (m : ℚ) := by
    exact_mod_cast Int.toNat_of_nonneg hm0
  simp [decodeSubnormal, encodeSubnormalMantissa, hm_cast]

/-- A canonical significand decodes to zero exactly when it is the zero
significand. This is the formal distinction between positive zero and a
positive subnormal value. -/
lemma decode_subnormal_zero_iff (m : ℤ) (hm0 : 0 ≤ m) (hm : m < 2 ^ 52) :
    decodeSubnormal (encodeSubnormalMantissa m hm0 hm) = 0 ↔ m = 0 := by
  rw [decode_encode_subnormal]
  have hstep_ne : subnormalStep ≠ 0 := by
    dsimp [subnormalStep]
    positivity
  constructor
  · intro h
    have hm_rat : (m : ℚ) = 0 := by
      exact (mul_eq_zero.mp h).resolve_right hstep_ne
    exact_mod_cast hm_rat
  · intro h
    rw [h]
    simp

/-- Outward enclosure of an exact rational value on the declared positive
zero/subnormal grid. The input need not be representable: the result is an
enclosure by canonical floor/ceil bit containers, not an exact conversion. -/
theorem binary64_zero_subnormal_outward
    (x : ℚ)
    (scaled_nonneg : 0 ≤ scaledSubnormal x)
    (scaled_le_bound : scaledSubnormal x ≤ (2 ^ 52 : ℚ) - 1) :
    decodeSubnormal (roundDownSubnormal x scaled_nonneg scaled_le_bound) ≤ x ∧
      x ≤ decodeSubnormal (roundUpSubnormal x scaled_nonneg scaled_le_bound) := by
  let s := scaledSubnormal x
  let step := subnormalStep
  have hstep_pos : 0 < step := by
    dsimp [step, subnormalStep]
    positivity
  have hstep_ne : step ≠ 0 := ne_of_gt hstep_pos
  have hx_eq : x = s * step := by
    dsimp [s, step, scaledSubnormal, subnormalStep] at *
    field_simp [hstep_ne]
  have hfloor_le : ((Int.floor s : ℤ) : ℚ) ≤ s := Int.floor_le s
  have hs_le_ceil : s ≤ ((Int.ceil s : ℤ) : ℚ) := Int.le_ceil s
  constructor
  · rw [show decodeSubnormal (roundDownSubnormal x scaled_nonneg scaled_le_bound) =
          ((Int.floor s : ℤ) : ℚ) * step by
          dsimp [roundDownSubnormal, s]
          rw [decode_encode_subnormal]]
    rw [hx_eq]
    exact mul_le_mul_of_nonneg_right hfloor_le (le_of_lt hstep_pos)
  · rw [show decodeSubnormal (roundUpSubnormal x scaled_nonneg scaled_le_bound) =
          ((Int.ceil s : ℤ) : ℚ) * step by
          dsimp [roundUpSubnormal, s]
          rw [decode_encode_subnormal]]
    rw [hx_eq]
    exact mul_le_mul_of_nonneg_right hs_le_ceil (le_of_lt hstep_pos)

end Binary64

end IntvalpyKernel
