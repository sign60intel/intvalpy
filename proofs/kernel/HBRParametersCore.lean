import kernel.NeumannRegularity
import kernel.MMatrix
import kernel.HMatrix
import kernel.CenteredFormCore

/-!
Book theorem 7.7.1 (Hansen–Bliek–Rohn estimate).  For an H-matrix `A` and a
right-hand side `b` the theorem uses

`u = <A>^{-1} |b|`, `d = diag(<A>^{-1})`,
`alpha_i = <a_ii> - 1/d_i`, `beta_i = u_i/d_i - |b_i|`

and encloses the solution set in
`x_i = (b_i + beta_i [-1,1]) / (a_ii + alpha_i [-1,1])`.

The proof needs the Schur-complement formula for each component, principal
submatrices of H-matrices and the interval enclosure of the quotient.  This
file machine-checks the parametric core over the comparison matrix `H = <A>`
of an M-matrix with an explicit nonnegative right inverse `Hinv`:

* `1 <= H_ii * Hinv_ii`, hence `0 < Hinv_ii` and `0 < H_ii`;
* `alpha_i = H_ii - 1/Hinv_ii` satisfies `0 <= alpha_i <= H_ii`;
* `beta_i = u_i/Hinv_ii - |b_i|` with `u = Hinv |b|` satisfies `0 <= beta_i`;
* the denominator margin `H_ii - alpha_i = 1/Hinv_ii` is positive, so the
  denominator interval `H_ii + alpha_i [-1,1]` of (7.52) excludes zero.

The enclosure statement itself, the optimality for a diagonal midpoint, the
Schur-complement identities and compiled execution are not claimed.
-/

namespace IntvalpyKernel

namespace HBRParametersCore

open BigOperators
open _root_.IntvalpyKernel.NeumannRegularity
open _root_.IntvalpyKernel.NeumannRegularity.Inverse
open _root_.IntvalpyKernel.MMatrix
open _root_.IntvalpyKernel.HMatrix
open _root_.IntvalpyKernel.CenteredFormCore
open _root_.IntvalpyKernel.IntervalNormCore (mag)

set_option maxHeartbeats 800000

/-- Entrywise absolute value of a rational vector. -/
def absVector {n : Nat} (vector : Vector n) : Vector n :=
  fun index => |vector index|

/-- The correction `alpha_i` of (7.51). -/
def alpha {n : Nat} (comparison inverse : Matrix (n + 1))
    (index : Fin (n + 1)) : ℚ :=
  comparison index index - 1 / inverse index index

/-- The correction `beta_i` of (7.51), with `u = Hinv |b|`. -/
def beta {n : Nat} (inverse : Matrix (n + 1)) (rhs : Vector (n + 1))
    (index : Fin (n + 1)) : ℚ :=
  matVec inverse (absVector rhs) index / inverse index index - |rhs index|

/-- Theorem 7.7.1, parametric core: for an M-matrix comparison matrix with an
explicit nonnegative right inverse the HBR corrections are nonnegative and the
denominator interval is zero-free. -/
theorem hbr_parameters {n : Nat} (comparison inverse : Matrix (n + 1))
    (rhs : Vector (n + 1))
    (right_inverse : matMul comparison inverse = one)
    (inverse_nonneg : ∀ row column, 0 ≤ inverse row column)
    (off_diagonal_nonpos : ∀ row column, row ≠ column → comparison row column ≤ 0) :
    ∀ index,
      0 < inverse index index ∧
      0 < comparison index index ∧
      0 ≤ alpha comparison inverse index ∧
      alpha comparison inverse index ≤ comparison index index ∧
      0 ≤ beta inverse rhs index ∧
      0 < comparison index index - alpha comparison inverse index := by
  have hdiagonal : ∀ index, 1 ≤ comparison index index * inverse index index := by
    intro index
    have hentry : (∑ column, comparison index column * inverse column index) = 1 := by
      have := congrFun (congrFun right_inverse index) index
      simpa [matMul, one] using this
    have hterm : ∀ column,
        comparison index column * inverse column index ≤
          if column = index then comparison index index * inverse index index else 0 := by
      intro column
      by_cases same : column = index
      · subst same
        simp
      · rw [if_neg same]
        exact mul_nonpos_of_nonpos_of_nonneg
          (off_diagonal_nonpos index column (fun h => same h.symm))
          (inverse_nonneg column index)
    have hsum : (∑ column, comparison index column * inverse column index) ≤
        ∑ column, (if column = index then
          comparison index index * inverse index index else 0) :=
      Finset.sum_le_sum (fun column _ => hterm column)
    rw [hentry] at hsum
    have hcollapse : (∑ column, if column = index then
          comparison index index * inverse index index else 0) =
        comparison index index * inverse index index := by
      rw [Finset.sum_ite_eq' Finset.univ index
        (fun _ => comparison index index * inverse index index)]
      simp
    linarith [hsum, hcollapse]
  intro index
  have hdiag := hdiagonal index
  have hinverse : 0 < inverse index index := by
    rcases lt_or_eq_of_le (inverse_nonneg index index) with hlt | heq
    · exact hlt
    · exfalso
      rw [← heq, mul_zero] at hdiag
      linarith
  have hcomparison : 0 < comparison index index := by
    by_contra hnot
    push Not at hnot
    have hnonpos : comparison index index * inverse index index ≤ 0 :=
      mul_nonpos_of_nonpos_of_nonneg hnot (inverse_nonneg index index)
    linarith
  have hreciprocal : 1 / inverse index index ≤ comparison index index := by
    rw [div_le_iff₀ hinverse]
    linarith
  have halpha : alpha comparison inverse index =
      comparison index index - 1 / inverse index index := rfl
  have hupper : (∑ column, inverse index column * |rhs column|) ≥
      inverse index index * |rhs index| := by
    have hterm : ∀ column, (if column = index then
          inverse index index * |rhs index| else 0) ≤
        inverse index column * |rhs column| := by
      intro column
      by_cases same : column = index
      · subst same
        simp
      · rw [if_neg same]
        exact mul_nonneg (inverse_nonneg index column) (abs_nonneg _)
    have hsum : (∑ column, (if column = index then
          inverse index index * |rhs index| else 0)) ≤
        ∑ column, inverse index column * |rhs column| :=
      Finset.sum_le_sum (fun column _ => hterm column)
    have hcollapse : (∑ column, if column = index then
          inverse index index * |rhs index| else 0) =
        inverse index index * |rhs index| := by
      rw [Finset.sum_ite_eq' Finset.univ index
        (fun _ => inverse index index * |rhs index|)]
      simp
    linarith [hsum, hcollapse]
  have hbeta : 0 ≤ beta inverse rhs index := by
    have hdiv : inverse index index * |rhs index| / inverse index index =
        |rhs index| :=
      mul_div_cancel_left₀ _ (ne_of_gt hinverse)
    have hmono : |rhs index| ≤
        matVec inverse (absVector rhs) index / inverse index index := by
      rw [← hdiv]
      exact div_le_div_of_nonneg_right hupper (le_of_lt hinverse)
    show 0 ≤ matVec inverse (absVector rhs) index /
        inverse index index - |rhs index|
    linarith
  refine ⟨hinverse, hcomparison, ?_, ?_, hbeta, ?_⟩
  · rw [halpha]
    linarith
  · rw [halpha]
    linarith [show 0 ≤ 1 / inverse index index from div_nonneg zero_le_one (le_of_lt hinverse)]
  · rw [halpha]
    rw [show comparison index index -
        (comparison index index - 1 / inverse index index) =
        1 / inverse index index by ring]
    exact div_pos zero_lt_one hinverse

lemma matVec_matMul_univ {n : Nat} (left right : Matrix n)
    (vector : Vector n) :
    matVec left (matVec right vector) = matVec (matMul left right) vector := by
  funext row
  simp only [matVec, matMul]
  simp only [Finset.mul_sum]
  rw [Finset.sum_comm]
  simp only [Finset.sum_mul]
  apply Finset.sum_congr rfl
  intro column _
  apply Finset.sum_congr rfl
  intro inner _
  ring

lemma matVec_one_univ {n : Nat} (vector : Vector n) :
    matVec one vector = vector := by
  funext row
  simp only [matVec, one, ite_mul, one_mul, zero_mul]
  rw [Finset.sum_ite_eq']
  simp

/-- Proposition 7.7.1: the component Schur identity.  If `matrix * solution = rhs`
and the principal submatrix obtained by deleting row and column `index` has a
two-sided inverse `submatrix_inverse`, then the `index`-th component satisfies
`(q - r B⁻¹ c) x_index = rhs_index - r B⁻¹ rhs_≠index`. -/
theorem component_schur {n : Nat} (matrix : Matrix (n + 1))
    (submatrix_inverse : Matrix n) (rhs solution : Vector (n + 1))
    (index : Fin (n + 1))
    (solves : matVec matrix solution = rhs)
    (_sub_right :
      matMul (fun row column => matrix (index.succAbove row)
        (index.succAbove column)) submatrix_inverse = one)
    (sub_left :
      matMul submatrix_inverse (fun row column => matrix (index.succAbove row)
        (index.succAbove column)) = one) :
    (matrix index index
        - ∑ row, ∑ column,
            matrix index (index.succAbove row) * submatrix_inverse row column *
              matrix (index.succAbove column) index)
        * solution index
      = rhs index
        - ∑ row, ∑ column,
            matrix index (index.succAbove row) * submatrix_inverse row column *
              rhs (index.succAbove column) := by
  let B : Matrix n := fun row column =>
    matrix (index.succAbove row) (index.succAbove column)
  let y : Vector n := fun row => solution (index.succAbove row)
  have row_equation : ∀ row,
      matVec B y row =
        rhs (index.succAbove row) -
          matrix (index.succAbove row) index * solution index := by
    intro row
    have h := congrFun solves (index.succAbove row)
    simp only [matVec] at h
    rw [Fin.sum_univ_succAbove
      (fun j => matrix (index.succAbove row) j * solution j) index] at h
    simp only [B, y, matVec]
    linarith [h]
  have y_equation :
      y = matVec submatrix_inverse
        (fun row => rhs (index.succAbove row) -
          matrix (index.succAbove row) index * solution index) := by
    have h : matVec B y = fun row =>
        rhs (index.succAbove row) -
          matrix (index.succAbove row) index * solution index :=
      funext row_equation
    have := congrArg (matVec submatrix_inverse) h
    rw [matVec_matMul_univ, sub_left, matVec_one_univ] at this
    exact this
  have main_row := congrFun solves index
  simp only [matVec] at main_row
  rw [Fin.sum_univ_succAbove (fun j => matrix index j * solution j) index] at main_row
  have sum_substitution :
      (∑ row, matrix index (index.succAbove row) * solution (index.succAbove row))
        = ∑ row, matrix index (index.succAbove row) *
            (∑ column, submatrix_inverse row column *
              (rhs (index.succAbove column) -
                matrix (index.succAbove column) index * solution index)) := by
    apply Finset.sum_congr rfl
    intro row _
    rw [show solution (index.succAbove row) = y row from rfl, y_equation]
    simp [matVec]
  rw [sum_substitution] at main_row
  have expansion :
      (∑ row, matrix index (index.succAbove row) *
          (∑ column, submatrix_inverse row column *
            (rhs (index.succAbove column) -
              matrix (index.succAbove column) index * solution index)))
        = (∑ row, ∑ column,
            matrix index (index.succAbove row) * submatrix_inverse row column *
              rhs (index.succAbove column))
          - (∑ row, ∑ column,
            matrix index (index.succAbove row) * submatrix_inverse row column *
              matrix (index.succAbove column) index) * solution index := by
    have split_sum :
        (∑ row, matrix index (index.succAbove row) *
            (∑ column, submatrix_inverse row column *
              (rhs (index.succAbove column) -
                matrix (index.succAbove column) index * solution index)))
          = (∑ row, matrix index (index.succAbove row) *
              (∑ column, submatrix_inverse row column * rhs (index.succAbove column)))
            - (∑ row, matrix index (index.succAbove row) *
              (∑ column, submatrix_inverse row column *
                (matrix (index.succAbove column) index * solution index))) := by
      rw [← Finset.sum_sub_distrib]
      apply Finset.sum_congr rfl
      intro row _
      have inner :
          (∑ column, submatrix_inverse row column *
              (rhs (index.succAbove column) -
                matrix (index.succAbove column) index * solution index))
            = (∑ column, submatrix_inverse row column * rhs (index.succAbove column))
              - (∑ column, submatrix_inverse row column *
                (matrix (index.succAbove column) index * solution index)) := by
        rw [← Finset.sum_sub_distrib]
        apply Finset.sum_congr rfl
        intro column _
        ring
      rw [inner, mul_sub]
    have rhs_part :
        (∑ row, matrix index (index.succAbove row) *
            (∑ column, submatrix_inverse row column * rhs (index.succAbove column)))
          = ∑ row, ∑ column,
              matrix index (index.succAbove row) * submatrix_inverse row column *
                rhs (index.succAbove column) := by
      apply Finset.sum_congr rfl
      intro row _
      rw [Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro column _
      ring
    have matrix_part :
        (∑ row, matrix index (index.succAbove row) *
            (∑ column, submatrix_inverse row column *
              (matrix (index.succAbove column) index * solution index)))
          = (∑ row, ∑ column,
              matrix index (index.succAbove row) * submatrix_inverse row column *
                matrix (index.succAbove column) index) * solution index := by
      rw [Finset.sum_mul]
      apply Finset.sum_congr rfl
      intro row _
      rw [Finset.mul_sum]
      simp only [Finset.sum_mul]
      apply Finset.sum_congr rfl
      intro column _
      ring
    rw [split_sum, rhs_part, matrix_part]
  rw [expansion] at main_row
  linarith [main_row]

/-- Proposition 7.7.2: a principal submatrix of an M-matrix is an M-matrix. -/
theorem principal_m_matrix {n : Nat} (matrix : Matrix (n + 1))
    (index : Fin (n + 1)) (criterion : IsMMatrix matrix) :
    IsMMatrix (fun row column =>
      matrix (index.succAbove row) (index.succAbove column)) := by
  obtain ⟨z_matrix, witness, witness_positive, image_positive⟩ := criterion
  refine ⟨?_, fun row => witness (index.succAbove row), ?_, ?_⟩
  · intro row column different
    exact z_matrix _ _ (fun equal =>
      different (Fin.succAbove_right_injective equal))
  · intro row
    exact witness_positive _
  · intro row
    have h := image_positive (index.succAbove row)
    simp only [matVec] at h
    rw [Fin.sum_univ_succAbove
      (fun j => matrix (index.succAbove row) j * witness j) index] at h
    have off_diagonal : matrix (index.succAbove row) index ≤ 0 :=
      z_matrix _ _ (Fin.succAbove_ne index row)
    have product_nonpositive :
        matrix (index.succAbove row) index * witness index ≤ 0 :=
      mul_nonpos_of_nonpos_of_nonneg off_diagonal
        (le_of_lt (witness_positive index))
    show 0 < ∑ column, matrix (index.succAbove row) (index.succAbove column) *
      witness (index.succAbove column)
    linarith [h]

/-- Principal submatrix with row and column `index` removed. -/
def principal {n : Nat} (matrix : Matrix (n + 1)) (index : Fin (n + 1)) :
    Matrix n :=
  fun row column => matrix (index.succAbove row) (index.succAbove column)

lemma comparisonMatrix_principal {m : Nat} (matrix : Matrix (m + 2))
    (index : Fin (m + 2)) :
    comparisonMatrix (principal matrix index) =
      principal (comparisonMatrix matrix) index := by
  funext row column
  by_cases same : row = column
  · subst same
    simp [comparisonMatrix, principal]
  · have different : index.succAbove row ≠ index.succAbove column :=
      fun equal => same (Fin.succAbove_right_injective equal)
    simp [comparisonMatrix, principal, same, different]

/-- The Schur complement of the comparison matrix is the reciprocal of the
diagonal entry of its inverse: `H_ii - 1/Hinv_ii = r B⁻¹ c`. -/
theorem alpha_schur_identity {n : Nat} (comparison inverse : Matrix (n + 2))
    (submatrix_inverse : Matrix (n + 1)) (index : Fin (n + 2))
    (right_inverse : matMul comparison inverse = one)
    (sub_right : matMul (principal comparison index) submatrix_inverse = one)
    (sub_left : matMul submatrix_inverse (principal comparison index) = one) :
    comparison index index - 1 / inverse index index
      = ∑ row, ∑ column,
          comparison index (index.succAbove row) * submatrix_inverse row column *
            comparison (index.succAbove column) index := by
  have column_eq :
      matVec comparison (fun j => inverse j index) =
        fun j => if j = index then (1 : ℚ) else 0 := by
    funext row
    have h := congrFun (congrFun right_inverse row) index
    simp only [matMul, one] at h
    simpa [matVec, eq_comm] using h
  have solves := component_schur comparison submatrix_inverse
    (fun j => if j = index then (1 : ℚ) else 0)
    (fun j => inverse j index) index column_eq sub_right sub_left
  simp only [if_true, Fin.succAbove_ne, if_false, mul_zero, Finset.sum_const_zero,
    sub_zero] at solves
  have nonzero : inverse index index ≠ 0 := by
    intro zero
    rw [zero, mul_zero] at solves
    exact zero_ne_one solves
  have reciprocal : comparison index index -
      ∑ row, ∑ column,
        comparison index (index.succAbove row) * submatrix_inverse row column *
          comparison (index.succAbove column) index = 1 / inverse index index := by
    rw [eq_div_iff nonzero]
    exact solves
  linarith

/-- The HBR correction `beta_i = u_i/d_i - b_i` with `u = Hinv b` is the
negated Schur correction `- r B⁻¹ b`. -/
theorem beta_schur_identity {n : Nat} (comparison inverse : Matrix (n + 2))
    (submatrix_inverse : Matrix (n + 1)) (rhs : Vector (n + 2))
    (index : Fin (n + 2))
    (right_inverse : matMul comparison inverse = one)
    (sub_right : matMul (principal comparison index) submatrix_inverse = one)
    (sub_left : matMul submatrix_inverse (principal comparison index) = one) :
    matVec inverse rhs index / inverse index index - rhs index
      = -∑ row, ∑ column,
          comparison index (index.succAbove row) * submatrix_inverse row column *
            rhs (index.succAbove column) := by
  have solves := component_schur comparison submatrix_inverse rhs
    (matVec inverse rhs) index
    (by
      funext row
      have h := congrFun (matVec_matMul_univ comparison inverse rhs) row
      rw [right_inverse, matVec_one_univ] at h
      exact h)
    sub_right sub_left
  have qk : comparison index index -
      ∑ row, ∑ column,
        comparison index (index.succAbove row) * submatrix_inverse row column *
          comparison (index.succAbove column) index = 1 / inverse index index := by
    have := alpha_schur_identity comparison inverse submatrix_inverse index
      right_inverse sub_right sub_left
    linarith
  rw [qk] at solves
  have product : (1 / inverse index index) * matVec inverse rhs index =
      matVec inverse rhs index / inverse index index := by
    rw [div_eq_mul_inv]
    ring
  rw [product] at solves
  linarith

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

/-- For a Z-matrix with positive diagonal the comparison matrix is itself. -/
lemma comparisonMatrix_eq_self {m : Nat} (matrix : Matrix (m + 1))
    (z_matrix : ∀ row column, row ≠ column → matrix row column ≤ 0)
    (diagonal_positive : ∀ row, 0 < matrix row row) :
    comparisonMatrix matrix = matrix := by
  funext row column
  unfold comparisonMatrix
  by_cases same : row = column
  · subst same
    rw [ite_eq_left rfl, abs_of_pos (diagonal_positive row)]
  · rw [ite_eq_right same, abs_of_nonpos (z_matrix row column same)]
    ring

/-- For two M-matrices `inner ≤ outer` the inverses are ordered the other way. -/
lemma m_matrix_inverse_antitone {m : Nat} {outer inner : Matrix (m + 1)}
    {outer_inverse inner_inverse : Matrix (m + 1)}
    (outer_right : matMul outer outer_inverse = one)
    (inner_left : matMul inner_inverse inner = one)
    (entry_le : ∀ row column, inner row column ≤ outer row column)
    (outer_inverse_nonnegative : ∀ row column, 0 ≤ outer_inverse row column)
    (inner_inverse_nonnegative : ∀ row column, 0 ≤ inner_inverse row column) :
    ∀ row column, outer_inverse row column ≤ inner_inverse row column := by
  have difference_nonnegative : ∀ row column,
      0 ≤ matMul (matMul inner_inverse (sub outer inner)) outer_inverse row column :=
    matMul_nonnegative
      (matMul_nonnegative inner_inverse_nonnegative
        (fun row column => sub_nonneg.mpr (entry_le row column)))
      outer_inverse_nonnegative
  have identity :
      matMul (matMul inner_inverse (sub outer inner)) outer_inverse =
        sub inner_inverse outer_inverse := by
    ext row column
    simp only [matMul, sub]
    have term : ∀ k,
        (∑ l, inner_inverse row l * (outer l k - inner l k)) *
            outer_inverse k column
          = (∑ l, inner_inverse row l * outer l k) * outer_inverse k column
            - (∑ l, inner_inverse row l * inner l k) *
              outer_inverse k column := by
      intro k
      have split :
          (∑ l, inner_inverse row l * (outer l k - inner l k))
            = (∑ l, inner_inverse row l * outer l k)
              - ∑ l, inner_inverse row l * inner l k := by
        rw [← Finset.sum_sub_distrib]
        apply Finset.sum_congr rfl
        intro l _
        ring
      rw [split, sub_mul]
    simp only [term, Finset.sum_sub_distrib]
    have first :
        (∑ k, (∑ l, inner_inverse row l * outer l k) *
            outer_inverse k column) = inner_inverse row column := by
      have expand : ∀ k,
          (∑ l, inner_inverse row l * outer l k) * outer_inverse k column
            = ∑ l, inner_inverse row l * (outer l k * outer_inverse k column) := by
        intro k
        rw [Finset.sum_mul]
        apply Finset.sum_congr rfl
        intro l _
        ring
      simp only [expand]
      rw [Finset.sum_comm]
      have factor : ∀ l,
          (∑ k, inner_inverse row l * (outer l k * outer_inverse k column))
            = inner_inverse row l * ∑ k, outer l k * outer_inverse k column := by
        intro l
        rw [Finset.mul_sum]
      simp only [factor]
      have inner : ∀ l,
          (∑ k, outer l k * outer_inverse k column) =
            if l = column then 1 else 0 := by
        intro l
        show matMul outer outer_inverse l column = _
        rw [outer_right]
        simp [one, eq_comm]
      simp only [inner, mul_ite, mul_one, mul_zero]
      rw [Finset.sum_ite_eq', if_pos (Finset.mem_univ column)]
    have second :
        (∑ k, (∑ l, inner_inverse row l * inner l k) *
            outer_inverse k column) = outer_inverse row column := by
      have inner : ∀ k,
          (∑ l, inner_inverse row l * inner l k) = if k = row then 1 else 0 := by
        intro k
        have h : (∑ l, inner_inverse row l * inner l k) =
            matMul inner_inverse inner row k := rfl
        rw [h, inner_left]
        simp [one]
      simp only [inner, ite_mul, one_mul, zero_mul]
      rw [Finset.sum_ite_eq', if_pos (Finset.mem_univ row)]
    rw [first, second]
  intro row column
  have := difference_nonnegative row column
  rw [identity] at this
  exact sub_nonneg.mp this

/-- Entrywise inverse bound for a principal submatrix of a member of an
interval H-matrix. -/
theorem member_submatrix_inverse_bound {n : Nat}
    (point : Matrix (n + 2)) (comparison : Matrix (n + 2))
    (comparison_criterion : IsMMatrix comparison)
    (index : Fin (n + 2))
    {point_inverse comparison_inverse : Matrix (n + 1)}
    (point_inverse_right : matMul (principal point index) point_inverse = one)
    (point_inverse_left : matMul point_inverse (principal point index) = one)
    (comparison_right : matMul (principal comparison index) comparison_inverse = one)
    (comparison_left : matMul comparison_inverse (principal comparison index) = one)
    (domination : ∀ row column,
      comparison row column ≤ comparisonMatrix point row column) :
    ∀ row column, |point_inverse row column| ≤ comparison_inverse row column := by
  have principal_criterion : IsMMatrix (principal comparison index) :=
    principal_m_matrix comparison index comparison_criterion
  have principal_criterion_copy := principal_criterion
  obtain ⟨_, witness, witness_positive, witness_image⟩ := principal_criterion
  have point_comparison_criterion :
      IsMMatrix (comparisonMatrix (principal point index)) := by
    refine ⟨comparisonMatrix_z _, witness, witness_positive, ?_⟩
    intro row
    apply lt_of_lt_of_le (witness_image row)
    apply matVec_monotone
    · intro column _
      rw [comparisonMatrix_principal]
      exact domination _ _
    · intro column
      exact le_of_lt (witness_positive column)
  obtain ⟨point_comparison_inverse, point_comparison_right,
    point_comparison_left, point_comparison_nonnegative⟩ :=
    point_comparison_criterion.nonsingular_inverse_nonnegative
  have comparison_nonnegative :
      ∀ row column, 0 ≤ comparison_inverse row column := by
    have := principal_criterion_copy.nonsingular_inverse_nonnegative
    obtain ⟨canonical, _, canonical_left, canonical_nonnegative⟩ := this
    have equal : comparison_inverse = canonical :=
      right_inverse_eq_left_inverse canonical_left comparison_right
    rw [equal]
    exact canonical_nonnegative
  have ordered : ∀ row column,
      point_comparison_inverse row column ≤ comparison_inverse row column :=
    m_matrix_inverse_antitone point_comparison_right comparison_left
      (fun row column => by
        rw [comparisonMatrix_principal]
        exact domination _ _)
      point_comparison_nonnegative comparison_nonnegative
  have point_comparison_image :
      ∀ row, 0 < matVec (comparisonMatrix (principal point index)) witness row := by
    intro row
    apply lt_of_lt_of_le (witness_image row)
    apply matVec_monotone
    · intro column _
      rw [comparisonMatrix_principal]
      exact domination _ _
    · intro column
      exact le_of_lt (witness_positive column)
  have entrywise := h_matrix_inverse_entrywise_bound (principal point index)
    witness witness_positive point_comparison_image
    point_inverse_right point_comparison_right point_comparison_left
  intro row column
  exact le_trans (entrywise row column) (ordered row column)

/-- The HBR parameter `alpha` dominates the elimination correction. -/
theorem alpha_correction_bound {n : Nat}
    (comparison : Matrix (n + 2)) (comparison_inverse : Matrix (n + 2))
    (comparison_criterion : IsMMatrix comparison)
    (point : Matrix (n + 2)) (point_inverse : Matrix (n + 1))
    (index : Fin (n + 2)) (submatrix_inverse : Matrix (n + 1))
    (comparison_right : matMul comparison comparison_inverse = one)
    (sub_right : matMul (principal comparison index) submatrix_inverse = one)
    (sub_left : matMul submatrix_inverse (principal comparison index) = one)
    (submatrix_nonnegative : ∀ row column, 0 ≤ submatrix_inverse row column)
    (entry_le : ∀ row column, |point_inverse row column| ≤ submatrix_inverse row column)
    (row_bound : ∀ column, column ≠ index →
      |point index column| ≤ -comparison index column)
    (column_bound : ∀ row, row ≠ index →
      |point row index| ≤ -comparison row index) :
    |∑ row, ∑ column,
        point index (index.succAbove row) * point_inverse row column *
          point (index.succAbove column) index|
      ≤ comparison index index - 1 / comparison_inverse index index := by
  have z_matrix : ∀ row column, row ≠ column → comparison row column ≤ 0 :=
    comparison_criterion.1
  have term : ∀ row column,
      |point index (index.succAbove row) * point_inverse row column *
          point (index.succAbove column) index|
        ≤ (-comparison index (index.succAbove row)) *
            submatrix_inverse row column *
              (-comparison (index.succAbove column) index) := by
    intro row column
    rw [abs_mul, abs_mul]
    have left_bound : |point index (index.succAbove row)| ≤
        -comparison index (index.succAbove row) :=
      row_bound _ (Fin.succAbove_ne index row)
    have inverse_bound : |point_inverse row column| ≤
        submatrix_inverse row column := entry_le _ _
    have right_bound : |point (index.succAbove column) index| ≤
        -comparison (index.succAbove column) index :=
      column_bound _ (Fin.succAbove_ne index column)
    have left_nonnegative : 0 ≤ -comparison index (index.succAbove row) :=
      neg_nonneg.mpr (z_matrix _ _ (Fin.succAbove_ne index row).symm)
    have right_nonnegative : 0 ≤ -comparison (index.succAbove column) index :=
      neg_nonneg.mpr (z_matrix _ _ (Fin.succAbove_ne index column))
    exact mul_le_mul
      (mul_le_mul left_bound inverse_bound (abs_nonneg _) left_nonnegative)
      right_bound (abs_nonneg _) (mul_nonneg left_nonnegative (submatrix_nonnegative _ _))
  calc
    |∑ row, ∑ column,
        point index (index.succAbove row) * point_inverse row column *
          point (index.succAbove column) index|
        ≤ ∑ row, |∑ column,
            point index (index.succAbove row) * point_inverse row column *
              point (index.succAbove column) index| :=
          Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ row, ∑ column,
        |point index (index.succAbove row) * point_inverse row column *
          point (index.succAbove column) index| :=
          Finset.sum_le_sum (fun row _ => Finset.abs_sum_le_sum_abs _ _)
    _ ≤ ∑ row, ∑ column,
        (-comparison index (index.succAbove row)) *
          submatrix_inverse row column *
            (-comparison (index.succAbove column) index) :=
          Finset.sum_le_sum (fun row _ =>
            Finset.sum_le_sum (fun column _ => term row column))
    _ = ∑ row, ∑ column,
        comparison index (index.succAbove row) * submatrix_inverse row column *
          comparison (index.succAbove column) index := by
          apply Finset.sum_congr rfl
          intro row _
          apply Finset.sum_congr rfl
          intro column _
          ring
    _ = comparison index index - 1 / comparison_inverse index index :=
          (alpha_schur_identity comparison comparison_inverse submatrix_inverse
            index comparison_right sub_right sub_left).symm

/-- The HBR parameter `beta` dominates the elimination correction. -/
theorem beta_correction_bound {n : Nat}
    (comparison : Matrix (n + 2)) (comparison_inverse : Matrix (n + 2))
    (comparison_criterion : IsMMatrix comparison)
    (point : Matrix (n + 2)) (point_inverse : Matrix (n + 1))
    (index : Fin (n + 2)) (submatrix_inverse : Matrix (n + 1))
    (rhs : Vector (n + 2)) (rhs_magnitude : Vector (n + 2))
    (comparison_right : matMul comparison comparison_inverse = one)
    (sub_right : matMul (principal comparison index) submatrix_inverse = one)
    (sub_left : matMul submatrix_inverse (principal comparison index) = one)
    (submatrix_nonnegative : ∀ row column, 0 ≤ submatrix_inverse row column)
    (entry_le : ∀ row column, |point_inverse row column| ≤ submatrix_inverse row column)
    (row_bound : ∀ column, column ≠ index →
      |point index column| ≤ -comparison index column)
    (rhs_bound : ∀ column, |rhs column| ≤ rhs_magnitude column)
    (rhs_magnitude_nonnegative : ∀ column, 0 ≤ rhs_magnitude column) :
    |∑ row, ∑ column,
        point index (index.succAbove row) * point_inverse row column *
          rhs (index.succAbove column)|
      ≤ matVec comparison_inverse rhs_magnitude index /
          comparison_inverse index index - rhs_magnitude index := by
  have z_matrix : ∀ row column, row ≠ column → comparison row column ≤ 0 :=
    comparison_criterion.1
  have term : ∀ row column,
      |point index (index.succAbove row) * point_inverse row column *
          rhs (index.succAbove column)|
        ≤ (-comparison index (index.succAbove row)) *
            submatrix_inverse row column * rhs_magnitude (index.succAbove column) := by
    intro row column
    rw [abs_mul, abs_mul]
    have left_bound : |point index (index.succAbove row)| ≤
        -comparison index (index.succAbove row) :=
      row_bound _ (Fin.succAbove_ne index row)
    have inverse_bound : |point_inverse row column| ≤
        submatrix_inverse row column := entry_le _ _
    have right_bound : |rhs (index.succAbove column)| ≤
        rhs_magnitude (index.succAbove column) := rhs_bound _
    have left_nonnegative : 0 ≤ -comparison index (index.succAbove row) :=
      neg_nonneg.mpr (z_matrix _ _ (Fin.succAbove_ne index row).symm)
    exact mul_le_mul
      (mul_le_mul left_bound inverse_bound (abs_nonneg _) left_nonnegative)
      right_bound (abs_nonneg _)
      (mul_nonneg left_nonnegative (submatrix_nonnegative _ _))
  have identity := beta_schur_identity comparison comparison_inverse
    submatrix_inverse rhs_magnitude index comparison_right sub_right sub_left
  calc
    |∑ row, ∑ column,
        point index (index.succAbove row) * point_inverse row column *
          rhs (index.succAbove column)|
        ≤ ∑ row, |∑ column,
            point index (index.succAbove row) * point_inverse row column *
              rhs (index.succAbove column)| :=
          Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ row, ∑ column,
        |point index (index.succAbove row) * point_inverse row column *
          rhs (index.succAbove column)| :=
          Finset.sum_le_sum (fun row _ => Finset.abs_sum_le_sum_abs _ _)
    _ ≤ ∑ row, ∑ column,
        (-comparison index (index.succAbove row)) *
          submatrix_inverse row column * rhs_magnitude (index.succAbove column) :=
          Finset.sum_le_sum (fun row _ =>
            Finset.sum_le_sum (fun column _ => term row column))
    _ = -∑ row, ∑ column,
        comparison index (index.succAbove row) * submatrix_inverse row column *
          rhs_magnitude (index.succAbove column) := by
          rw [← Finset.sum_neg_distrib]
          apply Finset.sum_congr rfl
          intro row _
          rw [← Finset.sum_neg_distrib]
          apply Finset.sum_congr rfl
          intro column _
          ring
    _ = matVec comparison_inverse rhs_magnitude index /
          comparison_inverse index index - rhs_magnitude index :=
          identity.symm

lemma abs_le_mag {interval : Interval} {value : ℚ}
    (member : interval.lower ≤ value ∧ value ≤ interval.upper) :
    |value| ≤ mag interval := by
  rw [mag, abs_le]
  constructor
  · have h1 := neg_abs_le interval.lower
    have h2 : |interval.lower| ≤ max |interval.lower| |interval.upper| :=
      le_max_left _ _
    linarith [member.1]
  · have h1 := le_abs_self interval.upper
    have h2 : |interval.upper| ≤ max |interval.lower| |interval.upper| :=
      le_max_right _ _
    linarith [member.2]

/-- Enclosure of a quotient of points in intervals whose denominator avoids
zero. -/
theorem quotient_member {numerator denominator : Interval}
    (avoids : denominator.avoidsZero) {num den : ℚ}
    (num_member : numerator.lower ≤ num ∧ num ≤ numerator.upper)
    (den_member : denominator.lower ≤ den ∧ den ≤ denominator.upper) :
    (Interval.irDiv numerator denominator).lower ≤ num / den ∧
      num / den ≤ (Interval.irDiv numerator denominator).upper := by
  have den_nonzero : den ≠ 0 := by
    rcases avoids with ⟨lower_positive, upper_positive⟩ |
      ⟨lower_negative, upper_negative⟩
    · exact ne_of_gt (lt_of_lt_of_le lower_positive den_member.1)
    · exact ne_of_lt (lt_of_le_of_lt den_member.2 upper_negative)
  have reciprocal_member :
      (Interval.reciprocal denominator).lower ≤ 1 / den ∧
        1 / den ≤ (Interval.reciprocal denominator).upper := by
    rcases avoids with ⟨lower_positive, upper_positive⟩ |
      ⟨lower_negative, upper_negative⟩
    · constructor
      · exact one_div_le_one_div_of_le
          (lt_of_lt_of_le lower_positive den_member.1) den_member.2
      · exact one_div_le_one_div_of_le lower_positive den_member.1
    · constructor
      · exact one_div_le_one_div_of_neg_of_le upper_negative den_member.2
      · exact one_div_le_one_div_of_neg_of_le
          (lt_of_le_of_lt den_member.2 upper_negative) den_member.1
  have lower := standardLower_le_mul num_member reciprocal_member
  have upper := mul_le_standardUpper num_member reciprocal_member
  have quotient : num / den = num * (1 / den) := by
    rw [div_eq_mul_inv, one_div]
  constructor
  · show (Interval.irMul numerator (Interval.reciprocal denominator)).lower ≤ num / den
    rw [quotient]
    exact lower
  · show num / den ≤ (Interval.irMul numerator (Interval.reciprocal denominator)).upper
    rw [quotient]
    exact upper

lemma mag_nonnegative (interval : Interval) : 0 ≤ mag interval :=
  le_trans (abs_nonneg _) (le_max_left _ _)

/-- Theorem 7.7.1 (Hansen–Bliek–Rohn estimate): every point solution of an
interval linear system whose interval comparison matrix is an M-matrix lies in
the HBR interval (7.52). -/
theorem hbr_enclosure {n : Nat}
    (matrix : Fin (n + 2) → Fin (n + 2) → Interval)
    (rhs : Fin (n + 2) → Interval)
    (index : Fin (n + 2))
    (point : Matrix (n + 2)) (point_rhs : Vector (n + 2))
    (solution : Vector (n + 2))
    (comparison_inverse : Matrix (n + 2))
    (proper : ∀ row column, (matrix row column).IsProper)
    (comparison_criterion : IsMMatrix (intervalComparison matrix))
    (member : ∀ row column, (matrix row column).lower ≤ point row column ∧
      point row column ≤ (matrix row column).upper)
    (rhs_member : ∀ column, (rhs column).lower ≤ point_rhs column ∧
      point_rhs column ≤ (rhs column).upper)
    (solves : matVec point solution = point_rhs)
    (comparison_right : matMul (intervalComparison matrix) comparison_inverse = one) :
    let rhs_magnitude : Vector (n + 2) := fun column => mag (rhs column)
    let alpha := intervalComparison matrix index index -
      1 / comparison_inverse index index
    let beta := matVec comparison_inverse rhs_magnitude index /
        comparison_inverse index index - rhs_magnitude index
    let numerator := Interval.add (rhs index) ⟨-beta, beta⟩
    let denominator := Interval.add (matrix index index) ⟨-alpha, alpha⟩
    (Interval.irDiv numerator denominator).lower ≤ solution index ∧
      solution index ≤ (Interval.irDiv numerator denominator).upper := by
  dsimp only
  set rhs_magnitude : Vector (n + 2) := fun column => mag (rhs column)
  set alpha : ℚ :=
    intervalComparison matrix index index - 1 / comparison_inverse index index
  set beta : ℚ :=
    matVec comparison_inverse rhs_magnitude index /
      comparison_inverse index index - rhs_magnitude index
  set numerator : Interval := Interval.add (rhs index) ⟨-beta, beta⟩
  set denominator : Interval := Interval.add (matrix index index) ⟨-alpha, alpha⟩
  have comparison_z : ∀ row column, row ≠ column →
      intervalComparison matrix row column ≤ 0 := comparison_criterion.1
  obtain ⟨canonical, _, canonical_left, canonical_nonnegative⟩ :=
    comparison_criterion.nonsingular_inverse_nonnegative
  have comparison_inverse_eq : comparison_inverse = canonical :=
    right_inverse_eq_left_inverse canonical_left comparison_right
  have comparison_inverse_nonnegative :
      ∀ row column, 0 ≤ comparison_inverse row column := by
    rw [comparison_inverse_eq]
    exact canonical_nonnegative
  have parameters := hbr_parameters (intervalComparison matrix)
    comparison_inverse rhs_magnitude comparison_right
    comparison_inverse_nonnegative comparison_z index
  have alpha_nonnegative : 0 ≤ alpha := parameters.2.2.1
  have margin_positive :
      0 < intervalComparison matrix index index - alpha := parameters.2.2.2.2.2
  have principal_criterion : IsMMatrix
      (principal (intervalComparison matrix) index) :=
    principal_m_matrix _ index comparison_criterion
  have principal_copy := principal_criterion
  obtain ⟨_, witness, witness_positive, witness_image⟩ := principal_criterion
  obtain ⟨submatrix_inverse, submatrix_right, submatrix_left,
    submatrix_nonnegative⟩ := principal_copy.nonsingular_inverse_nonnegative
  have point_comparison_image :
      ∀ row, 0 < matVec (comparisonMatrix (principal point index)) witness row := by
    intro row
    apply lt_of_lt_of_le (witness_image row)
    apply matVec_monotone
    · intro column _
      rw [comparisonMatrix_principal]
      exact intervalComparison_le_comparisonMatrix matrix proper point member _ _
    · intro column
      exact le_of_lt (witness_positive column)
  obtain ⟨point_inverse, point_inverse_right, point_inverse_left⟩ :=
    h_matrix_regular_general (principal point index) witness witness_positive
      point_comparison_image
  have entry_le : ∀ row column,
      |point_inverse row column| ≤ submatrix_inverse row column :=
    member_submatrix_inverse_bound point (intervalComparison matrix)
      comparison_criterion index point_inverse_right point_inverse_left
      submatrix_right submatrix_left
      (intervalComparison_le_comparisonMatrix matrix proper point member)
  have row_bound : ∀ column, column ≠ index →
      |point index column| ≤ -intervalComparison matrix index column := by
    intro column different
    have same_false : ¬ index = column := fun same => different same.symm
    have off_diagonal : intervalComparison matrix index column =
        -mag (matrix index column) := by
      rw [intervalComparison, ite_eq_right same_false]
    rw [off_diagonal]
    simpa using abs_le_mag (member index column)
  have column_bound : ∀ row, row ≠ index →
      |point row index| ≤ -intervalComparison matrix row index := by
    intro row different
    have same_false : ¬ row = index := different
    have off_diagonal : intervalComparison matrix row index =
        -mag (matrix row index) := by
      rw [intervalComparison, ite_eq_right same_false]
    rw [off_diagonal]
    simpa using abs_le_mag (member row index)
  have alpha_bound :
      |∑ row, ∑ column,
          point index (index.succAbove row) * point_inverse row column *
            point (index.succAbove column) index| ≤ alpha :=
    alpha_correction_bound (intervalComparison matrix) comparison_inverse
      comparison_criterion point point_inverse index submatrix_inverse
      comparison_right submatrix_right submatrix_left submatrix_nonnegative
      entry_le row_bound column_bound
  have rhs_bound : ∀ column, |point_rhs column| ≤ rhs_magnitude column :=
    fun column => abs_le_mag (rhs_member column)
  have beta_bound :
      |∑ row, ∑ column,
          point index (index.succAbove row) * point_inverse row column *
            point_rhs (index.succAbove column)| ≤ beta :=
    beta_correction_bound (intervalComparison matrix) comparison_inverse
      comparison_criterion point point_inverse index submatrix_inverse
      point_rhs rhs_magnitude comparison_right submatrix_right submatrix_left
      submatrix_nonnegative entry_le row_bound rhs_bound
      (fun column => mag_nonnegative (rhs column))
  have numerator_member :
      numerator.lower ≤ point_rhs index -
          ∑ row, ∑ column, point index (index.succAbove row) *
            point_inverse row column * point_rhs (index.succAbove column) ∧
        point_rhs index -
          ∑ row, ∑ column, point index (index.succAbove row) *
            point_inverse row column * point_rhs (index.succAbove column) ≤
          numerator.upper := by
    have beta_abs := abs_le.mp beta_bound
    have entry := rhs_member index
    constructor
    · simp only [numerator, Interval.add]
      linarith [beta_abs.2]
    · simp only [numerator, Interval.add]
      linarith [beta_abs.1]
  have denominator_member :
      denominator.lower ≤ point index index -
          ∑ row, ∑ column, point index (index.succAbove row) *
            point_inverse row column * point (index.succAbove column) index ∧
        point index index -
          ∑ row, ∑ column, point index (index.succAbove row) *
            point_inverse row column * point (index.succAbove column) index ≤
          denominator.upper := by
    have alpha_abs := abs_le.mp alpha_bound
    have entry := member index index
    constructor
    · simp only [denominator, Interval.add]
      linarith [alpha_abs.2]
    · simp only [denominator, Interval.add]
      linarith [alpha_abs.1]
  have comparison_le_lower :
      intervalComparison matrix index index ≤
        |(matrix index index).lower| := by
    rw [intervalComparison, ite_eq_left rfl]
    unfold intervalComparantEntry
    by_cases contains : (matrix index index).lower ≤ 0 ∧
        0 ≤ (matrix index index).upper
    · rw [if_pos contains]
      exact abs_nonneg _
    · rw [if_neg contains]
      exact min_le_left _ _
  have comparison_le_upper :
      intervalComparison matrix index index ≤
        |(matrix index index).upper| := by
    rw [intervalComparison, ite_eq_left rfl]
    unfold intervalComparantEntry
    by_cases contains : (matrix index index).lower ≤ 0 ∧
        0 ≤ (matrix index index).upper
    · rw [if_pos contains]
      exact abs_nonneg _
    · rw [if_neg contains]
      exact min_le_right _ _
  have avoids : denominator.avoidsZero := by
    have proper_diagonal :
        (matrix index index).lower ≤ (matrix index index).upper :=
      proper index index
    have not_contains : ¬((matrix index index).lower ≤ 0 ∧
        0 ≤ (matrix index index).upper) := by
      intro contains
      have zero_comparant : intervalComparison matrix index index = 0 := by
        rw [intervalComparison, ite_eq_left rfl]
        unfold intervalComparantEntry
        rw [if_pos contains]
      linarith [parameters.2.1]
    have sign_split : 0 < (matrix index index).lower ∨
        (matrix index index).upper < 0 := by
      by_cases lower_nonpositive : (matrix index index).lower ≤ 0
      · right
        have : ¬ 0 ≤ (matrix index index).upper :=
          fun upper_nonnegative => not_contains ⟨lower_nonpositive, upper_nonnegative⟩
        linarith
      · left
        linarith
    rcases sign_split with lower_positive | upper_negative
    · left
      constructor
      · simp only [denominator, Interval.add]
        have bound := comparison_le_lower
        rw [abs_of_pos lower_positive] at bound
        linarith [margin_positive]
      · simp only [denominator, Interval.add]
        linarith [alpha_nonnegative, proper_diagonal]
    · right
      constructor
      · simp only [denominator, Interval.add]
        have bound := comparison_le_upper
        rw [abs_of_neg upper_negative] at bound
        linarith [margin_positive, alpha_nonnegative, proper_diagonal]
      · simp only [denominator, Interval.add]
        have bound := comparison_le_upper
        rw [abs_of_neg upper_negative] at bound
        linarith [margin_positive, proper_diagonal]
  have denominator_nonzero :
      point index index -
        ∑ row, ∑ column, point index (index.succAbove row) *
          point_inverse row column * point (index.succAbove column) index ≠ 0 := by
    intro zero
    rcases avoids with ⟨lower_positive, _⟩ | ⟨_, upper_negative⟩
    · linarith [denominator_member.1, zero]
    · linarith [denominator_member.2, zero]
  have schur := component_schur point point_inverse point_rhs solution index
    solves point_inverse_right point_inverse_left
  have solution_eq : solution index =
      (point_rhs index - ∑ row, ∑ column,
        point index (index.succAbove row) * point_inverse row column *
          point_rhs (index.succAbove column)) /
      (point index index - ∑ row, ∑ column,
        point index (index.succAbove row) * point_inverse row column *
          point (index.succAbove column) index) := by
    rw [eq_div_iff denominator_nonzero, mul_comm]
    exact schur
  rw [solution_eq]
  exact quotient_member avoids numerator_member denominator_member

end HBRParametersCore

end IntvalpyKernel
