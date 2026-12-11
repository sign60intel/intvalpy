import kernel.Basic

/-!
Book §1.9 and §2.4: the endpoint distance on finite rational intervals,

`dist a b = max(|a.lower - b.lower|, |a.upper - b.upper|)`,

satisfies the metric axioms: nonnegativity, identity of indiscernibles,
symmetry and the triangle inequality.

The statements are over rational endpoints only. They do not assert
compiled arithmetic, binary64, a metric on the compiled interval type or any
topological completeness property.
-/

namespace IntvalpyKernel

namespace IntervalMetricCore

open _root_.IntvalpyKernel.Interval

set_option maxHeartbeats 800000

/-- Endpoint distance between two interval pairs. -/
def dist (left right : Interval) : ℚ :=
  max |left.lower - right.lower| |left.upper - right.upper|

theorem dist_nonneg (left right : Interval) : 0 ≤ dist left right :=
  le_trans (abs_nonneg _) (le_max_left _ _)

theorem dist_eq_zero_iff (left right : Interval) :
    dist left right = 0 ↔ left = right := by
  constructor
  · intro hzero
    have hlower : |left.lower - right.lower| = 0 := by
      refine le_antisymm ?_ (abs_nonneg _)
      calc |left.lower - right.lower| ≤ dist left right := le_max_left _ _
        _ = 0 := hzero
    have hupper : |left.upper - right.upper| = 0 := by
      refine le_antisymm ?_ (abs_nonneg _)
      calc |left.upper - right.upper| ≤ dist left right := le_max_right _ _
        _ = 0 := hzero
    apply Interval.ext
    · exact sub_eq_zero.mp (abs_eq_zero.mp hlower)
    · exact sub_eq_zero.mp (abs_eq_zero.mp hupper)
  · intro heq
    subst heq
    simp [dist]

theorem dist_symm (left right : Interval) :
    dist left right = dist right left := by
  unfold dist
  rw [abs_sub_comm left.lower right.lower,
    abs_sub_comm left.upper right.upper]

theorem dist_triangle (first second third : Interval) :
    dist first third ≤ dist first second + dist second third := by
  have hlower : |first.lower - third.lower| ≤
      dist first second + dist second third := by
    calc |first.lower - third.lower|
        = |(first.lower - second.lower) + (second.lower - third.lower)| := by
          ring_nf
      _ ≤ |first.lower - second.lower| + |second.lower - third.lower| :=
          abs_add_le _ _
      _ ≤ dist first second + dist second third :=
          add_le_add (le_max_left _ _) (le_max_left _ _)
  have hupper : |first.upper - third.upper| ≤
      dist first second + dist second third := by
    calc |first.upper - third.upper|
        = |(first.upper - second.upper) + (second.upper - third.upper)| := by
          ring_nf
      _ ≤ |first.upper - second.upper| + |second.upper - third.upper| :=
          abs_add_le _ _
      _ ≤ dist first second + dist second third :=
          add_le_add (le_max_right _ _) (le_max_right _ _)
  exact max_le hlower hupper

end IntervalMetricCore

end IntvalpyKernel
