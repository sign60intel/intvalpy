import kernel.Basic
import kernel.NonnegativeProperNaturalPower
import kernel.PositiveProperNegativePower

/-!
Stage 2 slice: exact bounded natural powers of a strictly negative proper
rational interval. The Python checker bounds the exponent to `0..32`; the Lean
theorem covers every natural exponent by induction on `m`, treating exponents
`2*m` and `2*m+1` separately. Even powers are strictly positive proper with
endpoints `upper^n` and `lower^n`; odd powers are strictly negative proper with
endpoints `lower^n` and `upper^n`. No zero-crossing, nonnegative or improper
bases, unbounded exponent certificates, division support, floating-point
arithmetic or compiled-kernel conformance is claimed.
-/

namespace IntvalpyKernel

namespace Interval

set_option maxHeartbeats 1600000

/-- A proper interval whose upper endpoint is strictly negative. -/
def strictlyNegativeProper (interval : Interval) : Prop :=
  interval.lower ≤ interval.upper ∧ interval.upper < 0

private lemma krMul_negative_negative {left right : Interval}
    (hleft : strictlyNegativeProper left)
    (hright : strictlyNegativeProper right) :
    strictlyPositiveProper (krMul left right) ∧
      (krMul left right).lower = left.upper * right.upper ∧
      (krMul left right).upper = left.lower * right.lower := by
  rcases left with ⟨a, b⟩
  rcases right with ⟨c, d⟩
  simp [strictlyNegativeProper, strictlyPositiveProper] at hleft hright ⊢
  rcases hleft with ⟨hab, hbneg⟩
  rcases hright with ⟨hcd, hdneg⟩
  have ha : a < 0 := lt_of_le_of_lt hab hbneg
  have hc : c < 0 := lt_of_le_of_lt hcd hdneg
  have hna : ¬ 0 ≤ a := not_le_of_gt ha
  have hnb : ¬ 0 ≤ b := not_le_of_gt hbneg
  have hnc : ¬ 0 ≤ c := not_le_of_gt hc
  have hnd : ¬ 0 ≤ d := not_le_of_gt hdneg
  have hbdpos : 0 < b * d := mul_pos_of_neg_of_neg hbneg hdneg
  have hacpos : 0 < a * c := mul_pos_of_neg_of_neg ha hc
  have hle : b * d ≤ a * c := by
    have hab_nonpos : a - b ≤ 0 := sub_nonpos.mpr hab
    have hc_nonpos : c ≤ 0 := le_of_lt hc
    have h1 : 0 ≤ (a - b) * c :=
      mul_nonneg_of_nonpos_of_nonpos hab_nonpos hc_nonpos
    have hcd_nonpos : c - d ≤ 0 := sub_nonpos.mpr hcd
    have hb_nonpos : b ≤ 0 := le_of_lt hbneg
    have h2 : 0 ≤ b * (c - d) :=
      mul_nonneg_of_nonpos_of_nonpos hb_nonpos hcd_nonpos
    have hsum : 0 ≤ (a - b) * c + b * (c - d) := add_nonneg h1 h2
    nlinarith
  have hlower : (krMul ({ lower := a, upper := b } : Interval)
      ({ lower := c, upper := d } : Interval)).lower = b * d := by
    simp [krMul, posPart_eq_ite, negPart_eq_ite, hna, hnb, hnc, hnd,
      hbdpos.le]
  have hupper : (krMul ({ lower := a, upper := b } : Interval)
      ({ lower := c, upper := d } : Interval)).upper = a * c := by
    simp [krMul, posPart_eq_ite, negPart_eq_ite, hna, hnb, hnc, hnd,
      hacpos.le]
  refine ⟨?_, hlower, hupper⟩
  constructor
  · rw [hlower]
    exact hbdpos
  · rw [hlower, hupper]
    exact hle

private lemma krMul_positive_negative {left right : Interval}
    (hleft : strictlyPositiveProper left)
    (hright : strictlyNegativeProper right) :
    strictlyNegativeProper (krMul left right) ∧
      (krMul left right).lower = left.upper * right.lower ∧
      (krMul left right).upper = left.lower * right.upper := by
  rcases left with ⟨a, b⟩
  rcases right with ⟨c, d⟩
  simp [strictlyPositiveProper, strictlyNegativeProper] at hleft hright ⊢
  rcases hleft with ⟨ha, hab⟩
  rcases hright with ⟨hcd, hdneg⟩
  have hb : 0 < b := lt_of_lt_of_le ha hab
  have hc : c < 0 := lt_of_le_of_lt hcd hdneg
  have hpa : 0 ≤ a := le_of_lt ha
  have hpb : 0 ≤ b := le_of_lt hb
  have hna : ¬ 0 ≤ c := not_le_of_gt hc
  have hnd : ¬ 0 ≤ d := not_le_of_gt hdneg
  have hbcneg : b * c < 0 := mul_neg_of_pos_of_neg hb hc
  have hadneg : a * d < 0 := mul_neg_of_pos_of_neg ha hdneg
  have hle : b * c ≤ a * d := by
    have hdc_nonneg : 0 ≤ d - c := sub_nonneg.mpr hcd
    have ha_nonneg : 0 ≤ a := le_of_lt ha
    have h1 : 0 ≤ a * (d - c) := mul_nonneg ha_nonneg hdc_nonneg
    have hab_nonpos : a - b ≤ 0 := sub_nonpos.mpr hab
    have hc_nonpos : c ≤ 0 := le_of_lt hc
    have h2 : 0 ≤ (a - b) * c :=
      mul_nonneg_of_nonpos_of_nonpos hab_nonpos hc_nonpos
    have hsum : 0 ≤ a * (d - c) + (a - b) * c := add_nonneg h1 h2
    nlinarith
  have hlower : (krMul ({ lower := a, upper := b } : Interval)
      ({ lower := c, upper := d } : Interval)).lower = b * c := by
    simp [krMul, posPart_eq_ite, negPart_eq_ite, hpa, hpb, hna, hnd,
      hbcneg.le]
  have hupper : (krMul ({ lower := a, upper := b } : Interval)
      ({ lower := c, upper := d } : Interval)).upper = a * d := by
    simp [krMul, posPart_eq_ite, negPart_eq_ite, hpa, hpb, hna, hnd,
      hadneg.le]
  refine ⟨?_, hlower, hupper⟩
  constructor
  · rw [hlower, hupper]
    exact hle
  · rw [hupper]
    exact mul_neg_of_pos_of_neg ha hdneg

/-- Natural powers of a strictly negative proper base alternate sign: even
powers are strictly positive proper with reversed endpoint powers, odd powers
are strictly negative proper with the endpoint powers in original order. -/
theorem negative_proper_natural_power (interval : Interval) (m : ℕ)
    (h : strictlyNegativeProper interval) :
    strictlyPositiveProper (krNatPow interval (2 * m)) ∧
      (krNatPow interval (2 * m)).lower = interval.upper ^ (2 * m) ∧
      (krNatPow interval (2 * m)).upper = interval.lower ^ (2 * m) ∧
    strictlyNegativeProper (krNatPow interval (2 * m + 1)) ∧
      (krNatPow interval (2 * m + 1)).lower = interval.lower ^ (2 * m + 1) ∧
      (krNatPow interval (2 * m + 1)).upper = interval.upper ^ (2 * m + 1) := by
  induction m with
  | zero =>
      have hone : strictlyPositiveProper (⟨1, 1⟩ : Interval) := by
        norm_num [strictlyPositiveProper]
      rcases krMul_positive_negative
        (left := (⟨1, 1⟩ : Interval)) (right := interval) hone h with
        ⟨hmul_proper, hmul_lower, hmul_upper⟩
      refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
      · simpa [krNatPow] using hone
      · simp [krNatPow]
      · simp [krNatPow]
      · simpa [krNatPow] using hmul_proper
      · rw [show 2 * 0 + 1 = 1 by norm_num]
        change (krMul (⟨1, 1⟩ : Interval) interval).lower = interval.lower ^ 1
        rw [hmul_lower]
        norm_num
      · rw [show 2 * 0 + 1 = 1 by norm_num]
        change (krMul (⟨1, 1⟩ : Interval) interval).upper = interval.upper ^ 1
        rw [hmul_upper]
        norm_num
  | succ m ih =>
      rcases ih with ⟨heven, heven_lower, heven_upper, hodd, hodd_lower, hodd_upper⟩
      have htwo : 2 * (m + 1) = 2 * m + 1 + 1 := by omega
      have hnext_even : strictlyPositiveProper
          (krMul (krNatPow interval (2 * m + 1)) interval) :=
        (krMul_negative_negative
          (left := krNatPow interval (2 * m + 1)) (right := interval)
          hodd h).1
      have hnext_even_lower :
          (krMul (krNatPow interval (2 * m + 1)) interval).lower =
            interval.upper ^ (2 * m + 1) * interval.upper := by
        rw [(krMul_negative_negative
          (left := krNatPow interval (2 * m + 1)) (right := interval)
          hodd h).2.1, hodd_upper]
      have hnext_even_upper :
          (krMul (krNatPow interval (2 * m + 1)) interval).upper =
            interval.lower ^ (2 * m + 1) * interval.lower := by
        rw [(krMul_negative_negative
          (left := krNatPow interval (2 * m + 1)) (right := interval)
          hodd h).2.2, hodd_lower]
      have heven_next : strictlyPositiveProper
          (krNatPow interval (2 * (m + 1))) := by
        rw [htwo]
        exact hnext_even
      have heven_next_lower :
          (krNatPow interval (2 * (m + 1))).lower =
            interval.upper ^ (2 * (m + 1)) := by
        rw [htwo]
        change (krMul (krNatPow interval (2 * m + 1)) interval).lower =
          interval.upper ^ (2 * m + 1 + 1)
        rw [hnext_even_lower, ← pow_succ]
      have heven_next_upper :
          (krNatPow interval (2 * (m + 1))).upper =
            interval.lower ^ (2 * (m + 1)) := by
        rw [htwo]
        change (krMul (krNatPow interval (2 * m + 1)) interval).upper =
          interval.lower ^ (2 * m + 1 + 1)
        rw [hnext_even_upper, ← pow_succ]
      have hodd_next_mul := krMul_positive_negative
        (left := krNatPow interval (2 * (m + 1))) (right := interval)
        heven_next h
      rcases hodd_next_mul with ⟨hodd_next, hodd_next_lower, hodd_next_upper⟩
      refine ⟨heven_next, heven_next_lower, heven_next_upper, ?_, ?_, ?_⟩
      · simpa [krNatPow] using hodd_next
      · rw [show krNatPow interval (2 * (m + 1) + 1) =
            krMul (krNatPow interval (2 * (m + 1))) interval by rfl]
        rw [hodd_next_lower, heven_next_upper, pow_succ]
      · rw [show krNatPow interval (2 * (m + 1) + 1) =
            krMul (krNatPow interval (2 * (m + 1))) interval by rfl]
        rw [hodd_next_upper, heven_next_lower, pow_succ]

end Interval

end IntvalpyKernel
