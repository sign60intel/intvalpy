import kernel.Basic
import kernel.NonnegativeProperNaturalPower

/-!
Stage 2 slice: exact bounded negative powers of a strictly positive proper
rational interval. The exponent magnitude is bounded by the Python checker to
`1..32`; the Lean theorem uses a natural recursion over the reciprocal of the
base. It proves finite rational endpoint identities only: no zero-crossing,
negative or improper bases, no unbounded exponent certificates, no division
support, no floating-point arithmetic and no compiled-kernel conformance.
-/

namespace IntvalpyKernel

namespace Interval

set_option maxHeartbeats 800000

/-- A proper interval whose lower endpoint is strictly positive. -/
def strictlyPositiveProper (interval : Interval) : Prop :=
  0 < interval.lower ∧ interval.lower ≤ interval.upper

/-- A negative power is the natural power of the reciprocal endpoints. -/
def krNegPow (interval : Interval) (n : ℕ) : Interval :=
  krNatPow (reciprocal interval) n

private lemma reciprocal_strictlyPositiveProper (interval : Interval)
    (h : strictlyPositiveProper interval) :
    strictlyPositiveProper (reciprocal interval) := by
  rcases interval with ⟨a, b⟩
  simp [strictlyPositiveProper, reciprocal] at h ⊢
  have hb : 0 < b := lt_of_lt_of_le h.1 h.2
  constructor
  · exact hb
  · simpa [one_div] using one_div_le_one_div_of_le h.1 h.2

/-- A strictly positive proper base has an exact strictly positive proper
negative power whose endpoints are the natural powers of the reciprocal
endpoints. -/
theorem positive_proper_negative_power (interval : Interval) (n : ℕ)
    (h : strictlyPositiveProper interval) :
    strictlyPositiveProper (krNegPow interval n) ∧
      (krNegPow interval n).lower = (1 / interval.upper) ^ n ∧
      (krNegPow interval n).upper = (1 / interval.lower) ^ n := by
  unfold krNegPow
  have hrec_strict : strictlyPositiveProper (reciprocal interval) :=
    reciprocal_strictlyPositiveProper interval h
  have hrec_nonneg : nonnegativeProper (reciprocal interval) :=
    ⟨le_of_lt hrec_strict.1, hrec_strict.2⟩
  rcases krNatPow_nonnegative_proper (reciprocal interval) n hrec_nonneg with
    ⟨hpow_nonneg, hpow_lower, hpow_upper⟩
  have hpow_lower_pos : 0 < (krNatPow (reciprocal interval) n).lower := by
    rw [hpow_lower]
    exact pow_pos hrec_strict.1 n
  constructor
  · exact ⟨hpow_lower_pos, hpow_nonneg.2⟩
  constructor
  · rw [hpow_lower]
    rfl
  · rw [hpow_upper]
    rfl

end Interval

end IntvalpyKernel
