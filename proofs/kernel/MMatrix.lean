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

end MMatrix

end IntvalpyKernel
