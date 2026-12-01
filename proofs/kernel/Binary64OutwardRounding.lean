import kernel.KernelMathlib
import kernel.Binary64PositiveNormal

/-!
WP-3 slice 3b: outward binary64 rounding for rational values whose scaled
mantissa lies inside the positive normal significand range. The theorem returns
the canonical positive-normal bit containers produced by `floor`/`ceil` of the
scaled mantissa and proves that their exact rational decodes enclose the input.

This covers only the declared safe scaled-mantissa range in one normal binade.
It does not claim IEEE rounding-mode conformance, arithmetic, overflow,
underflow, subnormal, NaN/Infinity, process `fenv` or compiled conformance.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Spacing of positive normal binary64 values with exponent field `E`. -/
def positiveNormalStep (E : Nat) : ℚ :=
  (2 : ℚ) ^ ((E : ℤ) - 1075)

/-- Distance of an exact rational value above the lower significand boundary,
measured in units of `positiveNormalStep E`. -/
def scaledMantissa (E : Nat) (x : ℚ) : ℚ :=
  x / positiveNormalStep E - (2 ^ 52 : ℚ)

/-- Canonical positive-normal container from an integer significand offset. -/
def encodeMantissa (E : Nat) (m : ℤ) (_hm0 : 0 ≤ m) (_hm : m < 2 ^ 52) : Bits where
  sign := false
  exponent := E
  mantissa := m.toNat

lemma floor_nonneg (E : Nat) (x : ℚ) (h : 0 ≤ scaledMantissa E x) :
    0 ≤ Int.floor (scaledMantissa E x) :=
  Int.floor_nonneg.mpr h

lemma ceil_le_bound (E : Nat) (x : ℚ)
    (h : scaledMantissa E x ≤ (2 ^ 52 : ℚ) - 1) :
    Int.ceil (scaledMantissa E x) ≤ (2 ^ 52 - 1 : ℤ) := by
  rw [Int.ceil_le]
  norm_num at h ⊢
  exact h

lemma floor_lt_bound (E : Nat) (x : ℚ)
    (h : scaledMantissa E x ≤ (2 ^ 52 : ℚ) - 1) :
    Int.floor (scaledMantissa E x) < 2 ^ 52 := by
  have hle := Int.floor_le_ceil (scaledMantissa E x)
  have hc := ceil_le_bound E x h
  omega

lemma ceil_nonneg (E : Nat) (x : ℚ) (h : 0 ≤ scaledMantissa E x) :
    0 ≤ Int.ceil (scaledMantissa E x) := by
  exact le_trans (floor_nonneg E x h) (Int.floor_le_ceil (scaledMantissa E x))

lemma ceil_lt_bound (E : Nat) (x : ℚ)
    (h : scaledMantissa E x ≤ (2 ^ 52 : ℚ) - 1) :
    Int.ceil (scaledMantissa E x) < 2 ^ 52 := by
  have hc := ceil_le_bound E x h
  omega

/-- Downward positive-normal bit container from the scaled mantissa floor. -/
def roundDownPositiveNormal (E : Nat) (x : ℚ)
    (h0 : 0 ≤ scaledMantissa E x)
    (hle : scaledMantissa E x ≤ (2 ^ 52 : ℚ) - 1) : Bits :=
  encodeMantissa E (Int.floor (scaledMantissa E x))
    (floor_nonneg E x h0) (floor_lt_bound E x hle)

/-- Upward positive-normal bit container from the scaled mantissa ceiling. -/
def roundUpPositiveNormal (E : Nat) (x : ℚ)
    (h0 : 0 ≤ scaledMantissa E x)
    (hle : scaledMantissa E x ≤ (2 ^ 52 : ℚ) - 1) : Bits :=
  encodeMantissa E (Int.ceil (scaledMantissa E x))
    (ceil_nonneg E x h0) (ceil_lt_bound E x hle)

lemma decode_encode_mantissa (E : Nat) (m : ℤ) (hm0 : 0 ≤ m) (hm : m < 2 ^ 52) :
    decodePositiveNormal (encodeMantissa E m hm0 hm) =
      ((2 ^ 52 : ℚ) + (m : ℚ)) * positiveNormalStep E := by
  have hm_cast : ((m.toNat : Nat) : ℚ) = (m : ℚ) := by
    exact_mod_cast Int.toNat_of_nonneg hm0
  simp [decodePositiveNormal, encodeMantissa, positiveNormalStep, hm_cast]
  norm_num

/-- Outward enclosure for exact rational values inside the safe positive-normal
scaled-mantissa range. The exponent field is a declared normal binade that is
not the top binade. -/
theorem binary64_positive_normal_outward_rounding
    (E : Nat) (x : ℚ)
    (_exponent_ge_one : 1 ≤ E)
    (_exponent_le_2045 : E ≤ 2045)
    (scaled_nonneg : 0 ≤ scaledMantissa E x)
    (scaled_le_bound : scaledMantissa E x ≤ (2 ^ 52 : ℚ) - 1) :
    decodePositiveNormal (roundDownPositiveNormal E x scaled_nonneg scaled_le_bound) ≤ x ∧
      x ≤ decodePositiveNormal (roundUpPositiveNormal E x scaled_nonneg scaled_le_bound) := by
  let s := scaledMantissa E x
  let step := positiveNormalStep E
  have hstep_pos : 0 < step := by
    dsimp [step, positiveNormalStep]
    positivity
  have hstep_ne : step ≠ 0 := ne_of_gt hstep_pos
  have hx_eq : x = ((2 ^ 52 : ℚ) + s) * step := by
    dsimp [s, step, scaledMantissa, positiveNormalStep] at *
    field_simp [hstep_ne]
    ring
  have hfloor_le : ((Int.floor s : ℤ) : ℚ) ≤ s := Int.floor_le s
  have hs_le_ceil : s ≤ ((Int.ceil s : ℤ) : ℚ) := Int.le_ceil s
  constructor
  · rw [show decodePositiveNormal
          (roundDownPositiveNormal E x scaled_nonneg scaled_le_bound) =
          ((2 ^ 52 : ℚ) + (Int.floor s : ℚ)) * step by
          dsimp [roundDownPositiveNormal, s]
          rw [decode_encode_mantissa]]
    rw [hx_eq]
    nlinarith [mul_le_mul_of_nonneg_right hfloor_le (le_of_lt hstep_pos)]
  · rw [show decodePositiveNormal
          (roundUpPositiveNormal E x scaled_nonneg scaled_le_bound) =
          ((2 ^ 52 : ℚ) + (Int.ceil s : ℚ)) * step by
          dsimp [roundUpPositiveNormal, s]
          rw [decode_encode_mantissa]]
    rw [hx_eq]
    nlinarith [mul_le_mul_of_nonneg_right hs_le_ceil (le_of_lt hstep_pos)]

end Binary64

end IntvalpyKernel
