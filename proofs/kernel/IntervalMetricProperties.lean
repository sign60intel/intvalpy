import kernel.IntervalMetricCore
import kernel.FormalAEInnerEstimate
import kernel.KaucherSubdistributivity

/-!
Book §1.9, proposition 1.9.3: further properties of the endpoint distance.

Machine-checked over rational endpoints: translation invariance (1.95), the
additive triangle inequality (1.96), invariance under dualization and
negation (1.97), the projection inequality (1.98), the nested-inclusion
inequality (1.100) and the KR Lipschitz formula (1.99)
`dist (a b) (a c) <= |a| dist (b c)` (`krMul_lipschitz`, for every left factor,
using subdistributivity of the Kaucher product and `krMul a [-d,d] =
[-d |a|, d |a|]` for a proper `a`; an improper `a` is reduced to its dual).
-/

namespace IntvalpyKernel

namespace IntervalMetricProperties

open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalMetricCore (directional directional_least)
open _root_.IntvalpyKernel.IntervalNormCore (mag mag_nonneg)
open _root_.IntvalpyKernel.FormalAEInnerEstimate
  (Included_trans included_krMul_of_right krMul_dual)
open _root_.IntvalpyKernel.KaucherSubdistributivity

set_option maxHeartbeats 800000

noncomputable section

/-- Endpoint distance, the same function as `IntervalMetricCore.dist`,
restated locally to avoid the `Dist` class field of the same name. -/
def dist (left right : Interval) : ℚ :=
  max |left.lower - right.lower| |left.upper - right.upper|

lemma dist_eq_core (left right : Interval) :
    dist left right = IntervalMetricCore.dist left right := rfl

lemma dist_lower_le (left right : Interval) :
    |left.lower - right.lower| ≤ dist left right :=
  le_max_left _ _

lemma dist_upper_le (left right : Interval) :
    |left.upper - right.upper| ≤ dist left right :=
  le_max_right _ _

/-- (1.95) Translation invariance of the endpoint distance. -/
theorem dist_add_shift (left right shift : Interval) :
    dist (add left shift) (add right shift) = dist left right := by
  unfold dist add
  rw [show left.lower + shift.lower - (right.lower + shift.lower) =
      left.lower - right.lower by ring,
    show left.upper + shift.upper - (right.upper + shift.upper) =
      left.upper - right.upper by ring]

/-- (1.96) The endpoint distance is subadditive for sums. -/
theorem dist_add_le (leftLeft rightLeft leftRight rightRight : Interval) :
    dist (add leftLeft rightLeft) (add leftRight rightRight) ≤
      dist leftLeft leftRight + dist rightLeft rightRight := by
  unfold dist add
  apply max_le
  · have hsplit : |leftLeft.lower + rightLeft.lower -
        (leftRight.lower + rightRight.lower)| =
        |(leftLeft.lower - leftRight.lower) +
          (rightLeft.lower - rightRight.lower)| := by ring_nf
    rw [hsplit]
    exact le_trans (abs_add_le _ _) (by
      linarith [le_max_left |leftLeft.lower - leftRight.lower|
          |leftLeft.upper - leftRight.upper|,
        le_max_left |rightLeft.lower - rightRight.lower|
          |rightLeft.upper - rightRight.upper|])
  · have hsplit : |leftLeft.upper + rightLeft.upper -
        (leftRight.upper + rightRight.upper)| =
        |(leftLeft.upper - leftRight.upper) +
          (rightLeft.upper - rightRight.upper)| := by ring_nf
    rw [hsplit]
    exact le_trans (abs_add_le _ _) (by
      linarith [le_max_right |leftLeft.lower - leftRight.lower|
          |leftLeft.upper - leftRight.upper|,
        le_max_right |rightLeft.lower - rightRight.lower|
          |rightLeft.upper - rightRight.upper|])

/-- (1.97) The endpoint distance is invariant under dualization. -/
theorem dist_dual (left right : Interval) :
    dist (dual left) (dual right) = dist left right := by
  unfold dist dual
  rw [max_comm]

/-- (1.97) The endpoint distance is invariant under negation. -/
theorem dist_neg (left right : Interval) :
    dist (neg left) (neg right) = dist left right := by
  unfold dist neg
  rw [show -left.upper - -right.upper = -(left.upper - right.upper) by ring,
    show -left.lower - -right.lower = -(left.lower - right.lower) by ring,
    abs_neg, abs_neg, max_comm]

/-- (1.98) Projection onto proper intervals does not increase the distance. -/
theorem dist_pro_le (left right : Interval) :
    dist (pro left) (pro right) ≤ dist left right := by
  unfold pro
  rcases le_total left.lower left.upper with leftProper | leftImproper
  · rcases le_total right.lower right.upper with rightProper | rightImproper
    · rw [min_eq_left leftProper, max_eq_right leftProper,
        min_eq_left rightProper, max_eq_right rightProper]
    · rw [min_eq_left leftProper, max_eq_right leftProper,
        min_eq_right rightImproper, max_eq_left rightImproper]
      unfold dist
      apply max_le
      · rw [abs_le]
        have hA := abs_le.mp
          (le_max_left |left.lower - right.lower| |left.upper - right.upper|)
        have hB := abs_le.mp
          (le_max_right |left.lower - right.lower| |left.upper - right.upper|)
        constructor <;> linarith [hA.1, hA.2, hB.1, hB.2]
      · rw [abs_le]
        have hA := abs_le.mp
          (le_max_left |left.lower - right.lower| |left.upper - right.upper|)
        have hB := abs_le.mp
          (le_max_right |left.lower - right.lower| |left.upper - right.upper|)
        constructor <;> linarith [hA.1, hA.2, hB.1, hB.2]
  · rcases le_total right.lower right.upper with rightProper | rightImproper
    · rw [min_eq_right leftImproper, max_eq_left leftImproper,
        min_eq_left rightProper, max_eq_right rightProper]
      unfold dist
      apply max_le
      · rw [abs_le]
        have hA := abs_le.mp
          (le_max_left |left.lower - right.lower| |left.upper - right.upper|)
        have hB := abs_le.mp
          (le_max_right |left.lower - right.lower| |left.upper - right.upper|)
        constructor <;> linarith [hA.1, hA.2, hB.1, hB.2]
      · rw [abs_le]
        have hA := abs_le.mp
          (le_max_left |left.lower - right.lower| |left.upper - right.upper|)
        have hB := abs_le.mp
          (le_max_right |left.lower - right.lower| |left.upper - right.upper|)
        constructor <;> linarith [hA.1, hA.2, hB.1, hB.2]
    · rw [min_eq_right leftImproper, max_eq_left leftImproper,
        min_eq_right rightImproper, max_eq_left rightImproper]
      unfold dist
      rw [max_comm]

/-- (1.100) Nested inclusion controls both partial distances. -/
theorem dist_included_chain {first second third : Interval}
    (firstInSecond : Included first second)
    (secondInThird : Included second third) :
    max (dist first second) (dist second third) ≤ dist first third := by
  rcases firstInSecond with ⟨lowerFirst, upperFirst⟩
  rcases secondInThird with ⟨lowerSecond, upperSecond⟩
  have hA := abs_le.mp
    (le_max_left |first.lower - third.lower| |first.upper - third.upper|)
  have hB := abs_le.mp
    (le_max_right |first.lower - third.lower| |first.upper - third.upper|)
  apply max_le
  · unfold dist
    apply max_le
    · rw [abs_of_nonneg (by linarith : 0 ≤ first.lower - second.lower)]
      linarith [hA.2]
    · rw [abs_of_nonpos (by linarith : first.upper - second.upper ≤ 0)]
      linarith [hB.1]
  · unfold dist
    apply max_le
    · rw [abs_of_nonneg (by linarith : 0 ≤ second.lower - third.lower)]
      linarith [hA.2]
    · rw [abs_of_nonpos (by linarith : second.upper - third.upper ≤ 0)]
      linarith [hB.1]

lemma dist_nonneg (l r : Interval) : 0 ≤ dist l r := by
  rw [dist_eq_core]
  exact IntervalMetricCore.dist_nonneg l r

lemma dist_symm (l r : Interval) : dist l r = dist r l := by
  rw [dist_eq_core, dist_eq_core]
  exact IntervalMetricCore.dist_symm l r

lemma directional_le_dist (l r : Interval) : directional l r ≤ dist l r := by
  rw [dist_eq_core, IntervalMetricCore.dist_eq_max_directional]
  exact le_max_left _ _

lemma included_add_right {l r r' : Interval} (h : Included r r') :
    Included (add l r) (add l r') :=
  ⟨by simp only [add]; linarith [h.1], by simp only [add]; linarith [h.2]⟩

lemma included_shift (b c : Interval) : Included b (add c ⟨-dist b c, dist b c⟩) := by
  have order : Included ⟨-directional b c, directional b c⟩ ⟨-dist b c, dist b c⟩ :=
    ⟨by linarith [directional_le_dist b c], directional_le_dist b c⟩
  exact Included_trans (directional_least b c).1 (included_add_right order)

lemma mag_dual (a : Interval) : mag (dual a) = mag a := by
  unfold mag dual
  rw [max_comm]

theorem krMul_lipschitz_proper {a b c : Interval} (ha : a.IsProper) :
    dist (krMul a b) (krMul a c) ≤ mag a * dist b c := by
  have hd : 0 ≤ dist b c := dist_nonneg b c
  have hleft : directional (krMul a b) (krMul a c) ≤ dist b c * mag a := by
    apply (directional_least _ _).2 _ (mul_nonneg hd (mag_nonneg a))
    exact Included_trans
      (Included_trans
        (included_krMul_of_right (included_shift b c))
        (krMul_add_subdistributive ha))
      (included_add_right (krMul_symmetric_included ha hd))
  have hright : directional (krMul a c) (krMul a b) ≤ dist b c * mag a := by
    have hdc : 0 ≤ dist c b := dist_nonneg c b
    have h : directional (krMul a c) (krMul a b) ≤ dist c b * mag a := by
      apply (directional_least _ _).2 _ (mul_nonneg hdc (mag_nonneg a))
      exact Included_trans
        (Included_trans
          (included_krMul_of_right (included_shift c b))
          (krMul_add_subdistributive ha))
        (included_add_right (krMul_symmetric_included ha hdc))
    rw [dist_symm b c]
    exact h
  rw [dist_eq_core, IntervalMetricCore.dist_eq_max_directional, mul_comm (mag a) (dist b c)]
  exact max_le hleft hright

theorem krMul_lipschitz (a b c : Interval) :
    dist (krMul a b) (krMul a c) ≤ mag a * dist b c := by
  by_cases ha : a.IsProper
  · exact krMul_lipschitz_proper ha
  · have hda : (dual a).IsProper := by
      unfold Interval.IsProper Interval.dual
      exact le_of_lt (not_le.mp ha)
    have h := krMul_lipschitz_proper (a := dual a) (b := dual b) (c := dual c) hda
    simp only [← krMul_dual, dist_dual, mag_dual] at h
    exact h
end

end IntervalMetricProperties

end IntvalpyKernel
