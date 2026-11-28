import kernel.Basic

/-!
Stage 2 slice: exact natural powers of a nonnegative proper rational interval.

The base is a finite rational endpoint pair with `0 ≤ lower ≤ upper`. Repeated
application of the rational Kaucher product then stays proper and has endpoints
`lower ^ n` and `upper ^ n`. This is a finite rational endpoint theorem: no
division, negative exponent, crossing base, floating-point arithmetic,
rounding, transcendental function or compiled-kernel conformance is claimed.
-/

namespace IntvalpyKernel

namespace Interval

set_option maxHeartbeats 800000

/-- Exact natural power under the rational Kaucher product. -/
def krNatPow : Interval → ℕ → Interval
  | _interval, 0 => ⟨1, 1⟩
  | interval, n + 1 => krMul (krNatPow interval n) interval

/-- A proper interval whose lower endpoint is nonnegative. -/
def nonnegativeProper (interval : Interval) : Prop :=
  0 ≤ interval.lower ∧ interval.lower ≤ interval.upper

/-- The product of two nonnegative proper endpoints is nonnegative proper and
uses only the lower-lower and upper-upper corner products. -/
private lemma krMul_nonnegative_proper_endpoints {left right : Interval}
    (hleft : nonnegativeProper left)
    (hright : nonnegativeProper right) :
    nonnegativeProper (krMul left right) ∧
      (krMul left right).lower = left.lower * right.lower ∧
      (krMul left right).upper = left.upper * right.upper := by
  rcases left with ⟨a, b⟩
  rcases right with ⟨c, d⟩
  simp only [nonnegativeProper] at hleft hright ⊢
  rcases hleft with ⟨ha, hab⟩
  rcases hright with ⟨hc, hcd⟩
  have hb : 0 ≤ b := le_trans ha hab
  have hd : 0 ≤ d := le_trans hc hcd
  have hac_nonneg : 0 ≤ a * c := mul_nonneg ha hc
  have hbd_nonneg : 0 ≤ b * d := mul_nonneg hb hd
  have hac_le_hbd : a * c ≤ b * d := mul_le_mul hab hcd hc hb
  constructor
  · simpa [krMul, posPart_eq_ite, negPart_eq_ite, ha, hb, hc, hd,
      hac_nonneg, hbd_nonneg] using hac_le_hbd
  · constructor
    · simp [krMul, posPart_eq_ite, negPart_eq_ite, ha, hb, hc, hd,
        hac_nonneg]
    · simp [krMul, posPart_eq_ite, negPart_eq_ite, ha, hb, hc, hd,
        hbd_nonneg]

/-- A nonnegative proper base has an exact nonnegative proper natural power
whose endpoints are the ordinary rational powers of the base endpoints. -/
theorem krNatPow_nonnegative_proper (interval : Interval) (n : ℕ)
    (h : nonnegativeProper interval) :
    nonnegativeProper (krNatPow interval n) ∧
      (krNatPow interval n).lower = interval.lower ^ n ∧
      (krNatPow interval n).upper = interval.upper ^ n := by
  induction n with
  | zero =>
      rcases interval with ⟨a, b⟩
      simp [krNatPow, nonnegativeProper]
  | succ n ih =>
      rcases ih with ⟨hproper, hlower, hupper⟩
      have hpow_nonneg : 0 ≤ (krNatPow interval n).lower := by
        rw [hlower]
        exact pow_nonneg h.1 n
      have hpow_proper :
          (krNatPow interval n).lower ≤ (krNatPow interval n).upper := by
        rw [hlower, hupper]
        exact pow_le_pow_left₀ h.1 h.2 n
      have hmul := krMul_nonnegative_proper_endpoints
        (left := krNatPow interval n) (right := interval)
        ⟨hpow_nonneg, hpow_proper⟩ h
      rcases hmul with ⟨hmul_proper, hmul_lower, hmul_upper⟩
      refine ⟨?_, ?_, ?_⟩
      · simpa [krNatPow] using hmul_proper
      · change (krMul (krNatPow interval n) interval).lower =
          interval.lower ^ (n + 1)
        rw [hmul_lower, hlower, pow_succ]
      · change (krMul (krNatPow interval n) interval).upper =
          interval.upper ^ (n + 1)
        rw [hmul_upper, hupper, pow_succ]

end Interval

end IntvalpyKernel
