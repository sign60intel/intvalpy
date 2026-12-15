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

/-- Directed distance: the least `t ≥ 0` with `inner ⊆ outer + t [−1, 1]`. -/
def directional (inner outer : Interval) : ℚ :=
  max 0 (max (outer.lower - inner.lower) (inner.upper - outer.upper))

lemma directional_nonneg (inner outer : Interval) :
    0 ≤ directional inner outer :=
  le_max_left _ _

lemma directional_least (inner outer : Interval) :
    Included inner
        (add outer ⟨-directional inner outer, directional inner outer⟩) ∧
      ∀ tolerance : ℚ, 0 ≤ tolerance →
        Included inner (add outer ⟨-tolerance, tolerance⟩) →
          directional inner outer ≤ tolerance := by
  have hlower : outer.lower - inner.lower ≤
      max (outer.lower - inner.lower) (inner.upper - outer.upper) :=
    le_max_left _ _
  have hupper : inner.upper - outer.upper ≤
      max (outer.lower - inner.lower) (inner.upper - outer.upper) :=
    le_max_right _ _
  have hboundLower : outer.lower - inner.lower ≤ directional inner outer :=
    le_trans hlower (le_max_right _ _)
  have hboundUpper : inner.upper - outer.upper ≤ directional inner outer :=
    le_trans hupper (le_max_right _ _)
  constructor
  · constructor
    · show outer.lower + -directional inner outer ≤ inner.lower
      linarith
    · show inner.upper ≤ outer.upper + directional inner outer
      linarith
  · intro tolerance htolerance hincluded
    have hlow := hincluded.1
    have hup := hincluded.2
    change outer.lower + -tolerance ≤ inner.lower at hlow
    change inner.upper ≤ outer.upper + tolerance at hup
    show max 0 (max (outer.lower - inner.lower) (inner.upper - outer.upper))
      ≤ tolerance
    apply max_le htolerance
    apply max_le <;> linarith

/-- Proposition 1.9.2: the endpoint distance is the maximum of the two
directed distances. -/
theorem dist_eq_max_directional (left right : Interval) :
    dist left right = max (directional left right) (directional right left) := by
  unfold dist directional
  rw [abs_eq_max_neg, abs_eq_max_neg]
  have hleft : right.lower - left.lower = -(left.lower - right.lower) := by
    ring
  have hright : right.upper - left.upper = -(left.upper - right.upper) := by
    ring
  rw [hleft, hright]
  generalize left.lower - right.lower = A
  generalize left.upper - right.upper = B
  have hzeroLeft : (0 : ℚ) ≤ max (max A (-A)) (max B (-B)) := by
    rcases le_total 0 A with h | h
    · exact le_trans (le_trans h (le_max_left A (-A))) (le_max_left _ _)
    · exact le_trans (le_trans (neg_nonneg.mpr h) (le_max_right A (-A)))
        (le_max_left _ _)
  have hzeroRight : (0 : ℚ) ≤ max (max A (-A)) (max B (-B)) := hzeroLeft
  have hL : max (max 0 (max (-A) B)) (max 0 (max A (-B))) =
      max (max A (-A)) (max B (-B)) := by
    apply le_antisymm
    · apply max_le
      · apply max_le
        · exact hzeroLeft
        · apply max_le
          · exact le_trans (le_max_right A (-A)) (le_max_left _ _)
          · exact le_trans (le_max_left B (-B)) (le_max_right _ _)
      · apply max_le
        · exact hzeroRight
        · apply max_le
          · exact le_trans (le_max_left A (-A)) (le_max_left _ _)
          · exact le_trans (le_max_right B (-B)) (le_max_right _ _)
    · apply max_le
      · apply max_le
        · exact le_trans (le_trans (le_max_left A (-B)) (le_max_right 0 (max A (-B))))
            (le_max_right _ _)
        · exact le_trans (le_trans (le_max_left (-A) B) (le_max_right 0 (max (-A) B)))
            (le_max_left _ _)
      · apply max_le
        · exact le_trans (le_trans (le_max_right (-A) B) (le_max_right 0 (max (-A) B)))
            (le_max_left _ _)
        · exact le_trans (le_trans (le_max_right A (-B)) (le_max_right 0 (max A (-B))))
            (le_max_right _ _)
  exact hL.symm

end IntervalMetricCore

end IntvalpyKernel
