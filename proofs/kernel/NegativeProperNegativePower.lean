import kernel.Basic
import kernel.NegativeProperNaturalPower
import kernel.PositiveProperNegativePower

/-!
Stage 2 slice: exact bounded negative powers of a strictly negative proper
rational interval. The Python checker bounds the exponent magnitude to `1..32`;
the Lean theorem covers every natural magnitude `n` by reducing the negative
power to the natural power of the reciprocal. The reciprocal of a strictly
negative proper interval is strictly negative proper, so even magnitudes give a
strictly positive proper result and odd magnitudes give a strictly negative
proper result. No zero-crossing, nonnegative or improper bases, unbounded
exponent certificates, division support, floating-point arithmetic or compiled
kernel conformance is claimed.
-/

namespace IntvalpyKernel

namespace Interval

set_option maxHeartbeats 800000

private lemma reciprocal_strictlyNegativeProper (interval : Interval)
    (h : strictlyNegativeProper interval) :
    strictlyNegativeProper (reciprocal interval) := by
  rcases interval with ⟨a, b⟩
  simp [strictlyNegativeProper, reciprocal] at h ⊢
  have ha : a < 0 := lt_of_le_of_lt h.1 h.2
  constructor
  · have hposb : 0 < -b := neg_pos.mpr h.2
    have hneg : -b ≤ -a := neg_le_neg h.1
    have hinv : 1 / (-a) ≤ 1 / (-b) := one_div_le_one_div_of_le hposb hneg
    have h1 : 1 / (-a) = -(1 / a) := by ring
    have h2 : 1 / (-b) = -(1 / b) := by ring
    rw [h1, h2] at hinv
    have hinv' : -(a⁻¹) ≤ -(b⁻¹) := by simpa [one_div] using hinv
    exact neg_le_neg_iff.mp hinv'
  · exact ha

/-- A strictly negative proper base has exact bounded negative powers. Even
magnitudes give a strictly positive proper result; odd magnitudes give a
strictly negative proper result. -/
theorem negative_proper_negative_power (interval : Interval) (n : ℕ)
    (h : strictlyNegativeProper interval) :
    strictlyPositiveProper (krNegPow interval (2 * n)) ∧
      (krNegPow interval (2 * n)).lower = (1 / interval.lower) ^ (2 * n) ∧
      (krNegPow interval (2 * n)).upper = (1 / interval.upper) ^ (2 * n) ∧
    strictlyNegativeProper (krNegPow interval (2 * n + 1)) ∧
      (krNegPow interval (2 * n + 1)).lower = (1 / interval.upper) ^ (2 * n + 1) ∧
      (krNegPow interval (2 * n + 1)).upper = (1 / interval.lower) ^ (2 * n + 1) := by
  have hrec : strictlyNegativeProper (reciprocal interval) :=
    reciprocal_strictlyNegativeProper interval h
  rcases negative_proper_natural_power (reciprocal interval) n hrec with
    ⟨heven, heven_lower, heven_upper, hodd, hodd_lower, hodd_upper⟩
  refine ⟨heven, ?_, ?_, hodd, ?_, ?_⟩
  · unfold krNegPow
    rw [heven_lower]
    rfl
  · unfold krNegPow
    rw [heven_upper]
    rfl
  · unfold krNegPow
    rw [hodd_lower]
    rfl
  · unfold krNegPow
    rw [hodd_upper]
    rfl

end Interval

end IntvalpyKernel
