import kernel.IntervalMetricCore
import kernel.FormalAEInnerEstimate

/-!
Book §1.9, proposition 1.9.3: further properties of the endpoint distance.

Machine-checked over rational endpoints: translation invariance (1.95), the
additive triangle inequality (1.96), invariance under dualization and
negation (1.97), the projection inequality (1.98) and the nested-inclusion
inequality (1.100).  The KR Lipschitz formula (1.99)
`dist (a b) (a c) <= |a| dist (b c)` needs subdistributivity of the Kaucher
product for a proper left factor and is not claimed here.
-/

namespace IntvalpyKernel

namespace IntervalMetricProperties

open _root_.IntvalpyKernel.Interval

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

end

end IntervalMetricProperties

end IntvalpyKernel
