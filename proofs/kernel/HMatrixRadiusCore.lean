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
open _root_.IntvalpyKernel.NeumannRegularity.Inverse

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


/-- The diagonal of an M-matrix is positive. -/
lemma m_matrix_diagonal_positive {m : Nat} (matrix : Matrix (m + 1))
    (criterion : IsMMatrix matrix) : ∀ row, 0 < matrix row row := by
  obtain ⟨z_matrix, witness, witness_positive, image_positive⟩ := criterion
  intro row
  have h := image_positive row
  have split : matVec matrix witness row =
      matrix row row * witness row +
        ∑ column ∈ Finset.univ.erase row, matrix row column * witness column := by
    rw [matVec]
    exact (Finset.add_sum_erase Finset.univ
      (fun column => matrix row column * witness column)
      (Finset.mem_univ row)).symm
  have tail_nonpositive :
      ∑ column ∈ Finset.univ.erase row, matrix row column * witness column ≤ 0 :=
    Finset.sum_nonpos (fun column member => by
      have different : row ≠ column := (Finset.mem_erase.mp member).1.symm
      exact mul_nonpos_of_nonpos_of_nonneg (z_matrix row column different)
        (le_of_lt (witness_positive column)))
  have product_positive : 0 < matrix row row * witness row := by
    rw [split] at h
    linarith
  exact pos_of_mul_pos_right (by simpa only [mul_comm] using product_positive)
    (le_of_lt (witness_positive row))

/-- A diagonal entry of the inverse of an M-matrix is positive. -/
lemma m_matrix_inverse_diagonal_positive {m : Nat} (matrix inverse : Matrix (m + 1))
    (criterion : IsMMatrix matrix)
    (right_inverse : matMul matrix inverse = one)
    (inverse_nonnegative : ∀ row column, 0 ≤ inverse row column) :
    ∀ index, 0 < inverse index index := by
  intro index
  have diagonal_positive := m_matrix_diagonal_positive matrix criterion index
  have row_sum : ∑ column, matrix index column * inverse column index = 1 := by
    have h := congrFun (congrFun right_inverse index) index
    simpa [matMul, one] using h
  have term_bound : ∀ column,
      matrix index column * inverse column index ≤
        if column = index then matrix index index * inverse index index else 0 := by
    intro column
    by_cases same : column = index
    · subst same
      simp
    · rw [if_neg same]
      exact mul_nonpos_of_nonpos_of_nonneg
        (criterion.1 _ _ (fun equal => same equal.symm))
        (inverse_nonnegative _ _)
  have collapsed :
      ∑ column, (if column = index then matrix index index * inverse index index else 0)
        = matrix index index * inverse index index := by
    rw [Finset.sum_ite_eq', if_pos (Finset.mem_univ index)]
  have product_ge_one : 1 ≤ matrix index index * inverse index index := by
    rw [← row_sum, ← collapsed]
    exact Finset.sum_le_sum (fun column _ => term_bound column)
  have index_nonnegative : 0 ≤ inverse index index := inverse_nonnegative _ _
  nlinarith [diagonal_positive, index_nonnegative, product_ge_one]

/-- Equality form of (2.50) when no diagonal interval contains zero: the
comparant is exactly `<mid A> - rad A`. -/
lemma comparison_eq_midpoint_sub_radius
    (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (proper : ∀ row column, (matrix row column).IsProper)
    (no_zero_diagonal : ∀ index, intervalComparantEntry (matrix index index) =
      |midpoint (matrix index index)| - radius (matrix index index)) :
    intervalComparison matrix =
      sub (comparisonMatrix (midpointMatrix matrix)) (radiusMatrix matrix) := by
  funext row column
  by_cases same : row = column
  · rw [same]
    rw [intervalComparison, ite_eq_left rfl]
    have h := no_zero_diagonal column
    rw [h]
    simp [comparisonMatrix, midpointMatrix, radiusMatrix, NeumannRegularity.sub]
  · simp only [intervalComparison, comparisonMatrix, if_neg same,
      midpointMatrix, radiusMatrix, NeumannRegularity.sub, Pi.sub_apply]
    rw [mag_eq_abs_midpoint_add_radius (matrix row column) (proper row column)]
    ring

/-- Reverse direction of theorem 2.9.2: an H-matrix has a witness that is a
positive invariant vector of `<mid A>^-1 rad A`, the algebraic form of
`rho(<mid A>^-1 rad A) < 1`. -/
theorem radius_contraction_of_h_matrix
    (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (proper : ∀ row column, (matrix row column).IsProper)
    (h_matrix : IsMMatrix (intervalComparison matrix))
    (criterion_eq : intervalComparison matrix =
      sub (comparisonMatrix (midpointMatrix matrix)) (radiusMatrix matrix)) :
    ∃ weight : Vector (n + 1), (∀ index, 0 < weight index) ∧
      ∃ mid_inverse : Matrix (n + 1),
        matMul (comparisonMatrix (midpointMatrix matrix)) mid_inverse = one ∧
        matMul mid_inverse (comparisonMatrix (midpointMatrix matrix)) = one ∧
        ∀ index,
          matVec (matMul mid_inverse (radiusMatrix matrix)) weight index < weight index := by
  have mid_criterion := mid_of_h_matrix matrix proper h_matrix
  obtain ⟨mid_inverse, mid_right, mid_left, mid_nonnegative⟩ :=
    mid_criterion.nonsingular_inverse_nonnegative
  obtain ⟨_, weight, weight_positive, weight_image⟩ := h_matrix
  have inverse_diagonal_positive : ∀ index, 0 < mid_inverse index index :=
    m_matrix_inverse_diagonal_positive _ _ mid_criterion mid_right mid_nonnegative
  refine ⟨weight, weight_positive, mid_inverse, mid_right, mid_left, ?_⟩
  have split : ∀ row,
      matVec (sub (comparisonMatrix (midpointMatrix matrix)) (radiusMatrix matrix))
          weight row
        = matVec (comparisonMatrix (midpointMatrix matrix)) weight row
          - matVec (radiusMatrix matrix) weight row := by
    intro row
    show (∑ other, (comparisonMatrix (midpointMatrix matrix) row other -
        radiusMatrix matrix row other) * weight other) =
      (∑ other, comparisonMatrix (midpointMatrix matrix) row other * weight other)
        - ∑ other, radiusMatrix matrix row other * weight other
    rw [← Finset.sum_sub_distrib]
    apply Finset.sum_congr rfl
    intro other _
    ring
  have radius_lt : ∀ row, matVec (radiusMatrix matrix) weight row <
      matVec (comparisonMatrix (midpointMatrix matrix)) weight row := by
    intro row
    have h := weight_image row
    rw [criterion_eq] at h
    rw [split row] at h
    linarith
  have left_apply :
      matVec mid_inverse (matVec (comparisonMatrix (midpointMatrix matrix)) weight)
        = weight := by
    rw [← matVec_matMul, mid_left, matVec_one]
  have linear_apply : ∀ index,
      matVec mid_inverse
          (matVec (comparisonMatrix (midpointMatrix matrix)) weight
            - matVec (radiusMatrix matrix) weight) index
        = matVec mid_inverse (matVec (comparisonMatrix (midpointMatrix matrix)) weight) index
          - matVec mid_inverse (matVec (radiusMatrix matrix) weight) index := by
    intro index
    simp only [matVec, Pi.sub_apply, mul_sub, Finset.sum_sub_distrib]
  intro index
  have difference_positive : ∀ column,
      0 < (matVec (comparisonMatrix (midpointMatrix matrix)) weight
          - matVec (radiusMatrix matrix) weight) column :=
    fun column => sub_pos.mpr (radius_lt column)
  have sum_positive : 0 < ∑ column, mid_inverse index column *
      (matVec (comparisonMatrix (midpointMatrix matrix)) weight
        - matVec (radiusMatrix matrix) weight) column := by
    apply Finset.sum_pos'
    · intro column _
      exact mul_nonneg (mid_nonnegative _ _) (le_of_lt (difference_positive column))
    · exact ⟨index, Finset.mem_univ index,
        mul_pos (inverse_diagonal_positive index) (difference_positive index)⟩
  have strict : 0 < weight index -
      matVec mid_inverse (matVec (radiusMatrix matrix) weight) index := by
    nth_rewrite 1 [← left_apply]
    rw [← linear_apply index]
    exact sum_positive
  rw [matVec_matMul]
  linarith

/-- Forward direction with the weighted criterion: `<mid A>` H-matrix plus a
positive invariant vector of `<mid A>^-1 rad A` make `A` an H-matrix. -/
theorem h_matrix_of_mid_and_contraction
    (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (proper : ∀ row column, (matrix row column).IsProper)
    (mid_criterion : IsMMatrix (comparisonMatrix (midpointMatrix matrix)))
    (weight : Vector (n + 1)) (weight_positive : ∀ index, 0 < weight index)
    (mid_inverse : Matrix (n + 1))
    (mid_right : matMul (comparisonMatrix (midpointMatrix matrix)) mid_inverse = one)
    (mid_left : matMul mid_inverse (comparisonMatrix (midpointMatrix matrix)) = one)
    (mid_inverse_nonnegative : ∀ row column, 0 ≤ mid_inverse row column)
    (contraction : ∀ index,
      matVec (matMul mid_inverse (radiusMatrix matrix)) weight index < weight index) :
    IsMMatrix (intervalComparison matrix) := by
  let comparison := comparisonMatrix (midpointMatrix matrix)
  let radius := radiusMatrix matrix
  let scaled := matMul mid_inverse radius
  have radius_nonnegative : ∀ row column, 0 ≤ radius row column := by
    intro row column
    exact radius_nonnegative (proper row column)
  have scaled_nonnegative : ∀ row column, 0 ≤ scaled row column :=
    matMul_nonnegative mid_inverse_nonnegative radius_nonnegative
  have criterion : IsMMatrix (sub one scaled) := by
    refine ⟨?_, weight, weight_positive, ?_⟩
    · intro row column different
      show one row column - scaled row column ≤ 0
      rw [show one row column = (if column = row then (1 : ℚ) else 0) from rfl,
        if_neg (fun equal => different equal.symm)]
      have := scaled_nonnegative row column
      linarith
    · intro row
      rw [sub_one_matVec]
      show 0 < weight row - matVec (matMul mid_inverse radius) weight row
      have := contraction row
      linarith
  obtain ⟨scaled_inverse, scaled_right, scaled_left, scaled_inverse_nonnegative⟩ :=
    criterion.nonsingular_inverse_nonnegative
  have factor : sub comparison radius = matMul comparison (sub one scaled) := by
    rw [Inverse.matMul_sub_right, Inverse.matMul_one]
    show comparison - radius = comparison - matMul comparison scaled
    rw [show matMul comparison scaled = radius from by
      show matMul comparison (matMul mid_inverse radius) = radius
      rw [← Inverse.matMul_assoc, mid_right, Inverse.one_matMul]]
  have right_inverse :
      matMul (sub comparison radius) (matMul scaled_inverse mid_inverse) = one := by
    have inner : matMul (sub one scaled) (matMul scaled_inverse mid_inverse) =
        mid_inverse := by
      rw [← Inverse.matMul_assoc, scaled_right, Inverse.one_matMul]
    rw [factor, Inverse.matMul_assoc, inner, mid_right]
  have candidate_nonnegative :
      ∀ row column, 0 ≤ matMul scaled_inverse mid_inverse row column :=
    matMul_nonnegative scaled_inverse_nonnegative mid_inverse_nonnegative
  have scaled_inverse_diagonal : ∀ index, 0 < scaled_inverse index index :=
    m_matrix_inverse_diagonal_positive _ _ criterion scaled_right
      scaled_inverse_nonnegative
  have comparison_inverse_diagonal : ∀ index, 0 < mid_inverse index index :=
    m_matrix_inverse_diagonal_positive _ _ mid_criterion mid_right
      mid_inverse_nonnegative
  let witness : Vector (n + 1) :=
    matVec (matMul scaled_inverse mid_inverse) (fun _ => 1)
  have witness_positive : ∀ index, 0 < witness index := by
    intro index
    have diagonal_positive : 0 < matMul scaled_inverse mid_inverse index index := by
      show 0 < ∑ other, scaled_inverse index other * mid_inverse other index
      apply Finset.sum_pos'
      · intro other _
        exact mul_nonneg (scaled_inverse_nonnegative _ _)
          (mid_inverse_nonnegative _ _)
      · exact ⟨index, Finset.mem_univ index,
          mul_pos (scaled_inverse_diagonal index)
            (comparison_inverse_diagonal index)⟩
    show 0 < ∑ other, matMul scaled_inverse mid_inverse index other * 1
    apply Finset.sum_pos'
    · intro other _
      simpa using candidate_nonnegative index other
    · exact ⟨index, Finset.mem_univ index, by simpa using diagonal_positive⟩
  have witness_image : ∀ index, 0 < matVec (sub comparison radius) witness index := by
    intro index
    have : matVec (sub comparison radius) witness =
        matVec (sub comparison radius) (matVec (matMul scaled_inverse mid_inverse)
          (fun _ => 1)) := rfl
    rw [this, ← matVec_matMul, right_inverse, matVec_one]
    simp
  have radius_criterion : IsMMatrix (sub comparison radius) := by
    refine ⟨?_, witness, witness_positive, witness_image⟩
    intro row column different
    show comparison row column - radius row column ≤ 0
    have off_diagonal : comparison row column ≤ 0 := by
      show comparisonMatrix (midpointMatrix matrix) row column ≤ 0
      rw [comparisonMatrix, ite_eq_right different]
      exact neg_nonpos.mpr (abs_nonneg _)
    have rad := radius_nonnegative row column
    linarith
  exact h_matrix_of_mid_and_radius matrix proper mid_criterion radius_criterion

/-- Theorem 2.9.2 in algebraic form: `A` is an H-matrix iff `mid A` is an
H-matrix and `<mid A>^-1 rad A` has a positive invariant vector below one. -/
theorem h_matrix_iff_mid_and_contraction
    (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (proper : ∀ row column, (matrix row column).IsProper)
    (criterion_eq : intervalComparison matrix =
      sub (comparisonMatrix (midpointMatrix matrix)) (radiusMatrix matrix)) :
    IsMMatrix (intervalComparison matrix) ↔
      IsMMatrix (comparisonMatrix (midpointMatrix matrix)) ∧
        ∃ weight : Vector (n + 1), (∀ index, 0 < weight index) ∧
          ∃ mid_inverse : Matrix (n + 1),
            matMul (comparisonMatrix (midpointMatrix matrix)) mid_inverse = one ∧
            matMul mid_inverse (comparisonMatrix (midpointMatrix matrix)) = one ∧
            ∀ index,
              matVec (matMul mid_inverse (radiusMatrix matrix)) weight index
                < weight index := by
  constructor
  · intro h_matrix
    have mid := mid_of_h_matrix matrix proper h_matrix
    obtain ⟨weight, weight_positive, mid_inverse, mid_right, mid_left, contraction⟩ :=
      radius_contraction_of_h_matrix matrix proper h_matrix criterion_eq
    exact ⟨mid, weight, weight_positive, mid_inverse, mid_right, mid_left, contraction⟩
  · intro ⟨mid_criterion, weight, weight_positive, mid_inverse, mid_right, mid_left,
      contraction⟩
    obtain ⟨canonical, _, canonical_left, canonical_nonnegative⟩ :=
      mid_criterion.nonsingular_inverse_nonnegative
    have equal : mid_inverse = canonical :=
      right_inverse_eq_left_inverse canonical_left mid_right
    have mid_inverse_nonnegative :
        ∀ row column, 0 ≤ mid_inverse row column := by
      rw [equal]
      exact canonical_nonnegative
    exact h_matrix_of_mid_and_contraction matrix proper mid_criterion weight
      weight_positive mid_inverse mid_right mid_left mid_inverse_nonnegative
      contraction

end HMatrixRadius

end IntvalpyKernel
