import kernel.Basic
import kernel.NonnegativeProperNaturalPower

/-!
Stage 2 slice: isotone Kaucher division inclusion when the denominator is a
zero-free proper interval in the reversed Kaucher order and the numerator is a
nonnegative proper interval. The theorem recomputes reciprocal endpoints and
the exact rational Kaucher product and proves the inclusion inequality for the
division results. It claims nothing about zero-containing denominators,
negative improper denominators, improper numerators, full division support,
floating-point arithmetic or compiled-kernel conformance.
-/

namespace IntvalpyKernel

namespace Interval

set_option maxHeartbeats 800000

/-- A reversed-order interval whose endpoints are strictly positive. -/
def positiveImproper (interval : Interval) : Prop :=
  interval.upper < interval.lower ∧ 0 < interval.upper

private lemma reciprocal_positiveImproper (interval : Interval)
    (h : positiveImproper interval) :
    positiveImproper (reciprocal interval) := by
  rcases interval with ⟨a, b⟩
  simp [positiveImproper, reciprocal] at h ⊢
  have ha : 0 < a := lt_trans h.2 h.1
  constructor
  · simpa [one_div] using one_div_lt_one_div_of_lt h.2 h.1
  · exact ha

private lemma included_reciprocal_positiveImproper {inner outer : Interval}
    (inclusion : Included inner outer)
    (inner_h : positiveImproper inner)
    (outer_h : positiveImproper outer) :
    Included (reciprocal inner) (reciprocal outer) := by
  rcases inner with ⟨a, b⟩
  rcases outer with ⟨c, d⟩
  simp [positiveImproper, Included, reciprocal] at inclusion inner_h outer_h ⊢
  rcases inclusion with ⟨hc_le_a, hb_le_d⟩
  constructor
  · simpa [one_div] using one_div_le_one_div_of_le inner_h.2 hb_le_d
  · simpa [one_div] using
      one_div_le_one_div_of_le (lt_trans outer_h.2 outer_h.1) hc_le_a

private lemma krMul_nonnegative_positiveImproper {left right : Interval}
    (hleft : nonnegativeProper left)
    (hright : positiveImproper right) :
    (krMul left right).lower = left.lower * right.lower ∧
      (krMul left right).upper = left.upper * right.upper := by
  rcases left with ⟨a, b⟩
  rcases right with ⟨c, d⟩
  simp [nonnegativeProper, positiveImproper] at hleft hright ⊢
  rcases hleft with ⟨ha, hab⟩
  rcases hright with ⟨hdc, hd⟩
  have hb : 0 ≤ b := le_trans ha hab
  have hc : 0 ≤ c := le_trans (le_of_lt hd) (le_of_lt hdc)
  have hdnonneg : 0 ≤ d := le_of_lt hd
  have hac : 0 ≤ a * c := mul_nonneg ha hc
  have hbd : 0 ≤ b * d := mul_nonneg hb hdnonneg
  constructor
  · simp [krMul, posPart_eq_ite, negPart_eq_ite, ha, hb, hc, hdnonneg, hac]
  · simp [krMul, posPart_eq_ite, negPart_eq_ite, ha, hb, hc, hdnonneg, hbd]

/-- Kaucher division is inclusion-isotone for nonnegative proper numerators
and zero-free positive improper denominators. -/
theorem included_krDiv_zero_free_improper
    {inner_left outer_left inner_right outer_right : Interval}
    (inner_left_nonneg : nonnegativeProper inner_left)
    (outer_left_nonneg : nonnegativeProper outer_left)
    (inner_right_improper : positiveImproper inner_right)
    (outer_right_improper : positiveImproper outer_right)
    (left_inclusion : Included inner_left outer_left)
    (right_inclusion : Included inner_right outer_right) :
    Included (krDiv inner_left inner_right) (krDiv outer_left outer_right) := by
  have hinner_recip : positiveImproper (reciprocal inner_right) :=
    reciprocal_positiveImproper inner_right inner_right_improper
  have houter_recip : positiveImproper (reciprocal outer_right) :=
    reciprocal_positiveImproper outer_right outer_right_improper
  have hrecip_incl :
      Included (reciprocal inner_right) (reciprocal outer_right) :=
    included_reciprocal_positiveImproper
      right_inclusion inner_right_improper outer_right_improper
  have hinner_prod := krMul_nonnegative_positiveImproper
    inner_left_nonneg hinner_recip
  have houter_prod := krMul_nonnegative_positiveImproper
    outer_left_nonneg houter_recip
  rw [Included, krDiv, krDiv]
  rw [houter_prod.1, hinner_prod.1, hinner_prod.2, houter_prod.2]
  constructor
  · exact mul_le_mul left_inclusion.1 hrecip_incl.1
      (le_of_lt (lt_trans houter_recip.2 houter_recip.1))
      inner_left_nonneg.1
  · exact mul_le_mul left_inclusion.2 hrecip_incl.2
      (le_of_lt hinner_recip.2)
      (le_trans (le_trans inner_left_nonneg.1 inner_left_nonneg.2)
        left_inclusion.2)

end Interval

end IntvalpyKernel
