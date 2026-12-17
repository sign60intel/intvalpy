import kernel.NeumannRegularity
import kernel.MMatrix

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

end HBRParametersCore

end IntvalpyKernel
