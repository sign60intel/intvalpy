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



/-- Entrywise absolute value of a point matrix. -/
def absEntry {n : Nat} (matrix : Matrix n) : Matrix n :=
  fun row column => |matrix row column|

lemma absEntry_nonnegative {n : Nat} (matrix : Matrix n) :
    ∀ row column, 0 ≤ absEntry matrix row column :=
  fun _ _ => abs_nonneg _

lemma matMul_abs_le {n : Nat} (left right : Matrix n) :
    ∀ row column, |matMul left right row column| ≤
      matMul (absEntry left) (absEntry right) row column := by
  intro row column
  calc |matMul left right row column|
      = |∑ index, left row index * right index column| := rfl
    _ ≤ ∑ index, |left row index * right index column| :=
        Finset.abs_sum_le_sum_abs _ _
    _ = ∑ index, |left row index| * |right index column| := by
        apply Finset.sum_congr rfl
        intro index _
        rw [abs_mul]
    _ = matMul (absEntry left) (absEntry right) row column := rfl

lemma matMul_nonnegative {n : Nat} {left right : Matrix n}
    (hleft : ∀ row column, 0 ≤ left row column)
    (hright : ∀ row column, 0 ≤ right row column) :
    ∀ row column, 0 ≤ matMul left right row column := by
  intro row column
  show 0 ≤ ∑ index, left row index * right index column
  exact Finset.sum_nonneg (fun index _ =>
    mul_nonneg (hleft row index) (hright index column))

lemma matMul_le_matMul_left_abs {n : Nat} (left : Matrix n) {inner outer : Matrix n}
    (nonnegative : ∀ row column, 0 ≤ left row column)
    (entrywise : ∀ row column, inner row column ≤ outer row column) :
    ∀ row column, matMul left inner row column ≤ matMul left outer row column := by
  intro row column
  show (∑ index, left row index * inner index column) ≤
    ∑ index, left row index * outer index column
  exact Finset.sum_le_sum (fun index _ =>
    mul_le_mul_of_nonneg_left (entrywise index column) (nonnegative row index))

lemma matMul_sub_right {n : Nat} (left : Matrix n) (first second : Matrix n) :
    matMul left (sub first second) =
      fun row column =>
        matMul left first row column - matMul left second row column := by
  ext row column
  show (∑ index, left row index * (first index column - second index column)) =
    (∑ index, left row index * first index column) -
      ∑ index, left row index * second index column
  rw [← Finset.sum_sub_distrib]
  apply Finset.sum_congr rfl
  intro index _
  ring

lemma matMul_sub_left {n : Nat} (first second right : Matrix n) :
    matMul (sub first second) right =
      fun row column =>
        matMul first right row column - matMul second right row column := by
  ext row column
  show (∑ index, (first row index - second row index) * right index column) =
    (∑ index, first row index * right index column) -
      ∑ index, second row index * right index column
  rw [← Finset.sum_sub_distrib]
  apply Finset.sum_congr rfl
  intro index _
  ring

lemma matNorm_le {n : Nat} (matrix : Matrix (n + 1)) {bound : ℚ}
    (h : ∀ row, rowSum matrix row ≤ bound) : matNorm matrix ≤ bound := by
  unfold matNorm
  exact Finset.sup'_le _ _ (fun row _ => h row)

lemma diagonal_single {n : Nat} (vector : Vector n) (index : Fin n) :
    diagonal vector index index = vector index := by
  simp [diagonal]

lemma diagonal_abs {n : Nat} (vector : Vector n) :
    absEntry (diagonal vector) = diagonal (fun index => |vector index|) := by
  ext row column
  show |(if row = column then vector row else 0)| =
    (if row = column then |vector row| else 0)
  by_cases same : row = column <;> simp [same]

lemma diagonal_one {n : Nat} : diagonal (fun _ : Fin n => (1 : ℚ)) = one := by
  ext row column
  show (if row = column then (1 : ℚ) else 0) = if column = row then 1 else 0
  by_cases same : row = column
  · subst same
    simp
  · simp [same, Ne.symm same]

lemma diagonal_mul_reciprocal_left {n : Nat} (vector : Vector n)
    (nonzero : ∀ index, vector index ≠ 0) :
    matMul (diagonal (fun index => 1 / vector index)) (diagonal vector) = one := by
  have hfunction : (fun index => (1 / vector index) * vector index) =
      fun _ => (1 : ℚ) := by
    funext index
    exact one_div_mul_cancel (nonzero index)
  rw [show matMul (diagonal (fun index => 1 / vector index)) (diagonal vector) =
    diagonal (fun index => (1 / vector index) * vector index) from
    diagonal_mul_diagonal _ _]
  rw [hfunction, diagonal_one]

/-- The comparison matrix has positive diagonal entries when it is an
M-matrix. -/
lemma comparisonMatrix_diagonal_pos {n : Nat} (matrix : Matrix (n + 1))
    (vector : Vector (n + 1)) (positive : ∀ index, 0 < vector index)
    (image : ∀ row, 0 < matVec (comparisonMatrix matrix) vector row)
    (row : Fin (n + 1)) : 0 < comparisonMatrix matrix row row := by
  have hsum : (∑ column ∈ Finset.univ.erase row,
      comparisonMatrix matrix row column * vector column) ≤ 0 := by
    apply Finset.sum_nonpos
    intro column hmember
    have different : row ≠ column := by
      intro same
      exact (Finset.mem_erase.mp hmember).1 same.symm
    exact mul_nonpos_of_nonpos_of_nonneg
      (comparisonMatrix_z matrix row column different)
      (le_of_lt (positive column))
  have hsplit := Finset.add_sum_erase Finset.univ
    (fun column => comparisonMatrix matrix row column * vector column)
    (Finset.mem_univ row)
  have himage := image row
  have hproduct : 0 < comparisonMatrix matrix row row * vector row := by
    have hidentity : comparisonMatrix matrix row row * vector row =
        matVec (comparisonMatrix matrix) vector row -
          ∑ column ∈ Finset.univ.erase row,
            comparisonMatrix matrix row column * vector column := by
      rw [matVec]
      linarith [hsplit]
    rw [hidentity]
    linarith
  have hproduct' : 0 < vector row * comparisonMatrix matrix row row := by
    rw [mul_comm]
    exact hproduct
  exact pos_of_mul_pos_right hproduct' (le_of_lt (positive row))

/-- The inverse of an H-matrix is bounded by the inverse of its comparant, so
the inverse norms are ordered (book §2.9). -/
theorem h_matrix_inverse_norm_bound {n : Nat} (matrix : Matrix (n + 1))
    (positive_comparison :
      ∀ row, 0 < matVec (comparisonMatrix matrix) (fun _ => (1 : ℚ)) row)
    {inverse comparant_inverse : Matrix (n + 1)}
    (right_inverse : matMul matrix inverse = one)
    (comparant_right : matMul (comparisonMatrix matrix) comparant_inverse = one)
    (comparant_left : matMul comparant_inverse (comparisonMatrix matrix) = one) :
    matNorm inverse ≤ matNorm comparant_inverse := by
  let M := comparisonMatrix matrix
  have M_z : ∀ row column, row ≠ column → M row column ≤ 0 := by
    simpa [M] using comparisonMatrix_z matrix
  have M_image : ∀ row, 0 < matVec M (fun _ => (1 : ℚ)) row := by
    simpa [M] using positive_comparison
  have M_criterion : IsMMatrix M :=
    ⟨M_z, (fun _ => (1 : ℚ)),
      (fun _ => show (0 : ℚ) < 1 by norm_num), M_image⟩
  obtain ⟨Minv, Minv_right, Minv_left, Minv_nonneg⟩ :=
    M_criterion.nonsingular_inverse_nonnegative
  have comparant_eq : comparant_inverse = Minv :=
    right_inverse_eq_left_inverse Minv_left comparant_right
  rw [comparant_eq]
  let d : Vector (n + 1) := fun index => matrix index index
  have d_pos : ∀ index, 0 < |d index| := by
    intro index
    have hpos := comparisonMatrix_diagonal_pos matrix (fun _ => (1 : ℚ))
      (fun _ => by norm_num) positive_comparison index
    simpa [comparisonMatrix, d] using hpos
  have d_nonzero : ∀ index, d index ≠ 0 :=
    fun index => abs_pos.mp (d_pos index)
  let D : Matrix (n + 1) := diagonal d
  let Dinv : Matrix (n + 1) := diagonal (fun index => 1 / d index)
  let B : Matrix (n + 1) :=
    fun row column => if row = column then 0 else matrix row column
  let N : Matrix (n + 1) := fun row column => -B row column
  have D_right : matMul D Dinv = one := diagonal_mul_reciprocal d d_nonzero
  have D_left : matMul Dinv D = one :=
    diagonal_mul_reciprocal_left d d_nonzero
  have M_eq : ∀ i j, M i j = |D i j| - |B i j| := by
    intro i j
    show comparisonMatrix matrix i j = |D i j| - |B i j|
    by_cases same : i = j
    · subst same
      simp [comparisonMatrix, D, B, diagonal, d]
    · simp [comparisonMatrix, D, B, diagonal, same]
  have matrix_sub : matrix = sub D N := by
    ext row column
    show matrix row column = D row column - N row column
    by_cases same : row = column
    · subst same
      have hD : D row row = matrix row row := by simp [D, diagonal, d]
      have hN : N row row = 0 := by simp [N, B]
      rw [hD, hN, sub_zero]
    · rw [show N row column = -matrix row column from by simp [N, B, same]]
      rw [show D row column = 0 from by simp [D, diagonal, same, d]]
      ring
  let C : Matrix (n + 1) := matMul Dinv N
  let E : Matrix (n + 1) :=
    matMul (diagonal (fun index => 1 / |d index|)) (absEntry B)
  have matrix_eq : matrix = matMul D (sub one C) := by
    rw [matrix_sub]
    rw [matMul_sub_right, matMul_one]
    rw [show matMul D C = N from by
      show matMul D (matMul Dinv N) = N
      rw [← matMul_assoc, D_right, one_matMul]]
    rfl
  let X : Matrix (n + 1) := matMul inverse D
  have X_left : matMul (sub one C) X = one := by
    have hC : sub one C = matMul Dinv matrix := by
      rw [matrix_eq]
      show sub one C = matMul Dinv (matMul D (sub one C))
      rw [← matMul_assoc Dinv D (sub one C), D_left, one_matMul]
    show matMul (sub one C) (matMul inverse D) = one
    rw [hC]
    rw [matMul_assoc, ← matMul_assoc matrix inverse D, right_inverse,
      one_matMul]
    exact D_left
  have X_shift : X = fun i j => one i j + matMul C X i j := by
    have h := X_left
    rw [matMul_sub_left] at h
    -- h : (fun r c => matMul one X r c - matMul C X r c) = one
    funext i j
    have entry := congrFun (congrFun h i) j
    beta_reduce at entry
    rw [one_matMul] at entry
    show X i j = one i j + matMul C X i j
    linarith
  have one_nonnegative : ∀ (i j : Fin (n + 1)), 0 ≤ one i j := by
    intro i j
    show 0 ≤ (if j = i then (1 : ℚ) else 0)
    split_ifs <;> norm_num
  have one_abs : ∀ (i j : Fin (n + 1)), |one i j| = one i j :=
    fun i j => abs_of_nonneg (one_nonnegative i j)
  have Dinv_abs : absEntry Dinv = diagonal (fun index => 1 / |d index|) := by
    show absEntry (diagonal (fun index => 1 / d index)) = _
    rw [diagonal_abs]
    congr 1
    funext index
    rw [abs_div, abs_one]
  have N_abs : absEntry N = absEntry B := by
    ext row column
    show |N row column| = |B row column|
    change |-B row column| = |B row column|
    rw [abs_neg]
  have C_abs_le : ∀ i j, |C i j| ≤ E i j := by
    intro i j
    calc |C i j| = |matMul Dinv N i j| := rfl
      _ ≤ matMul (absEntry Dinv) (absEntry N) i j := matMul_abs_le Dinv N i j
      _ = E i j := by rw [Dinv_abs, N_abs]
  have habsX : ∀ i j, |X i j| ≤ one i j + matMul E (absEntry X) i j := by
    intro i j
    have hshift := congrFun (congrFun X_shift i) j
    calc |X i j| = |one i j + matMul C X i j| := by rw [hshift]
      _ ≤ |one i j| + |matMul C X i j| := abs_add_le _ _
      _ ≤ one i j + matMul E (absEntry X) i j := by
          have hbound : |matMul C X i j| ≤ matMul E (absEntry X) i j :=
            calc |matMul C X i j| ≤ matMul (absEntry C) (absEntry X) i j :=
                  matMul_abs_le C X i j
              _ ≤ matMul E (absEntry X) i j :=
                  matMul_le_matMul_right (absEntry X) C_abs_le
                    (absEntry_nonnegative X) i j
          rw [one_abs]
          linarith
  have hIE_absX : ∀ i j, matMul (sub one E) (absEntry X) i j ≤ one i j := by
    intro i j
    rw [matMul_sub_left]
    show matMul one (absEntry X) i j - matMul E (absEntry X) i j ≤ one i j
    rw [one_matMul]
    change |X i j| - matMul E (absEntry X) i j ≤ one i j
    linarith [habsX i j]
  let Y : Matrix (n + 1) :=
    matMul Minv (diagonal (fun index => |d index|))
  have Y_nonnegative : ∀ i j, 0 ≤ Y i j :=
    matMul_nonnegative Minv_nonneg (fun row column => by
      show 0 ≤ (if row = column then |d row| else 0)
      split_ifs <;> positivity)
  have hIE : sub one E = matMul (diagonal (fun index => 1 / |d index|)) M := by
    ext i j
    show one i j - matMul (diagonal (fun index => 1 / |d index|))
        (absEntry B) i j =
      matMul (diagonal (fun index => 1 / |d index|)) M i j
    rw [diagonal_matMul, diagonal_matMul]
    beta_reduce
    rw [M_eq i j]
    show one i j - (1 / |d i|) * |B i j| =
      (1 / |d i|) * (|D i j| - |B i j|)
    have hD_entry : |D i j| = if i = j then |d i| else 0 := by
      show |(if i = j then d i else 0)| = _
      by_cases same : i = j <;> simp [same, d]
    rw [hD_entry]
    by_cases same : i = j
    · subst same
      rw [ite_eq_left rfl]
      have hone : one i i = (1 : ℚ) := by simp [one]
      rw [hone]
      show (1 : ℚ) - (1 / |d i|) * |B i i| = (1 / |d i|) * (|d i| - |B i i|)
      field_simp [ne_of_gt (d_pos i)]
    · rw [ite_eq_right same]
      rw [show one i j = 0 from by simp [one, Ne.symm same]]
      ring
  have Y_I_E : matMul Y (sub one E) = one := by
    show matMul (matMul Minv (diagonal (fun index => |d index|)))
      (sub one E) = one
    rw [matMul_assoc, hIE]
    rw [← matMul_assoc (diagonal (fun index => |d index|))
      (diagonal (fun index => 1 / |d index|)) M]
    rw [diagonal_mul_reciprocal (fun index => |d index|)
      (fun index => ne_of_gt (d_pos index))]
    rw [one_matMul]
    exact Minv_left
  have abs_X_le_Y : ∀ i j, |X i j| ≤ Y i j := by
    intro i j
    have hmult := matMul_le_matMul_left_abs Y Y_nonnegative hIE_absX i j
    rw [← matMul_assoc, Y_I_E, one_matMul] at hmult
    rwa [matMul_one] at hmult
  have inverse_eq : inverse = matMul X Dinv := by
    show inverse = matMul (matMul inverse D) Dinv
    rw [matMul_assoc, D_right, matMul_one]
  have entrywise : ∀ i j, |inverse i j| ≤ Minv i j := by
    intro i j
    rw [inverse_eq]
    have expand : matMul X Dinv i j = X i j * (1 / d j) := by
      show (∑ index, X i index * (if index = j then 1 / d index else 0)) =
        X i j * (1 / d j)
      rw [Finset.sum_eq_single j]
      · simp
      · intro other _ different
        simp [different]
      · intro absent
        exact absurd (Finset.mem_univ j) absent
    rw [expand, abs_mul]
    have hone : |1 / d j| = 1 / |d j| := by
      rw [abs_div, abs_one]
    rw [hone]
    have hbound := abs_X_le_Y i j
    have hY : Y i j = Minv i j * |d j| := by
      show matMul Minv (diagonal (fun index => |d index|)) i j = _
      rw [matMul_diagonal]
    rw [hY] at hbound
    have hstep : |X i j| * (1 / |d j|) ≤
        (Minv i j * |d j|) * (1 / |d j|) :=
      mul_le_mul_of_nonneg_right hbound (by positivity)
    rw [mul_assoc, mul_one_div_cancel (ne_of_gt (d_pos j)), mul_one] at hstep
    exact hstep
  apply matNorm_le
  intro row
  calc rowSum inverse row
      = ∑ column, |inverse row column| := rfl
    _ ≤ ∑ column, Minv row column :=
        Finset.sum_le_sum (fun column _ => entrywise row column)
    _ = ∑ column, |Minv row column| := by
        apply Finset.sum_congr rfl
        intro column _
        exact (abs_of_nonneg (Minv_nonneg row column)).symm
    _ = rowSum Minv row := rfl
    _ ≤ matNorm Minv := le_rowSum Minv row

end HMatrix

end IntvalpyKernel
