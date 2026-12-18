import kernel.ToleranceFunctional

/-!
Book §3.6, theorem 3.6.1: in the GlobOpt algorithm the sums of the widths of
the components of the leading boxes tend to zero.

The book shows that the sequence `Theta(k)` of width sums is nonincreasing
and nonnegative, so it converges in the reals (Weierstrass), and then that
the limit cannot be positive because the leading box is bisected along its
widest component.  The convergence theorem itself is real analysis; this
file machine-checks the finite rational arithmetic of that argument:

* `widthSum_nonneg`: the width sum of a proper box is nonnegative;
* `widthSum_bisectLower` and `widthSum_bisectUpper`: bisecting one component
  at its midpoint lowers the width sum by half the width of that component;
* `widthSum_child_le`: if the bisected component is at least the average
  width (`widthSum / (n+1)`), the child width sum is at most
  `(2 (n+1) - 1)/(2 (n+1))` times the parent one;
* `widthSum_child_lt`: a component of positive width strictly decreases it;
* `theta_pow_bound`: a nonnegative sequence with `theta (k+1) <= q theta k`
  is bounded by `q^k theta 0`;
* `exists_theta_lt`: for `0 <= q < 1` and any positive `epsilon` some
  `q^k theta 0` is below `epsilon` (Archimedean property of the rationals);
* `width_sequence_bound` and `width_sequence_eventually_lt`: for a chain of
  boxes where each step bisects a widest component, the width sums are
  bounded by `q^k` and eventually fall below `epsilon`.

The existence of the limit, the GlobOpt working-list combinatorics, the
target-function bounding step and real completeness are not claimed.
-/

namespace IntvalpyKernel

namespace GlobOptWidth

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.ToleranceFunctional (mid)

set_option maxHeartbeats 1000000

noncomputable section

/-- Width of an interval. -/
def wid (interval : Interval) : ℚ :=
  interval.upper - interval.lower

/-- Sum of the widths of the components of a box. -/
def widthSum {n : Nat} (box : Fin (n + 1) → Interval) : ℚ :=
  ∑ index, wid (box index)

/-- Lower child of the box after bisecting one component at its midpoint. -/
def bisectLower {n : Nat} (box : Fin (n + 1) → Interval)
    (index : Fin (n + 1)) : Fin (n + 1) → Interval :=
  fun other => if other = index then ⟨(box other).lower, mid (box other)⟩
    else box other

/-- Upper child of the box after bisecting one component at its midpoint. -/
def bisectUpper {n : Nat} (box : Fin (n + 1) → Interval)
    (index : Fin (n + 1)) : Fin (n + 1) → Interval :=
  fun other => if other = index then ⟨mid (box other), (box other).upper⟩
    else box other

lemma widthSum_nonneg {n : Nat} (box : Fin (n + 1) → Interval)
    (proper : ∀ index, (box index).IsProper) :
    0 ≤ widthSum box :=
  Finset.sum_nonneg (fun index _ =>
    show 0 ≤ (box index).upper - (box index).lower by
      have := proper index
      show 0 ≤ (box index).upper - (box index).lower
      linarith [show (box index).lower ≤ (box index).upper from this])

lemma widthSum_bisectLower {n : Nat} (box : Fin (n + 1) → Interval)
    (index : Fin (n + 1)) :
    widthSum (bisectLower box index) =
      widthSum box - wid (box index) / 2 := by
  have pointwise : ∀ other,
      wid (bisectLower box index other) =
        wid (box other) - (if other = index then wid (box index) / 2 else 0) := by
    intro other
    by_cases same : other = index
    · subst same
      simp only [bisectLower]
      rw [ite_true, ite_true]
      unfold wid mid
      ring
    · rw [show bisectLower box index other = box other from by simp [bisectLower, same]]
      rw [if_neg same, sub_zero]
  calc
    widthSum (bisectLower box index)
        = ∑ other, (wid (box other) -
            (if other = index then wid (box index) / 2 else 0)) := by
          apply Finset.sum_congr rfl
          intro other _
          exact pointwise other
    _ = (∑ other, wid (box other)) -
          ∑ other, (if other = index then wid (box index) / 2 else 0) := by
          rw [Finset.sum_sub_distrib]
    _ = (∑ other, wid (box other)) - wid (box index) / 2 := by
          rw [Finset.sum_ite_eq']
          simp
    _ = widthSum box - wid (box index) / 2 := rfl

lemma widthSum_bisectUpper {n : Nat} (box : Fin (n + 1) → Interval)
    (index : Fin (n + 1)) :
    widthSum (bisectUpper box index) =
      widthSum box - wid (box index) / 2 := by
  have pointwise : ∀ other,
      wid (bisectUpper box index other) =
        wid (box other) - (if other = index then wid (box index) / 2 else 0) := by
    intro other
    by_cases same : other = index
    · subst same
      simp only [bisectUpper]
      rw [ite_true, ite_true]
      unfold wid mid
      ring
    · rw [show bisectUpper box index other = box other from by simp [bisectUpper, same]]
      rw [if_neg same, sub_zero]
  calc
    widthSum (bisectUpper box index)
        = ∑ other, (wid (box other) -
            (if other = index then wid (box index) / 2 else 0)) := by
          apply Finset.sum_congr rfl
          intro other _
          exact pointwise other
    _ = (∑ other, wid (box other)) -
          ∑ other, (if other = index then wid (box index) / 2 else 0) := by
          rw [Finset.sum_sub_distrib]
    _ = (∑ other, wid (box other)) - wid (box index) / 2 := by
          rw [Finset.sum_ite_eq']
          simp
    _ = widthSum box - wid (box index) / 2 := rfl

lemma widthSum_child_le {n : Nat} (box : Fin (n + 1) → Interval)
    (index : Fin (n + 1))
    (widest : widthSum box / (n + 1) ≤ wid (box index)) :
    widthSum (bisectLower box index) ≤
      ((2 * (n + 1) - 1) / (2 * (n + 1))) * widthSum box := by
  rw [widthSum_bisectLower]
  have denominator : (0 : ℚ) < 2 * (n + 1) := by positivity
  have step : widthSum box / (2 * (n + 1)) ≤ wid (box index) / 2 := by
    have half : widthSum box / (2 * ((n : ℚ) + 1)) =
        (widthSum box / ((n : ℚ) + 1)) / 2 := by
      field_simp
    rw [half]
    linarith [widest]
  calc
    widthSum box - wid (box index) / 2
        ≤ widthSum box - widthSum box / (2 * (n + 1)) := by linarith
    _ = ((2 * (n + 1) - 1) / (2 * (n + 1))) * widthSum box := by
        field_simp

lemma widthSum_child_lt {n : Nat} (box : Fin (n + 1) → Interval)
    (index : Fin (n + 1)) (positive : 0 < wid (box index)) :
    widthSum (bisectLower box index) < widthSum box := by
  rw [widthSum_bisectLower]
  linarith

lemma contraction_nonneg (n : Nat) :
    0 ≤ (2 * ((n : ℚ) + 1) - 1) / (2 * ((n : ℚ) + 1)) := by
  apply div_nonneg
  · have : (1 : ℚ) ≤ 2 * (n + 1) := by
      have : (0 : ℚ) ≤ n := by exact_mod_cast Nat.zero_le n
      linarith
    linarith
  · positivity

lemma contraction_lt_one (n : Nat) :
    (2 * ((n : ℚ) + 1) - 1) / (2 * ((n : ℚ) + 1)) < 1 := by
  have denominator : (0 : ℚ) < 2 * ((n : ℚ) + 1) := by positivity
  rw [div_lt_one denominator]
  linarith

/-- A nonnegative sequence with `theta (k+1) <= q theta k` is bounded by
`q^k theta 0`. -/
lemma theta_pow_bound (theta : ℕ → ℚ) (q : ℚ) (q_nonneg : 0 ≤ q)
    (step : ∀ k, theta (k + 1) ≤ q * theta k) :
    ∀ k, theta k ≤ q ^ k * theta 0 := by
  intro k
  induction k with
  | zero => rw [pow_zero, one_mul]
  | succ k ih =>
      calc
        theta (k + 1) ≤ q * theta k := step k
        _ ≤ q * (q ^ k * theta 0) :=
            mul_le_mul_of_nonneg_left ih q_nonneg
        _ = q ^ (k + 1) * theta 0 := by ring

/-- For `0 <= q < 1` and nonnegative `theta`, some `q^k theta` is below any
positive `epsilon` (Archimedean property). -/
lemma exists_theta_lt (q theta epsilon : ℚ) (epsilon_pos : 0 < epsilon)
    (q_lt_one : q < 1) (theta_nonneg : 0 ≤ theta) :
    ∃ k : ℕ, q ^ k * theta < epsilon := by
  rcases eq_or_lt_of_le theta_nonneg with zero | positive
  · refine ⟨0, ?_⟩
    rw [pow_zero, one_mul, ← zero]
    exact epsilon_pos
  · obtain ⟨k, bound⟩ := exists_pow_lt_of_lt_one
      (div_pos epsilon_pos positive) q_lt_one
    exact ⟨k, by
      have scaled := mul_lt_mul_of_pos_right bound positive
      rwa [div_mul_cancel₀ _ (ne_of_gt positive)] at scaled⟩

/-- Width sums along a chain of boxes where each step bisects a widest
component are bounded by the contraction power. -/
theorem width_sequence_bound {n : Nat}
    (box : ℕ → Fin (n + 1) → Interval)
    (index : ℕ → Fin (n + 1))
    (widest : ∀ k,
      widthSum (box k) / (n + 1) ≤ wid (box k (index k)))
    (child : ∀ k, box (k + 1) = bisectLower (box k) (index k)) :
    ∀ k, widthSum (box k) ≤
      ((2 * ((n : ℚ) + 1) - 1) / (2 * ((n : ℚ) + 1))) ^ k *
        widthSum (box 0) :=
  theta_pow_bound (fun k => widthSum (box k))
    ((2 * ((n : ℚ) + 1) - 1) / (2 * ((n : ℚ) + 1)))
    (contraction_nonneg n)
    (fun k => by
      rw [child k]
      exact widthSum_child_le (box k) (index k) (widest k))

/-- For any positive `epsilon`, some width sum of the bisection chain is
below `epsilon`. -/
theorem width_sequence_eventually_lt {n : Nat}
    (box : ℕ → Fin (n + 1) → Interval)
    (proper : ∀ k index, (box k index).IsProper)
    (index : ℕ → Fin (n + 1))
    (widest : ∀ k,
      widthSum (box k) / (n + 1) ≤ wid (box k (index k)))
    (child : ∀ k, box (k + 1) = bisectLower (box k) (index k))
    (epsilon : ℚ) (epsilon_pos : 0 < epsilon) :
    ∃ k, widthSum (box k) < epsilon := by
  obtain ⟨k, small⟩ := exists_theta_lt
    ((2 * ((n : ℚ) + 1) - 1) / (2 * ((n : ℚ) + 1)))
    (widthSum (box 0)) epsilon epsilon_pos
    (contraction_lt_one n) (widthSum_nonneg (box 0) (proper 0))
  exact ⟨k, lt_of_le_of_lt
    (width_sequence_bound box index widest child k) small⟩

end

end GlobOptWidth

end IntvalpyKernel
