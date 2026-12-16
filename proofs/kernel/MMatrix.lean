import kernel.NeumannInverse

/-!
Book §2.8: a rational M-matrix criterion.

A rational matrix `A` is an M-matrix in the sense used here when it is a
Z-matrix (nonpositive off-diagonal entries) and `A x > 0` for some positive
vector `x`.  The theorem shows that then `A` is nonsingular and
`A⁻¹ ≥ 0` entrywise.

The proof scales the matrix by `x` to the normalized case `A 1 > 0`,
then uses the splitting `A = D (I − E)` with `D = diag(A)` and a
nonnegative contraction `E`.  The inverse of `I − E` is obtained from a
maximum principle, not from an infinite series.

The statement is over finite rational matrices only.  It does not construct
an interval matrix, does not assert a spectral-radius criterion in the
compiled kernel, and says nothing about binary64 or compiled execution.
-/

namespace IntvalpyKernel

namespace MMatrix

open BigOperators
open IntvalpyKernel.NeumannRegularity

set_option maxHeartbeats 1000000

noncomputable section

/-- A right inverse of a nonnegative contraction is entrywise nonnegative. -/
theorem inverse_nonnegative_of_right_inverse {n : Nat}
    (matrix : Matrix (n + 1)) (inverse : Matrix (n + 1))
    (nonnegative : ∀ row column, 0 ≤ matrix row column)
    (contractive : matNorm matrix < 1)
    (right_inverse : matMul (sub one matrix) inverse = one) :
    ∀ row column, 0 ≤ inverse row column := by
  intro target_row target_col
  by_contra negative
  let column : Vector (n + 1) := fun row => inverse row target_col
  have column_equation :
      matVec (sub one matrix) column =
        (Pi.single target_col (1 : ℚ) : Vector (n + 1)) := by
    funext row
    have h := congrFun (congrFun right_inverse row) target_col
    calc
      matVec (sub one matrix) column row
          = matMul (sub one matrix) inverse row target_col := rfl
      _ = one row target_col := h
      _ = (Pi.single target_col (1 : ℚ) : Vector (n + 1)) row := by
            by_cases same2 : target_col = row
            · simp [one, same2]
            · simp [one, same2]
  obtain ⟨minimum, _, min_property⟩ :=
    Finset.exists_max_image Finset.univ (fun index => -column index)
      Finset.univ_nonempty
  have minimum_le : ∀ other, column minimum ≤ column other := by
    intro other
    have h := min_property other (Finset.mem_univ other)
    linarith
  have minneg : column minimum < 0 :=
    lt_of_le_of_lt (minimum_le target_row) (lt_of_not_ge negative)
  have rowsum_lt : rowSum matrix minimum < 1 := by
    have le := le_rowSum matrix minimum
    linarith [contractive, le]
  have bound :
      matVec (sub one matrix) column minimum ≤
        column minimum * (1 - rowSum matrix minimum) := by
    have expanded := Inverse.sub_one_matVec matrix column
    have component := congrFun expanded minimum
    simp [Pi.sub_apply] at component
    have exbound :
        column minimum * rowSum matrix minimum ≤
          matVec matrix column minimum := by
      have absbound :
          column minimum * rowSum matrix minimum =
            ∑ other, column minimum * |matrix minimum other| := by
        rw [rowSum, Finset.mul_sum]
      rw [absbound]
      have meq : matVec matrix column minimum =
          ∑ other, matrix minimum other * column other := rfl
      rw [meq]
      apply Finset.sum_le_sum
      intro other _
      by_cases posentry : 0 < matrix minimum other
      · have absentry : |matrix minimum other| = matrix minimum other :=
          abs_of_pos posentry
        rw [absentry]
        nlinarith [posentry, nonnegative minimum other,
          minimum_le other, column minimum]
      · have entrynonneg : 0 ≤ matrix minimum other :=
          nonnegative minimum other
        have entryzero : matrix minimum other = 0 :=
          le_antisymm (le_of_not_gt posentry) entrynonneg
        simp [entryzero]
    linarith [component, exbound]
  have product : column minimum * (1 - rowSum matrix minimum) < 0 := by
    have factor : 0 < 1 - rowSum matrix minimum := by linarith
    exact mul_neg_of_neg_of_pos minneg factor
  have rhs : matVec (sub one matrix) column minimum =
      (Pi.single target_col (1 : ℚ) : Vector (n + 1)) minimum := by
    rw [column_equation]
  by_cases same : minimum = target_col
  · have rhsval : (Pi.single target_col (1 : ℚ) : Vector (n + 1)) minimum = 1 := by
      rw [same]
      simp
    linarith [bound, product, rhs, rhsval]
  · have rhsval : (Pi.single target_col (1 : ℚ) : Vector (n + 1)) minimum = 0 := by
      rw [Pi.single_eq_of_ne same]
    linarith [bound, product, rhs, rhsval]

/-- Normalized M-matrix criterion: `A 1 > 0` for a Z-matrix. -/
theorem m_matrix_normalized {n : Nat} (matrix : Matrix (n + 1))
    (z_matrix : ∀ row column, row ≠ column → matrix row column ≤ 0)
    (positive_row_sums : ∀ row, 0 < matVec matrix (fun _ => (1 : ℚ)) row) :
    ∃ inverse : Matrix (n + 1),
      matMul matrix inverse = one ∧
      matMul inverse matrix = one ∧
      ∀ row column, 0 ≤ inverse row column := by
  have diagonal_pos : ∀ row, 0 < matrix row row := by
    intro row
    have sum := positive_row_sums row
    have offdiag_sum :
        ∑ column ∈ Finset.univ.erase row, matrix row column ≤ 0 := by
      apply Finset.sum_nonpos
      intro column hcolumn
      have ne : column ≠ row := (Finset.mem_erase.mp hcolumn).1
      exact z_matrix row column (Ne.symm ne)
    have rowsum : matVec matrix (fun _ => (1 : ℚ)) row =
        matrix row row + ∑ column ∈ Finset.univ.erase row, matrix row column := by
      rw [matVec]
      have h : ∑ column, matrix row column * (fun _ => (1 : ℚ)) column =
          ∑ column, matrix row column := by
        apply Finset.sum_congr rfl
        intro column _
        simp
      rw [h]
      rw [← Finset.add_sum_erase Finset.univ (fun column => matrix row column)
        (Finset.mem_univ row)]
    linarith [sum, offdiag_sum, rowsum]
  let E : Matrix (n + 1) := fun row column =>
    (if row = column then (1 : ℚ) else 0) - matrix row column / matrix row row
  have E_nonneg : ∀ row column, 0 ≤ E row column := by
    intro row column
    by_cases same : row = column
    · subst same
      unfold E
      rw [if_pos rfl]
      rw [div_self (ne_of_gt (diagonal_pos row))]
      simp
    · have off : matrix row column ≤ 0 := z_matrix row column same
      have diag : 0 < matrix row row := diagonal_pos row
      have ratio : matrix row column / matrix row row ≤ 0 :=
        div_nonpos_of_nonpos_of_nonneg off (le_of_lt diag)
      unfold E
      simp [same]
      linarith [ratio]
  have E_contractive : matNorm E < 1 := by
    have rowsum_lt : ∀ row, rowSum E row < 1 := by
      intro row
      have diag : 0 < matrix row row := diagonal_pos row
      have hsum : rowSum E row =
          1 - matVec matrix (fun _ => (1 : ℚ)) row / matrix row row := by
        have nonnegrow : rowSum E row = ∑ column, E row column := by
          unfold rowSum
          apply Finset.sum_congr rfl
          intro column _
          rw [abs_of_nonneg (E_nonneg row column)]
        rw [nonnegrow]
        unfold E
        rw [Finset.sum_sub_distrib]
        have h1 : ∑ column, (if row = column then (1 : ℚ) else 0) = 1 := by
          rw [Finset.sum_eq_single row]
          · simp
          · intro column _ different
            simp [Ne.symm different]
          · intro absent
            exact absurd (Finset.mem_univ row) absent
        have h2 : ∑ column, matrix row column / matrix row row =
            matVec matrix (fun _ => (1 : ℚ)) row / matrix row row := by
          rw [matVec, Finset.sum_div]
          apply Finset.sum_congr rfl
          intro column _
          ring
        linarith [h1, h2]
      have ratio_pos : 0 < matVec matrix (fun _ => (1 : ℚ)) row / matrix row row :=
        div_pos (positive_row_sums row) diag
      linarith [hsum, ratio_pos]
    unfold matNorm
    rw [Finset.sup'_lt_iff Finset.univ_nonempty]
    intro row _
    exact rowsum_lt row
  obtain ⟨C0, C0right, C0left, _⟩ :=
    Inverse.neumann_inverse_bound E E_contractive
  have C0_nonneg : ∀ row column, 0 ≤ C0 row column :=
    inverse_nonnegative_of_right_inverse E C0 E_nonneg E_contractive C0right
  let inverse : Matrix (n + 1) := fun row column =>
    C0 row column / matrix column column
  have inverse_nonneg : ∀ row column, 0 ≤ inverse row column := by
    intro row column
    have diag : 0 < matrix column column := diagonal_pos column
    exact div_nonneg (C0_nonneg row column) (le_of_lt diag)
  have right_inverse : matMul matrix inverse = one := by
    funext row column
    by_cases same : row = column
    · subst same
      have hsum : ∑ k, (sub one E) row k * C0 k row = 1 := by
        have h := congrFun (congrFun C0right row) row
        simpa [matMul, one] using h
      have diagrow : 0 < matrix row row := diagonal_pos row
      calc
        matMul matrix inverse row row
            = ∑ k, matrix row k * (C0 k row / matrix row row) := by
              simp [matMul, inverse]
        _ = (1 / matrix row row) * ∑ k, matrix row k * C0 k row := by
              rw [Finset.mul_sum]; field_simp [diagrow]
        _ = (1 / matrix row row) *
              (matrix row row * ∑ k, (sub one E) row k * C0 k row) := by
              congr 1
              rw [Finset.mul_sum]
              apply Finset.sum_congr rfl
              intro k _
              have hmk : matrix row k = matrix row row * (sub one E) row k := by
                by_cases samek : row = k
                · subst samek
                  have eq : (sub one E) row row = 1 := by
                    change (if row = row then (1 : ℚ) else 0) -
                        ((if row = row then (1 : ℚ) else 0) -
                          matrix row row / matrix row row) = 1
                    simp only [if_pos (rfl : row = row), if_true]
                    field_simp [ne_of_gt (diagonal_pos row)]
                    ring
                  rw [eq]
                  ring
                · have hif1 : (if row = k then (1 : ℚ) else 0) = 0 := if_neg samek
                  have hif2 : (if k = row then (1 : ℚ) else 0) = 0 := if_neg (Ne.symm samek)
                  unfold sub one E
                  rw [hif1, hif2]
                  field_simp [diagrow]
                  ring
              rw [hmk]
              ring
        _ = (1 / matrix row row) * (matrix row row * 1) := by rw [hsum]
        _ = 1 := by field_simp [diagrow]
      have oneval : one row row = 1 := by simp [one]
      simpa [oneval] using this
    · have hsum : ∑ k, (sub one E) row k * C0 k column = 0 := by
        have h := congrFun (congrFun C0right row) column
        have oneval : one row column = 0 := by
          unfold one
          rw [if_neg (Ne.symm same)]
        simpa [matMul, oneval] using h
      have diagcol : 0 < matrix column column := diagonal_pos column
      calc
        matMul matrix inverse row column
            = ∑ k, matrix row k * (C0 k column / matrix column column) := by
              simp [matMul, inverse]
        _ = (1 / matrix column column) * ∑ k, matrix row k * C0 k column := by
              rw [Finset.mul_sum]; field_simp [diagcol]
        _ = (1 / matrix column column) *
              (matrix row row * ∑ k, (sub one E) row k * C0 k column) := by
              congr 1
              rw [Finset.mul_sum]
              apply Finset.sum_congr rfl
              intro k _
              have hmk : matrix row k = matrix row row * (sub one E) row k := by
                unfold E
                by_cases samek : row = k
                · subst samek
                  have eq : (sub one E) row row = 1 := by
                    change (if row = row then (1 : ℚ) else 0) -
                        ((if row = row then (1 : ℚ) else 0) -
                          matrix row row / matrix row row) = 1
                    simp only [if_pos (rfl : row = row), if_true]
                    field_simp [ne_of_gt (diagonal_pos row)]
                    ring
                  rw [eq]
                  ring
                · have hif1 : (if row = k then (1 : ℚ) else 0) = 0 := if_neg samek
                  have hif2 : (if k = row then (1 : ℚ) else 0) = 0 := if_neg (Ne.symm samek)
                  dsimp [sub, one, E]
                  rw [hif1, hif2]
                  field_simp [ne_of_gt (diagonal_pos row)]
                  ring
              rw [hmk]
              ring
        _ = (1 / matrix column column) * (matrix row row * 0) := by rw [hsum]
        _ = 0 := by ring
      have oneval : one row column = 0 := by
        unfold one
        rw [if_neg (Ne.symm same)]
      simpa [oneval] using this
  have left_inverse : matMul inverse matrix = one := by
    funext row column
    calc
      matMul inverse matrix row column
          = ∑ k, (C0 row k / matrix k k) * matrix k column := by
            simp [matMul, inverse]
      _ = ∑ k, C0 row k * (sub one E) k column := by
            apply Finset.sum_congr rfl
            intro k _
            have hmk : matrix k column = matrix k k * (sub one E) k column := by
              by_cases samek : k = column
              · subst samek
                have eq : (sub one E) k k = 1 := by
                  change (if k = k then (1 : ℚ) else 0) -
                      ((if k = k then (1 : ℚ) else 0) -
                        matrix k k / matrix k k) = 1
                  simp only [if_pos (rfl : k = k), if_true]
                  field_simp [ne_of_gt (diagonal_pos k)]
                  ring
                rw [eq]
                ring
              · have hif1 : (if k = column then (1 : ℚ) else 0) = 0 := if_neg samek
                have hif2 : (if column = k then (1 : ℚ) else 0) = 0 := if_neg (Ne.symm samek)
                dsimp [E, sub, one]
                rw [hif1, hif2]
                field_simp [ne_of_gt (diagonal_pos k)]
                ring
            rw [hmk]
            field_simp [ne_of_gt (diagonal_pos k)]
      _ = (matMul C0 (sub one E)) row column := by simp [matMul]
      _ = one row column := by
            have h := congrFun (congrFun C0left row) column
            simpa [matMul] using h
  exact ⟨inverse, right_inverse, left_inverse, inverse_nonneg⟩

end

/-- Diagonal matrix of a rational vector. -/
def diagonal {n : Nat} (vector : Vector n) : Matrix n :=
  fun row column => if row = column then vector row else 0

lemma matMul_diagonal {n : Nat} (matrix : Matrix n) (vector : Vector n) :
    matMul matrix (diagonal vector) =
      fun row column => matrix row column * vector column := by
  ext row column
  show (∑ index, matrix row index * (if index = column then vector index else 0)) =
    matrix row column * vector column
  rw [Finset.sum_eq_single column]
  · simp
  · intro other _ different
    simp [different]
  · intro absent
    exact absurd (Finset.mem_univ column) absent

lemma diagonal_matMul {n : Nat} (vector : Vector n) (matrix : Matrix n) :
    matMul (diagonal vector) matrix =
      fun row column => vector row * matrix row column := by
  ext row column
  show (∑ index, (if row = index then vector row else 0) * matrix index column) =
    vector row * matrix row column
  rw [Finset.sum_eq_single row]
  · simp
  · intro other _ different
    rw [if_neg (Ne.symm different), zero_mul]
  · intro absent
    exact absurd (Finset.mem_univ row) absent

lemma diagonal_mul_diagonal {n : Nat} (left right : Vector n) :
    matMul (diagonal left) (diagonal right) =
      diagonal (fun index => left index * right index) := by
  ext row column
  show (∑ index, (if row = index then left row else 0) *
      (if index = column then right index else 0)) =
    (if row = column then left row * right row else 0)
  rw [Finset.sum_eq_single row]
  · simp
  · intro other _ different
    rw [if_neg (Ne.symm different), zero_mul]
  · intro absent
    exact absurd (Finset.mem_univ row) absent

lemma matMul_assoc {n : Nat} (left middle right : Matrix n) :
    matMul (matMul left middle) right = matMul left (matMul middle right) := by
  ext row column
  calc (∑ index, (∑ other, left row other * middle other index) * right index column)
      = ∑ index, ∑ other,
          (left row other * middle other index) * right index column := by
        apply Finset.sum_congr rfl
        intro index _
        rw [Finset.sum_mul]
    _ = ∑ other, ∑ index,
          (left row other * middle other index) * right index column :=
        Finset.sum_comm
    _ = ∑ other,
          left row other * (∑ index, middle other index * right index column) := by
        apply Finset.sum_congr rfl
        intro other _
        rw [Finset.mul_sum]
        apply Finset.sum_congr rfl
        intro index _
        ring

lemma one_matMul {n : Nat} (matrix : Matrix n) : matMul one matrix = matrix := by
  ext row column
  show (∑ index, (if index = row then 1 else 0) * matrix index column) =
    matrix row column
  rw [Finset.sum_eq_single row]
  · simp
  · intro other _ different
    rw [if_neg different, zero_mul]
  · intro absent
    exact absurd (Finset.mem_univ row) absent

lemma matMul_one {n : Nat} (matrix : Matrix n) : matMul matrix one = matrix := by
  ext row column
  show (∑ index, matrix row index * (if column = index then 1 else 0)) =
    matrix row column
  rw [Finset.sum_eq_single column]
  · simp
  · intro other _ different
    rw [if_neg (Ne.symm different), mul_zero]
  · intro absent
    exact absurd (Finset.mem_univ column) absent

lemma diagonal_mul_reciprocal {n : Nat} (vector : Vector n)
    (nonzero : ∀ index, vector index ≠ 0) :
    matMul (diagonal vector) (diagonal (fun index => 1 / vector index)) = one := by
  rw [diagonal_mul_diagonal]
  have hfunction : (fun index => vector index * (1 / vector index)) =
      fun _ => (1 : ℚ) := by
    funext index
    exact mul_one_div_cancel (nonzero index)
  rw [hfunction]
  ext row column
  by_cases same : row = column
  · subst same
    simp [diagonal, one]
  · rw [
      show diagonal (fun _ => (1 : ℚ)) row column = 0 from by
        simp [diagonal, same],
      show one row column = 0 from by
        simp [one, Ne.symm same]]

/-- M-matrix criterion for a general positive vector: a Z-matrix with
`A u > 0` for some positive `u` is nonsingular with a nonnegative inverse. -/
theorem m_matrix_general {n : Nat} (matrix : Matrix (n + 1)) (vector : Vector (n + 1))
    (z_matrix : ∀ row column, row ≠ column → matrix row column ≤ 0)
    (positive_vector : ∀ index, 0 < vector index)
    (positive_image : ∀ row, 0 < matVec matrix vector row) :
    ∃ inverse : Matrix (n + 1),
      matMul matrix inverse = one ∧
      matMul inverse matrix = one ∧
      ∀ row column, 0 ≤ inverse row column := by
  have scaled_z : ∀ row column,
      row ≠ column → matMul matrix (diagonal vector) row column ≤ 0 := by
    intro row column different
    rw [matMul_diagonal]
    exact mul_nonpos_of_nonpos_of_nonneg (z_matrix row column different)
      (le_of_lt (positive_vector column))
  have scaled_positive : ∀ row,
      0 < matVec (matMul matrix (diagonal vector)) (fun _ => 1) row := by
    intro row
    have hvalue : matVec (matMul matrix (diagonal vector)) (fun _ => 1) row =
        matVec matrix vector row := by
      show (∑ column, matMul matrix (diagonal vector) row column * 1) =
        ∑ column, matrix row column * vector column
      apply Finset.sum_congr rfl
      intro column _
      rw [matMul_diagonal]
      ring
    rw [hvalue]
    exact positive_image row
  obtain ⟨scaled_inverse, scaled_right, scaled_left, scaled_nonneg⟩ :=
    m_matrix_normalized (matMul matrix (diagonal vector)) scaled_z scaled_positive
  have inverse_left : matMul scaled_inverse matrix =
      diagonal (fun index => 1 / vector index) := by
    have hstep : matMul (matMul scaled_inverse matrix) (diagonal vector) = one := by
      rw [matMul_assoc]
      exact scaled_left
    have hright := congrArg
      (fun value => matMul value (diagonal (fun index => 1 / vector index)))
      hstep
    rwa [matMul_assoc,
      diagonal_mul_reciprocal vector (fun index => ne_of_gt (positive_vector index)),
      matMul_one, one_matMul] at hright
  refine ⟨matMul (diagonal vector) scaled_inverse, ?_, ?_, ?_⟩
  · rw [← matMul_assoc]
    exact scaled_right
  · rw [matMul_assoc, inverse_left,
      diagonal_mul_reciprocal vector (fun index => ne_of_gt (positive_vector index))]
  · intro row column
    rw [diagonal_matMul]
    exact mul_nonneg (le_of_lt (positive_vector row)) (scaled_nonneg row column)

/-- Interval matrix as a finite family of interval entries. -/
abbrev IMatrix (n : Nat) := Fin n → Fin n → Interval

/-- A point matrix is a member of an interval matrix. -/
def Member {n : Nat} (matrix : IMatrix n) (point : Matrix n) : Prop :=
  ∀ row column, (matrix row column).lower ≤ point row column ∧
    point row column ≤ (matrix row column).upper

/-- Entrywise lower boundary of an interval matrix. -/
def lowerBoundary {n : Nat} (matrix : IMatrix n) : Matrix n :=
  fun row column => (matrix row column).lower

/-- Entrywise upper boundary of an interval matrix. -/
def upperBoundary {n : Nat} (matrix : IMatrix n) : Matrix n :=
  fun row column => (matrix row column).upper

/-- Fan Tzu's M-matrix criterion as the in-boundary predicate: a Z-matrix
with a positive vector whose image is positive. -/
def IsMMatrix {n : Nat} (matrix : Matrix n) : Prop :=
  (∀ row column, row ≠ column → matrix row column ≤ 0) ∧
    ∃ vector : Vector n,
      (∀ index, 0 < vector index) ∧
      ∀ row, 0 < matVec matrix vector row

lemma IsMMatrix.nonsingular_inverse_nonnegative {n : Nat}
    {matrix : Matrix (n + 1)} (criterion : IsMMatrix matrix) :
    ∃ inverse : Matrix (n + 1),
      matMul matrix inverse = one ∧
      matMul inverse matrix = one ∧
      ∀ row column, 0 ≤ inverse row column := by
  obtain ⟨z_matrix, vector, positive, image⟩ := criterion
  exact m_matrix_general matrix vector z_matrix positive image

/-- Entrywise monotone matrix-vector product for a nonnegative vector. -/
lemma matVec_monotone {n : Nat} {inner outer : Matrix n} {vector : Vector n}
    (entries : ∀ row column, inner row column ≤ outer row column)
    (nonnegative : ∀ index, 0 ≤ vector index) :
    ∀ row, matVec inner vector row ≤ matVec outer vector row := by
  intro row
  show (∑ column, inner row column * vector column) ≤
    ∑ column, outer row column * vector column
  exact Finset.sum_le_sum (fun column _ =>
    mul_le_mul_of_nonneg_right (entries row column) (nonnegative column))

/-- Theorem 2.8.2, criterion part: an interval matrix is an M-matrix
(every member satisfies Fan Tzu's criterion) if and only if both boundary
matrices are M-matrices. -/
theorem interval_m_matrix_criterion {n : Nat} (matrix : IMatrix (n + 1))
    (proper : ∀ row column, (matrix row column).IsProper) :
    (∀ point, Member matrix point → IsMMatrix point) ↔
      IsMMatrix (lowerBoundary matrix) ∧ IsMMatrix (upperBoundary matrix) := by
  constructor
  · intro all_members
    exact ⟨
      all_members _ (fun row column => ⟨le_rfl, proper row column⟩),
      all_members _ (fun row column => ⟨proper row column, le_rfl⟩),
    ⟩
  · rintro ⟨lower_criterion, upper_criterion⟩
    intro point member
    obtain ⟨lower_z, vector, positive, image⟩ := lower_criterion
    refine ⟨?_, vector, positive, ?_⟩
    · intro row column different
      exact le_trans (member row column).2
        (upper_criterion.1 row column different)
    · intro row
      exact lt_of_lt_of_le (image row)
        (matVec_monotone (fun row column => (member row column).1)
          (fun index => le_of_lt (positive index)) row)

/-- Left monotonicity of the matrix product by a nonnegative factor. -/
lemma matMul_le_matMul_left {n : Nat} (left : Matrix n) {inner outer : Matrix n}
    (nonnegative : ∀ row column, 0 ≤ left row column)
    (entrywise : ∀ row column, inner row column ≤ outer row column) :
    ∀ row column, matMul left inner row column ≤ matMul left outer row column := by
  intro row column
  show (∑ index, left row index * inner index column) ≤
    ∑ index, left row index * outer index column
  exact Finset.sum_le_sum (fun index _ =>
    mul_le_mul_of_nonneg_left (entrywise index column) (nonnegative row index))

/-- Right monotonicity of the matrix product by a nonnegative factor. -/
lemma matMul_le_matMul_right {n : Nat} {inner outer : Matrix n} (right : Matrix n)
    (entrywise : ∀ row column, inner row column ≤ outer row column)
    (nonnegative : ∀ row column, 0 ≤ right row column) :
    ∀ row column, matMul inner right row column ≤ matMul outer right row column := by
  intro row column
  show (∑ index, inner row index * right index column) ≤
    ∑ index, outer row index * right index column
  exact Finset.sum_le_sum (fun index _ =>
    mul_le_mul_of_nonneg_right (entrywise row index) (nonnegative index column))

/-- A right inverse equals a left inverse of the same matrix. -/
lemma right_inverse_eq_left_inverse {n : Nat} {matrix left right : Matrix n}
    (left_inverse : matMul left matrix = one)
    (right_inverse : matMul matrix right = one) :
    right = left := by
  calc right = matMul one right := (one_matMul right).symm
    _ = matMul (matMul left matrix) right := by rw [left_inverse]
    _ = matMul left (matMul matrix right) := matMul_assoc left matrix right
    _ = matMul left one := by rw [right_inverse]
    _ = left := matMul_one left

/-- Inverses of M-matrices are antitone with respect to entrywise order. -/
lemma inverse_antitone {n : Nat} {inner outer : Matrix (n + 1)}
    (inner_criterion : IsMMatrix inner) (outer_criterion : IsMMatrix outer)
    (entrywise : ∀ row column, inner row column ≤ outer row column)
    {inner_inverse outer_inverse : Matrix (n + 1)}
    (inner_right : matMul inner inner_inverse = one)
    (inner_left : matMul inner_inverse inner = one)
    (outer_right : matMul outer outer_inverse = one)
    (outer_left : matMul outer_inverse outer = one) :
    ∀ row column, outer_inverse row column ≤ inner_inverse row column := by
  obtain ⟨inner_canonical, canonical_inner_right, canonical_inner_left,
    inner_nonnegative⟩ :=
    IsMMatrix.nonsingular_inverse_nonnegative inner_criterion
  obtain ⟨outer_canonical, canonical_outer_right, canonical_outer_left,
    outer_nonnegative⟩ :=
    IsMMatrix.nonsingular_inverse_nonnegative outer_criterion
  have inner_eq : inner_inverse = inner_canonical :=
    right_inverse_eq_left_inverse canonical_inner_left inner_right
  have outer_eq : outer_inverse = outer_canonical :=
    right_inverse_eq_left_inverse canonical_outer_left outer_right
  rw [inner_eq, outer_eq]
  have hineq : ∀ row column,
      one row column ≤ matMul outer inner_canonical row column := by
    have h := matMul_le_matMul_right inner_canonical entrywise inner_nonnegative
    intro row column
    rw [← canonical_inner_right]
    exact h row column
  have hstep := matMul_le_matMul_left outer_canonical outer_nonnegative hineq
  intro row column
  have := hstep row column
  rwa [matMul_one, ← matMul_assoc, canonical_outer_left, one_matMul] at this

/-- Theorem 2.8.2, inverse hull: for an interval matrix whose boundary
matrices are M-matrices, the inverse of every member lies in the interval
matrix with bounds `upperBoundary⁻¹ <= A⁻¹ <= lowerBoundary⁻¹`. -/
theorem interval_inverse_hull {n : Nat} (matrix : IMatrix (n + 1))
    (proper : ∀ row column, (matrix row column).IsProper)
    (lower_criterion : IsMMatrix (lowerBoundary matrix))
    (upper_criterion : IsMMatrix (upperBoundary matrix)) :
    ∃ lower_inverse upper_inverse : Matrix (n + 1),
      matMul (lowerBoundary matrix) lower_inverse = one ∧
      matMul lower_inverse (lowerBoundary matrix) = one ∧
      (∀ row column, 0 ≤ lower_inverse row column) ∧
      matMul (upperBoundary matrix) upper_inverse = one ∧
      matMul upper_inverse (upperBoundary matrix) = one ∧
      (∀ row column, 0 ≤ upper_inverse row column) ∧
      ∀ point, Member matrix point → ∀ inverse,
        matMul point inverse = one →
        ∀ row column,
          upper_inverse row column ≤ inverse row column ∧
            inverse row column ≤ lower_inverse row column := by
  obtain ⟨lower_inverse, lower_right, lower_left, lower_nonnegative⟩ :=
    IsMMatrix.nonsingular_inverse_nonnegative lower_criterion
  obtain ⟨upper_inverse, upper_right, upper_left, upper_nonnegative⟩ :=
    IsMMatrix.nonsingular_inverse_nonnegative upper_criterion
  refine ⟨lower_inverse, upper_inverse, lower_right, lower_left,
    lower_nonnegative, upper_right, upper_left, upper_nonnegative, ?_⟩
  intro point member inverse inverse_right
  have point_criterion : IsMMatrix point :=
    (interval_m_matrix_criterion matrix proper).mpr
      ⟨lower_criterion, upper_criterion⟩ point member
  obtain ⟨point_inverse, point_right, point_left, point_nonnegative⟩ :=
    IsMMatrix.nonsingular_inverse_nonnegative point_criterion
  have inverse_eq : inverse = point_inverse :=
    right_inverse_eq_left_inverse point_left inverse_right
  rw [inverse_eq]
  intro row column
  constructor
  · exact inverse_antitone point_criterion upper_criterion
      (fun row column => (member row column).2)
      point_right point_left upper_right upper_left row column
  · exact inverse_antitone lower_criterion point_criterion
      (fun row column => (member row column).1)
      lower_right lower_left point_right point_left row column

end MMatrix

end IntvalpyKernel
