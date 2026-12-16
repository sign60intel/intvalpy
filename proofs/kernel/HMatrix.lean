import kernel.MMatrix
import kernel.IntervalNormCore

/-!
Book §2.9: a rational H-matrix regularity criterion.

A rational matrix `A` is an H-matrix in the sense used here when its
comparison matrix `M(A)` (diagonal `|a_ii|`, off-diagonal `-|a_ij|`) is an
M-matrix, i.e. a Z-matrix with `M(A) 1 > 0`.  The theorem shows that then
`A` is nonsingular (regular).

The proof uses the M-matrix inverse nonnegativity from P1.5: if `A x = 0`,
then `M(A) |x| ≤ 0`, hence `|x| = M(A)^{-1} M(A) |x| ≤ 0`, so `x = 0`.

The statement is over finite rational matrices only.  It does not construct
an interval matrix, does not assert a spectral-radius criterion in the
compiled kernel, and says nothing about binary64 or compiled execution.
-/

namespace IntvalpyKernel

namespace HMatrix

open BigOperators
open IntvalpyKernel.NeumannRegularity
open IntvalpyKernel.MMatrix
open IntvalpyKernel.IntervalNormCore (mag)

set_option maxHeartbeats 1000000

noncomputable section

/-- The comparison matrix of a rational matrix. -/
def comparisonMatrix {n : Nat} (matrix : Matrix (n + 1)) : Matrix (n + 1) :=
  fun row column =>
    if row = column then |matrix row column| else -|matrix row column|

/-- The comparison matrix is a Z-matrix. -/
lemma comparisonMatrix_z {n : Nat} (matrix : Matrix (n + 1)) :
    ∀ row column, row ≠ column → comparisonMatrix matrix row column ≤ 0 := by
  intro row column different
  simp only [comparisonMatrix, ite_eq_right different, neg_nonpos]
  exact abs_nonneg _

/-- Diagonal dominance of a row of `|A|` from the kernel `A x = 0`. -/
lemma abs_row_bound {n : Nat} (matrix : Matrix (n + 1))
    (vector : Vector (n + 1)) (row : Fin (n + 1))
    (zero : matVec matrix vector row = 0) :
    |matrix row row| * |vector row| ≤
      ∑ column ∈ Finset.univ.erase row,
        |matrix row column| * |vector column| := by
  have rowsum : matVec matrix vector row =
      matrix row row * vector row +
        ∑ column ∈ Finset.univ.erase row,
          matrix row column * vector column := by
    rw [matVec]
    rw [← Finset.add_sum_erase Finset.univ
      (fun column => matrix row column * vector column) (Finset.mem_univ row)]
  have rearranged : matrix row row * vector row =
      -∑ column ∈ Finset.univ.erase row,
        matrix row column * vector column := by
    linarith
  have absbound : |matrix row row| * |vector row| =
      |∑ column ∈ Finset.univ.erase row,
        matrix row column * vector column| := by
    rw [← abs_mul, rearranged, abs_neg]
  calc
    |matrix row row| * |vector row|
        = |∑ column ∈ Finset.univ.erase row,
            matrix row column * vector column| := absbound
    _ ≤ ∑ column ∈ Finset.univ.erase row,
          |matrix row column * vector column| :=
        Finset.abs_sum_le_sum_abs _ _
    _ = ∑ column ∈ Finset.univ.erase row,
          |matrix row column| * |vector column| := by
        apply Finset.sum_congr rfl
        intro column _
        rw [abs_mul]

/-- If `A x = 0`, then `M(A) |x| ≤ 0` row-wise. -/
lemma comparison_matVec_abs_nonpos {n : Nat} (matrix : Matrix (n + 1))
    (vector : Vector (n + 1)) (row : Fin (n + 1))
    (zero : matVec matrix vector row = 0) :
    matVec (comparisonMatrix matrix) (fun index => |vector index|) row ≤ 0 := by
  have bound := abs_row_bound matrix vector row zero
  have Mrow : matVec (comparisonMatrix matrix) (fun index => |vector index|) row =
      |matrix row row| * |vector row| -
        ∑ column ∈ Finset.univ.erase row,
          |matrix row column| * |vector column| := by
    rw [matVec]
    rw [← Finset.add_sum_erase Finset.univ
      (fun column => comparisonMatrix matrix row column * |vector column|)
      (Finset.mem_univ row)]
    rw [show comparisonMatrix matrix row row * |vector row| =
        |matrix row row| * |vector row| by
      simp [comparisonMatrix]]
    rw [show (∑ column ∈ Finset.univ.erase row,
          comparisonMatrix matrix row column * |vector column|) =
        -∑ column ∈ Finset.univ.erase row,
          |matrix row column| * |vector column| by
      rw [← Finset.sum_neg_distrib]
      apply Finset.sum_congr rfl
      intro column hmem
      have hne : row ≠ column := by
        have h : column ≠ row := (Finset.mem_erase.mp hmem).1
        exact fun same => h same.symm
      simp only [comparisonMatrix, ite_eq_right hne]
      ring]
    ring
  linarith

/-- H-matrix regularity from a nonnegative left inverse of the comparant. -/
theorem h_matrix_nonsingular_of_comparant_inverse {n : Nat}
    (matrix : Matrix (n + 1)) (Minv : Matrix (n + 1))
    (Minv_left : matMul Minv (comparisonMatrix matrix) = one)
    (Minv_nonneg : ∀ row column, 0 ≤ Minv row column) :
    ∃ inverse : Matrix (n + 1),
      matMul matrix inverse = one ∧
      matMul inverse matrix = one := by
  let M := comparisonMatrix matrix
  -- Injectivity of `A`: `A x = 0` forces `x = 0`.
  have injective : Function.Injective (Inverse.toLin matrix) := by
    intro left right equal
    have difference : matVec matrix (left - right) = 0 := by
      have applied : Inverse.toLin matrix (left - right) = 0 := by
        rw [LinearMap.map_sub, equal, sub_self]
      simpa using applied
    let vector : Vector (n + 1) := left - right
    have hz : matVec matrix vector = 0 := difference
    let absolute : Vector (n + 1) := fun index => |vector index|
    have M_abs_le : ∀ row, matVec M absolute row ≤ 0 := by
      intro row
      exact comparison_matVec_abs_nonpos matrix vector row (congrFun hz row)
    have y_le_zero : ∀ index, absolute index ≤ 0 := by
      intro index
      have hMinv : matVec Minv (matVec M absolute) = absolute := by
        have hh : matVec (matMul Minv M) absolute = matVec one absolute := by
          rw [Minv_left]
        rw [Inverse.matVec_matMul] at hh
        rw [Inverse.matVec_one] at hh
        exact hh
      have component :
          (∑ column, Minv index column * matVec M absolute column) =
            absolute index :=
        congrFun hMinv index
      have sumbound :
          (∑ column, Minv index column * matVec M absolute column) ≤ 0 := by
        apply Finset.sum_nonpos
        intro column _
        exact mul_nonpos_of_nonneg_of_nonpos
          (Minv_nonneg index column) (M_abs_le column)
      linarith
    have abszero : ∀ index, absolute index = 0 := by
      intro index
      exact le_antisymm (y_le_zero index) (abs_nonneg (vector index))
    have vector_zero : vector = 0 := by
      funext index
      exact abs_eq_zero.mp (abszero index)
    exact sub_eq_zero.mp vector_zero
  -- Surjectivity from finite dimension.
  have surjective : Function.Surjective (Inverse.toLin matrix) :=
    (LinearMap.injective_iff_surjective
      (f := Inverse.toLin matrix)).mp injective
  -- Build the inverse column by column.
  let columns : Fin (n + 1) → Vector (n + 1) :=
    fun column => Classical.choose (surjective (Pi.single column (1 : ℚ)))
  have columns_spec : ∀ column,
      matVec matrix (columns column) =
        (Pi.single column (1 : ℚ) : Vector (n + 1)) := by
    intro column
    simpa [columns] using
      Classical.choose_spec (surjective (Pi.single column (1 : ℚ)))
  let inverse : Matrix (n + 1) := fun row column => columns column row
  have right_inverse : matMul matrix inverse = one := by
    funext row column
    have entry := congrFun (columns_spec column) row
    calc
      matMul matrix inverse row column
          = matVec matrix (columns column) row := by
            simp [matMul, matVec, inverse]
      _ = (Pi.single column (1 : ℚ) : Vector (n + 1)) row := entry
      _ = one row column := Inverse.pi_single_eq_one row column
  have left_inverse : matMul inverse matrix = one := by
    funext row column
    have fixed : matVec matrix
        (matVec inverse (matVec matrix (Pi.single column (1 : ℚ)))) =
        matVec matrix (Pi.single column (1 : ℚ)) := by
      calc
        matVec matrix
            (matVec inverse (matVec matrix (Pi.single column (1 : ℚ))))
            = matVec (matMul matrix inverse)
                (matVec matrix (Pi.single column (1 : ℚ))) := by
                rw [Inverse.matVec_matMul]
        _ = matVec one
              (matVec matrix (Pi.single column (1 : ℚ))) := by
                rw [right_inverse]
        _ = matVec matrix (Pi.single column (1 : ℚ)) :=
              Inverse.matVec_one _
    have solved : matVec inverse
        (matVec matrix (Pi.single column (1 : ℚ))) =
        (Pi.single column (1 : ℚ) : Vector (n + 1)) := injective fixed
    have column_entry : matVec (matMul inverse matrix)
        (Pi.single column (1 : ℚ)) =
        (Pi.single column (1 : ℚ) : Vector (n + 1)) := by
      rw [Inverse.matVec_matMul]
      exact solved
    have entry := congrFun column_entry row
    rw [matVec, Finset.sum_eq_single column] at entry
    · have simplified : matMul inverse matrix row column =
          (Pi.single column (1 : ℚ) : Vector (n + 1)) row := by
        simpa using entry
      calc
        matMul inverse matrix row column
            = (Pi.single column (1 : ℚ) : Vector (n + 1)) row := simplified
        _ = one row column := Inverse.pi_single_eq_one row column
    · intro other _ different
      rw [Pi.single_eq_of_ne different]
      simp
    · intro absent
      exact absurd (Finset.mem_univ column) absent
  exact ⟨inverse, right_inverse, left_inverse⟩

/-- H-matrix regularity: a positive comparison matrix gives a nonsingular
    matrix. -/
theorem h_matrix_regular {n : Nat} (matrix : Matrix (n + 1))
    (positive_comparison :
      ∀ row, 0 < matVec (comparisonMatrix matrix) (fun _ => (1 : ℚ)) row) :
    ∃ inverse : Matrix (n + 1),
      matMul matrix inverse = one ∧
      matMul inverse matrix = one := by
  obtain ⟨Minv, _, Minv_left, Minv_nonneg⟩ :=
    m_matrix_normalized (comparisonMatrix matrix) (comparisonMatrix_z matrix)
      positive_comparison
  exact h_matrix_nonsingular_of_comparant_inverse matrix Minv Minv_left Minv_nonneg

/-- H-matrix regularity for a general positive vector (proposition 2.9.2
with the regularity conclusion). -/
theorem h_matrix_regular_general {n : Nat} (matrix : Matrix (n + 1))
    (vector : Vector (n + 1))
    (positive_vector : ∀ index, 0 < vector index)
    (positive_comparison :
      ∀ row, 0 < matVec (comparisonMatrix matrix) vector row) :
    ∃ inverse : Matrix (n + 1),
      matMul matrix inverse = one ∧
      matMul inverse matrix = one := by
  obtain ⟨Minv, _, Minv_left, Minv_nonneg⟩ :=
    m_matrix_general (comparisonMatrix matrix) vector
      (comparisonMatrix_z matrix) positive_vector positive_comparison
  exact h_matrix_nonsingular_of_comparant_inverse matrix Minv Minv_left Minv_nonneg

end

/-- Comparant entry of one interval: the minimum modulus, zero if the
interval contains zero (book definition 2.9.4 and (2.49)). -/
def intervalComparantEntry (interval : Interval) : ℚ :=
  if interval.lower ≤ 0 ∧ 0 ≤ interval.upper then 0
  else min |interval.lower| |interval.upper|

lemma intervalComparantEntry_le_abs (interval : Interval)
    (proper : interval.IsProper) {value : ℚ}
    (member : interval.lower ≤ value ∧ value ≤ interval.upper) :
    intervalComparantEntry interval ≤ |value| := by
  unfold intervalComparantEntry
  by_cases contains : interval.lower ≤ 0 ∧ 0 ≤ interval.upper
  · rw [ite_eq_left contains]
    exact abs_nonneg _
  · rw [ite_eq_right contains]
    rcases le_or_gt interval.upper 0 with hnegative | hpositive
    · have hupper_neg : interval.upper < 0 := by
        rcases lt_or_eq_of_le hnegative with h | h
        · exact h
        · exfalso
          exact contains ⟨by linarith [proper, h], by rw [h]⟩
      have hvalue_neg : value < 0 := lt_of_le_of_lt member.2 hupper_neg
      have bound : |interval.upper| ≤ |value| := by
        rw [abs_of_neg hupper_neg, abs_of_neg hvalue_neg]
        linarith [member.2]
      exact le_trans (min_le_right _ _) bound
    · have hlower_pos : 0 < interval.lower := by
        rcases le_or_gt interval.lower 0 with h | h
        · exfalso
          exact contains ⟨h, le_of_lt hpositive⟩
        · exact h
      have hvalue_pos : 0 < value := lt_of_lt_of_le hlower_pos member.1
      have bound : |interval.lower| ≤ |value| := by
        rw [abs_of_pos hlower_pos, abs_of_pos hvalue_pos]
        linarith [member.1]
      exact le_trans (min_le_left _ _) bound

/-- Comparant of an interval matrix (definition 2.9.4). -/
def intervalComparison {n : Nat} (matrix : Fin n → Fin n → Interval) : Matrix n :=
  fun row column =>
    if row = column then intervalComparantEntry (matrix row column)
    else -mag (matrix row column)

/-- A member's comparant dominates the comparant of the interval matrix
(book (2.54)). -/
lemma intervalComparison_le_comparisonMatrix {n : Nat}
    (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (proper : ∀ row column, (matrix row column).IsProper)
    (point : Matrix (n + 1))
    (member : ∀ row column, (matrix row column).lower ≤ point row column ∧
      point row column ≤ (matrix row column).upper) :
    ∀ row column, intervalComparison matrix row column ≤
      comparisonMatrix point row column := by
  intro row column
  unfold intervalComparison comparisonMatrix
  by_cases same : row = column
  · rw [ite_eq_left same, ite_eq_left same]
    exact intervalComparantEntry_le_abs (matrix row column) (proper row column)
      (member row column)
  · rw [ite_eq_right same, ite_eq_right same]
    apply neg_le_neg
    rw [mag, abs_le]
    constructor
    · have hleft : -(max |(matrix row column).lower| |(matrix row column).upper|) ≤
          (matrix row column).lower := by
        have h1 := neg_abs_le (matrix row column).lower
        have h2 : |(matrix row column).lower| ≤
            max |(matrix row column).lower| |(matrix row column).upper| :=
          le_max_left _ _
        linarith
      linarith [(member row column).1]
    · have hright : (matrix row column).upper ≤
          max |(matrix row column).lower| |(matrix row column).upper| := by
        have h1 := le_abs_self (matrix row column).upper
        have h2 : |(matrix row column).upper| ≤
            max |(matrix row column).lower| |(matrix row column).upper| :=
          le_max_right _ _
        linarith
      linarith [(member row column).2]

/-- Theorem 2.9 / proposition 2.9.1, regularity direction: if the comparant of
an interval matrix is an M-matrix, every member is an H-matrix and nonsingular. -/
theorem interval_h_matrix_regular {n : Nat}
    (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (proper : ∀ row column, (matrix row column).IsProper)
    (comparant_m_matrix : IsMMatrix (intervalComparison matrix)) :
    ∀ point, Member matrix point →
      ∃ inverse : Matrix (n + 1),
        matMul point inverse = one ∧
        matMul inverse point = one := by
  obtain ⟨comparant_z, vector, positive, image⟩ := comparant_m_matrix
  intro point member
  have point_positive : ∀ row,
      0 < matVec (comparisonMatrix point) vector row := by
    intro row
    exact lt_of_lt_of_le (image row)
      (matVec_monotone
        (fun index_column _ =>
          intervalComparison_le_comparisonMatrix matrix proper point member
            index_column _)
        (fun index => le_of_lt (positive index)) row)
  exact h_matrix_regular_general point vector positive point_positive


end HMatrix

end IntvalpyKernel
