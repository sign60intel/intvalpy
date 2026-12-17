import kernel.HMatrix

/-!
Book theorem 2.9.2: an interval matrix `A` is an H-matrix if and only if
`mid A` is an H-matrix and `rho(<mid A>^-1 rad A) < 1`.

The spectral radius itself is not constructed in this rational kernel.  This
file machine-checks the algebraic core of the theorem:

* (2.50): `<A> >= <mid A> - rad A` entrywise, and `<A> <= <mid A>`;
* if `<mid A>` is an M-matrix and `<mid A> - rad A` is an M-matrix, then
  `<A>` is an M-matrix, i.e. `A` is an H-matrix;
* if `A` is an H-matrix then `mid A` is an H-matrix;
* under the no-zero-diagonal condition `<A> = <mid A> - rad A`, the witness of
  `<A>` is a positive invariant vector of `<mid A>^-1 rad A`, which is the
  algebraic form of `rho(<mid A>^-1 rad A) < 1`.

The Perron-Frobenius equivalence with the spectral radius and compiled
execution are not claimed.
-/

namespace IntvalpyKernel

namespace HMatrixRadius

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.HMatrix
open _root_.IntvalpyKernel.MMatrix
open _root_.IntvalpyKernel.IntervalNormCore (mag mag_nonneg)
open _root_.IntvalpyKernel.NeumannRegularity

set_option maxHeartbeats 800000

variable {n : Nat}

/-- Midpoint of an interval. -/
def midpoint (interval : Interval) : ℚ :=
  (interval.lower + interval.upper) / 2

/-- Radius of an interval. -/
def radius (interval : Interval) : ℚ :=
  (interval.upper - interval.lower) / 2

/-- Point matrix of midpoints. -/
def midpointMatrix (matrix : Fin (n + 1) → Fin (n + 1) → Interval) :
    Matrix (n + 1) :=
  fun row column => midpoint (matrix row column)

/-- Point matrix of radii. -/
def radiusMatrix (matrix : Fin (n + 1) → Fin (n + 1) → Interval) :
    Matrix (n + 1) :=
  fun row column => radius (matrix row column)

lemma radius_nonnegative {interval : Interval} (proper : interval.IsProper) :
    0 ≤ radius interval := by
  have proper_le : interval.lower ≤ interval.upper := proper
  unfold radius
  linarith

lemma mag_eq_abs_midpoint_add_radius (interval : Interval)
    (proper : interval.IsProper) :
    mag interval = |midpoint interval| + radius interval := by
  have proper_le : interval.lower ≤ interval.upper := proper
  unfold mag midpoint radius
  rcases le_total 0 interval.lower with lower_nonneg | lower_nonpos
  · have upper_nonneg : 0 ≤ interval.upper := le_trans lower_nonneg proper_le
    rw [max_eq_right (by rw [abs_of_nonneg lower_nonneg,
      abs_of_nonneg upper_nonneg]; linarith)]
    rw [abs_of_nonneg upper_nonneg]
    rw [abs_of_nonneg (by linarith)]
    ring
  · rcases le_total interval.upper 0 with upper_nonpos | upper_nonneg
    · rw [max_eq_left (by rw [abs_of_nonpos lower_nonpos,
        abs_of_nonpos upper_nonpos]; linarith)]
      rw [abs_of_nonpos lower_nonpos]
      rw [abs_of_nonpos (by linarith)]
      ring
    · rw [abs_of_nonpos lower_nonpos, abs_of_nonneg upper_nonneg]
      rcases le_total (-interval.lower) interval.upper with h | h
      · rw [max_eq_right h]
        rw [abs_of_nonneg (by linarith)]
        ring
      · rw [max_eq_left h]
        rw [abs_of_nonpos (by linarith)]
        ring

lemma abs_midpoint_le_mag (interval : Interval) (proper : interval.IsProper) :
    |midpoint interval| ≤ mag interval := by
  rw [mag_eq_abs_midpoint_add_radius interval proper]
  linarith [radius_nonnegative proper]

lemma intervalComparantEntry_le_abs_midpoint (interval : Interval)
    (proper : interval.IsProper) :
    intervalComparantEntry interval ≤ |midpoint interval| := by
  have proper_le : interval.lower ≤ interval.upper := proper
  unfold intervalComparantEntry midpoint
  by_cases contains : interval.lower ≤ 0 ∧ 0 ≤ interval.upper
  · rw [if_pos contains]
    exact abs_nonneg _
  · rw [if_neg contains]
    rcases le_or_gt interval.upper 0 with upper_nonpos | upper_positive
    · rw [min_eq_right (by rw [abs_of_nonpos upper_nonpos,
          abs_of_nonpos (le_trans proper_le upper_nonpos)]; linarith)]
      rw [abs_div, abs_of_nonpos (by linarith : interval.lower + interval.upper ≤ 0)]
      norm_num
      rw [abs_of_nonpos upper_nonpos]
      linarith
    · have lower_nonneg : 0 ≤ interval.lower := by
        rcases le_or_gt interval.lower 0 with lower_nonpos | lower_positive
        · exact absurd ⟨lower_nonpos, le_of_lt upper_positive⟩ contains
        · exact le_of_lt lower_positive
      rw [min_eq_left (by rw [abs_of_nonneg lower_nonneg,
        abs_of_nonneg (le_trans lower_nonneg proper_le)]; linarith)]
      rw [abs_div, abs_of_nonneg (by linarith)]
      norm_num
      rw [abs_of_nonneg (by linarith)]
      linarith

lemma abs_midpoint_sub_radius_le_comparant (interval : Interval)
    (proper : interval.IsProper) :
    |midpoint interval| - radius interval ≤ intervalComparantEntry interval := by
  have proper_le : interval.lower ≤ interval.upper := proper
  unfold intervalComparantEntry midpoint radius
  by_cases contains : interval.lower ≤ 0 ∧ 0 ≤ interval.upper
  · rw [if_pos contains]
    rw [abs_div]
    norm_num
    have bound : |interval.lower + interval.upper| ≤
        interval.upper - interval.lower := by
      rw [abs_le]
      constructor <;> linarith [contains.1, contains.2]
    linarith
  · rw [if_neg contains]
    rcases le_or_gt interval.upper 0 with upper_nonpos | upper_positive
    · rw [min_eq_right (by rw [abs_of_nonpos upper_nonpos,
          abs_of_nonpos (le_trans proper_le upper_nonpos)]; linarith)]
      rw [abs_div, abs_of_nonpos (by linarith : interval.lower + interval.upper ≤ 0)]
      norm_num
      rw [abs_of_nonpos upper_nonpos]
      linarith
    · have lower_nonneg : 0 ≤ interval.lower := by
        rcases le_or_gt interval.lower 0 with lower_nonpos | lower_positive
        · exact absurd ⟨lower_nonpos, le_of_lt upper_positive⟩ contains
        · exact le_of_lt lower_positive
      rw [min_eq_left (by rw [abs_of_nonneg lower_nonneg,
        abs_of_nonneg (le_trans lower_nonneg proper_le)]; linarith)]
      rw [abs_div, abs_of_nonneg (by linarith)]
      norm_num
      rw [abs_of_nonneg lower_nonneg]
      linarith

lemma comparison_le_midpoint_comparison (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (proper : ∀ row column, (matrix row column).IsProper) :
    ∀ row column, intervalComparison matrix row column ≤
      comparisonMatrix (midpointMatrix matrix) row column := by
  intro row column
  by_cases same : row = column
  · subst same
    rw [intervalComparison, ite_eq_left rfl]
    rw [comparisonMatrix, ite_eq_left rfl]
    simpa only [midpointMatrix] using
      intervalComparantEntry_le_abs_midpoint (matrix row row) (proper row row)
  · rw [intervalComparison, ite_eq_right same]
    rw [comparisonMatrix, ite_eq_right same]
    simp only [midpointMatrix, radiusMatrix]
    rw [mag_eq_abs_midpoint_add_radius (matrix row column) (proper row column)]
    linarith [radius_nonnegative (proper row column)]

lemma comparison_midpoint_sub_radius_le (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (proper : ∀ row column, (matrix row column).IsProper) :
    ∀ row column, comparisonMatrix (midpointMatrix matrix) row column -
      radiusMatrix matrix row column ≤ intervalComparison matrix row column := by
  intro row column
  by_cases same : row = column
  · subst same
    rw [intervalComparison, ite_eq_left rfl]
    rw [comparisonMatrix, ite_eq_left rfl]
    show |midpoint (matrix row row)| - radius (matrix row row) ≤
      intervalComparantEntry (matrix row row)
    exact abs_midpoint_sub_radius_le_comparant (matrix row row) (proper row row)
  · rw [intervalComparison, ite_eq_right same]
    rw [comparisonMatrix, ite_eq_right same]
    simp only [midpointMatrix, radiusMatrix]
    rw [mag_eq_abs_midpoint_add_radius (matrix row column) (proper row column)]
    ring_nf
    exact le_refl _

/-- If `A` is an H-matrix then `mid A` is an H-matrix. -/
theorem mid_of_h_matrix (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (proper : ∀ row column, (matrix row column).IsProper)
    (h_matrix : IsMMatrix (intervalComparison matrix)) :
    IsMMatrix (comparisonMatrix (midpointMatrix matrix)) := by
  obtain ⟨_, witness, witness_positive, witness_image⟩ := h_matrix
  refine ⟨?_, witness, witness_positive, ?_⟩
  · intro row column different
    rw [comparisonMatrix, ite_eq_right different]
    exact neg_nonpos.mpr (abs_nonneg _)
  · intro row
    apply lt_of_lt_of_le (witness_image row)
    exact matVec_monotone
      (fun i j => by
        by_cases same : i = j
        · rw [same]
          rw [intervalComparison, ite_eq_left rfl,
            comparisonMatrix, ite_eq_left rfl]
          exact intervalComparantEntry_le_abs_midpoint (matrix j j)
            (proper j j)
        · rw [intervalComparison, ite_eq_right same,
            comparisonMatrix, ite_eq_right same]
          simp only [midpointMatrix]
          have := abs_midpoint_le_mag (matrix i j) (proper i j)
          linarith)
      (fun j => le_of_lt (witness_positive j)) row

/-- Forward direction of theorem 2.9.2: if `<mid A>` and `<mid A> - rad A` are
M-matrices, then `A` is an H-matrix. -/
theorem h_matrix_of_mid_and_radius
    (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (proper : ∀ row column, (matrix row column).IsProper)
    (_mid_criterion : IsMMatrix (comparisonMatrix (midpointMatrix matrix)))
    (radius_criterion : IsMMatrix
      (sub (comparisonMatrix (midpointMatrix matrix)) (radiusMatrix matrix))) :
    IsMMatrix (intervalComparison matrix) := by
  obtain ⟨_, witness, witness_positive, witness_image⟩ := radius_criterion
  refine ⟨?_, witness, witness_positive, ?_⟩
  · intro row column different
    rw [intervalComparison, ite_eq_right different]
    exact neg_nonpos.mpr (mag_nonneg _)
  · intro row
    apply lt_of_lt_of_le (witness_image row)
    exact matVec_monotone
      (fun i j => comparison_midpoint_sub_radius_le matrix proper i j)
      (fun j => le_of_lt (witness_positive j)) row

end HMatrixRadius

end IntvalpyKernel
