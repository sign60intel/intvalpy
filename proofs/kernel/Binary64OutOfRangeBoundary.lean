import kernel.KernelMathlib
import kernel.Binary64ZeroSubnormal

set_option exponentiation.threshold 2048

/-!
WP-3 slice 3d2: finite-range boundary policy for the bitwise positive binary64
model. `finiteUpperBound = 2^1024` is a strict upper bound on all valid
positive finite decodes, so no valid finite container can enclose a rational
value at or above that declared bound. For `0 < x < 2^-1074`, the canonical
3d1 floor/ceil containers are positive zero and the least positive subnormal.
This is not an overflow-threshold, exception-flag, infinity/NaN, normal/
subnormal transition, arithmetic, IEEE-mode, `fenv` or compiled-conformance
claim.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Declared strict upper bound for all valid positive finite decodes. This is
not the largest finite binary64 value and not an overflow threshold. -/
def finiteUpperBound : ℚ :=
  (2 : ℚ) ^ (1024 : ℕ)

/-- Validity predicate for the positive finite bit patterns of the model. -/
def validPositiveFinite (bits : Bits) : Prop :=
  bits.sign = false ∧
    ((bits.exponent = 0 ∧ bits.mantissa < 2 ^ 52) ∨
      (1 ≤ bits.exponent ∧ bits.exponent ≤ 2046 ∧ bits.mantissa < 2 ^ 52))

/-- Exact rational decode of a positive finite-style bit container. The total
definition does not itself assert that the pattern is valid. -/
def decodePositiveFinite (bits : Bits) : ℚ :=
  if bits.exponent = 0 then
    decodeSubnormal bits
  else
    decodePositiveNormal bits

/-- Every canonical zero/subnormal decode stays below the declared bound. -/
lemma subnormal_lt_finite_upper_bound (bits : Bits) (hm : bits.mantissa < 2 ^ 52) :
    decodeSubnormal bits < finiteUpperBound := by
  have hmle : (bits.mantissa : ℚ) ≤ (2 ^ 52 : ℚ) := by
    exact_mod_cast Nat.le_of_lt hm
  have hstep_nonneg : 0 ≤ subnormalStep := by
    dsimp [subnormalStep]
    positivity
  have hle : (bits.mantissa : ℚ) * subnormalStep ≤
      (2 ^ 52 : ℚ) * subnormalStep :=
    mul_le_mul_of_nonneg_right hmle hstep_nonneg
  have hsmall : (2 ^ 52 : ℚ) * subnormalStep < 1 := by
    dsimp [subnormalStep]
    norm_num
  have hlarge : (1 : ℚ) < finiteUpperBound := by
    dsimp [finiteUpperBound]
    norm_num
  dsimp [decodeSubnormal]
  linarith

/-- Every canonical positive-normal decode below the top binade stays below the
declared bound. -/
lemma normal_lt_finite_upper_bound (bits : Bits)
    (_hE1 : 1 ≤ bits.exponent) (hE2046 : bits.exponent ≤ 2046)
    (hm : bits.mantissa < 2 ^ 52) :
    decodePositiveNormal bits < finiteUpperBound := by
  have hmant_nat : 2 ^ 52 + bits.mantissa < 2 ^ 53 := by
    omega
  have hmant_rat : ((2 ^ 52 + bits.mantissa : Nat) : ℚ) < (2 ^ 53 : ℚ) := by
    exact_mod_cast hmant_nat
  have hE_int : (bits.exponent : ℤ) - 1075 ≤ (971 : ℤ) := by
    omega
  have hpow_le : (2 : ℚ) ^ ((bits.exponent : ℤ) - 1075) ≤
      (2 : ℚ) ^ (971 : ℤ) :=
    zpow_le_zpow_right₀ (by norm_num) hE_int
  have hpow_pos : 0 < (2 : ℚ) ^ ((bits.exponent : ℤ) - 1075) := by
    positivity
  have h1 : ((2 ^ 52 + bits.mantissa : Nat) : ℚ) *
        (2 : ℚ) ^ ((bits.exponent : ℤ) - 1075) <
      (2 ^ 53 : ℚ) * (2 : ℚ) ^ ((bits.exponent : ℤ) - 1075) :=
    mul_lt_mul_of_pos_right hmant_rat hpow_pos
  have h2 : (2 ^ 53 : ℚ) * (2 : ℚ) ^ ((bits.exponent : ℤ) - 1075) ≤
      (2 ^ 53 : ℚ) * (2 : ℚ) ^ (971 : ℤ) :=
    mul_le_mul_of_nonneg_left hpow_le (by positivity)
  have h3 : (2 ^ 53 : ℚ) * (2 : ℚ) ^ (971 : ℤ) = finiteUpperBound := by
    dsimp [finiteUpperBound]
    norm_num [zpow_natCast]
  dsimp [decodePositiveNormal]
  rw [h3] at h2
  exact lt_of_lt_of_le h1 h2

/-- Every valid positive finite decode stays below the declared bound. -/
lemma decode_positive_finite_lt_upper_bound (bits : Bits)
    (hv : validPositiveFinite bits) :
    decodePositiveFinite bits < finiteUpperBound := by
  rcases hv with ⟨_, hsub | hnorm⟩
  · dsimp [decodePositiveFinite]
    rw [ite_eq_left hsub.1]
    exact subnormal_lt_finite_upper_bound bits hsub.2
  · dsimp [decodePositiveFinite]
    have hzero : bits.exponent ≠ 0 := by omega
    rw [ite_eq_right hzero]
    exact normal_lt_finite_upper_bound bits hnorm.1 hnorm.2.1 hnorm.2.2

/-- The subnormal scaling of a positive value is positive. -/
lemma underflow_scaled_pos (x : ℚ) (hx0 : 0 < x) :
    0 < scaledSubnormal x := by
  dsimp [scaledSubnormal]
  exact div_pos hx0 (by dsimp [subnormalStep]; positivity)

/-- A value below one subnormal step scales below one. -/
lemma underflow_scaled_lt_one (x : ℚ) (hxstep : x < subnormalStep) :
    scaledSubnormal x < 1 := by
  dsimp [scaledSubnormal]
  exact (div_lt_one (by dsimp [subnormalStep]; positivity)).mpr hxstep

/-- Nonnegative scaling for the 3d1 underflow enclosure. -/
lemma underflowScaledNonneg (x : ℚ) (hx0 : 0 < x) :
    0 ≤ scaledSubnormal x :=
  le_of_lt (underflow_scaled_pos x hx0)

/-- The 3d1 scaled upper bound is automatic in the underflow region. -/
lemma underflowScaledLeBound (x : ℚ) (hxstep : x < subnormalStep) :
    scaledSubnormal x ≤ (2 ^ 52 : ℚ) - 1 := by
  have hs1 := underflow_scaled_lt_one x hxstep
  norm_num at hs1 ⊢
  linarith

/-- The canonical underflow lower significand is zero. -/
lemma underflow_floor_zero (x : ℚ) (hx0 : 0 < x) (hxstep : x < subnormalStep) :
    Int.floor (scaledSubnormal x) = 0 := by
  rw [Int.floor_eq_iff]
  norm_num
  exact ⟨le_of_lt (underflow_scaled_pos x hx0), underflow_scaled_lt_one x hxstep⟩

/-- The canonical underflow upper significand is one. -/
lemma underflow_ceil_one (x : ℚ) (hx0 : 0 < x) (hxstep : x < subnormalStep) :
    Int.ceil (scaledSubnormal x) = 1 := by
  rw [Int.ceil_eq_iff]
  norm_num
  exact ⟨underflow_scaled_pos x hx0, le_of_lt (underflow_scaled_lt_one x hxstep)⟩

/-- Finite-range boundary policy: no valid finite enclosure at or above the
declared bound, and the canonical zero/least-subnormal bracket below one step.
-/
theorem binary64_out_of_range_boundary (x : ℚ) :
    (finiteUpperBound ≤ x →
      ¬ ∃ bits : Bits, validPositiveFinite bits ∧ x ≤ decodePositiveFinite bits) ∧
    (∀ (hx0 : 0 < x) (hxstep : x < subnormalStep),
      decodeSubnormal (roundDownSubnormal x
        (underflowScaledNonneg x hx0) (underflowScaledLeBound x hxstep)) = 0 ∧
      decodeSubnormal (roundUpSubnormal x
        (underflowScaledNonneg x hx0) (underflowScaledLeBound x hxstep)) =
          subnormalStep ∧
      decodeSubnormal (roundDownSubnormal x
        (underflowScaledNonneg x hx0) (underflowScaledLeBound x hxstep)) ≤ x ∧
      x ≤ decodeSubnormal (roundUpSubnormal x
        (underflowScaledNonneg x hx0) (underflowScaledLeBound x hxstep))) := by
  constructor
  · intro hx hfinite
    rcases hfinite with ⟨bits, hv, hle⟩
    have hlt := decode_positive_finite_lt_upper_bound bits hv
    linarith
  · intro hx0 hxstep
    have hfloor0 := underflow_floor_zero x hx0 hxstep
    have hceil1 := underflow_ceil_one x hx0 hxstep
    have hdown0 : decodeSubnormal (roundDownSubnormal x
        (underflowScaledNonneg x hx0) (underflowScaledLeBound x hxstep)) =
        ((Int.floor (scaledSubnormal x) : ℤ) : ℚ) * subnormalStep := by
      dsimp [roundDownSubnormal]
      rw [decode_encode_subnormal]
    rw [hfloor0] at hdown0
    norm_num at hdown0
    have hup1 : decodeSubnormal (roundUpSubnormal x
        (underflowScaledNonneg x hx0) (underflowScaledLeBound x hxstep)) =
        ((Int.ceil (scaledSubnormal x) : ℤ) : ℚ) * subnormalStep := by
      dsimp [roundUpSubnormal]
      rw [decode_encode_subnormal]
    rw [hceil1] at hup1
    norm_num at hup1
    have henclose := binary64_zero_subnormal_outward x
      (underflowScaledNonneg x hx0) (underflowScaledLeBound x hxstep)
    exact ⟨hdown0, hup1, henclose.1, henclose.2⟩

end Binary64

end IntvalpyKernel
