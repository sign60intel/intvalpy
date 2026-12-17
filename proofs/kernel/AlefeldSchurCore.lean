import kernel.HMatrix

/-!
Book theorem 7.2.1 (Alefeld): if `A` is an H-matrix then the interval Gauss
method applies to `A x = b` without permutations, and `|IGA(A, b)| <= <A>^{-1} |b|`.

The forward elimination is a sequence of Schur complements, and the proof
rests on proposition 7.2.1: the Schur complement of an M-matrix is an M-matrix
and the comparison matrix of the interval Schur complement dominates the
Schur complement of the comparison matrix, so the H-matrix property is
preserved.  This file machine-checks the M-matrix part on the leading 1x1
block:

* `matrix_pivot_positive`: the pivot of an M-matrix is positive;
* `mMatrix_schur`: the Schur complement of an M-matrix (Fan Tzu criterion:
  Z-matrix with a positive vector whose image is positive) is again an
  M-matrix, with the positive vector given by the tail of the witness.

The interval comparison `<schur(A)> >= schur(<A>)`, the final estimate
`|IGA(A,b)| <= <A>^{-1}|b|` and compiled execution are not claimed.
-/

namespace IntvalpyKernel

namespace AlefeldSchur

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.NeumannRegularity
open _root_.IntvalpyKernel.MMatrix (IsMMatrix)
open _root_.IntvalpyKernel.HMatrix (intervalComparison intervalComparantEntry)

set_option maxHeartbeats 800000

/-- Schur complement of the leading `1 x 1` block. -/
def pointSchur {n : Nat} (matrix : Matrix (n + 1)) : Matrix n :=
  fun row column =>
    matrix row.succ column.succ -
      matrix row.succ 0 * (matrix 0 0)⁻¹ * matrix 0 column.succ

/-- The leading block decomposition of a matrix-vector product. -/
lemma matVec_head {n : Nat} (matrix : Matrix (n + 1)) (vector : Vector (n + 1))
    (row : Fin (n + 1)) :
    matVec matrix vector row =
      matrix row 0 * vector 0 +
        ∑ index : Fin n, matrix row index.succ * vector index.succ := by
  rw [matVec, Fin.sum_univ_succ]

/-- The pivot of an M-matrix is positive. -/
theorem matrix_pivot_positive {n : Nat} {matrix : Matrix (n + 1)}
    (criterion : IsMMatrix matrix) : 0 < matrix 0 0 := by
  obtain ⟨zmatrix, vector, positive, image⟩ := criterion
  have head := image 0
  rw [matVec_head] at head
  have tailNonpositive :
      (∑ index : Fin n, matrix 0 index.succ * vector index.succ) ≤ 0 :=
    Finset.sum_nonpos (fun index _ =>
      mul_nonpos_of_nonpos_of_nonneg
        (zmatrix 0 index.succ (fun equal => Fin.succ_ne_zero index equal.symm))
        (le_of_lt (positive index.succ)))
  have vectorPositive : 0 < vector 0 := positive 0
  nlinarith [head, tailNonpositive, vectorPositive]

/-- Proposition 7.2.1 (ii): the Schur complement of an M-matrix is an
M-matrix. -/
theorem mMatrix_schur {n : Nat} {matrix : Matrix (n + 1)}
    (criterion : IsMMatrix matrix) : IsMMatrix (pointSchur matrix) := by
  have pivot := matrix_pivot_positive criterion
  obtain ⟨zmatrix, vector, positive, image⟩ := criterion
  have pivotInverseNonnegative : 0 ≤ (matrix 0 0)⁻¹ :=
    inv_nonneg.mpr (le_of_lt pivot)
  have pivotInversePositive : 0 < (matrix 0 0)⁻¹ := inv_pos.mpr pivot
  constructor
  · intro row column different
    have offDiagonal : matrix row.succ column.succ ≤ 0 :=
      zmatrix _ _ (fun equal => different (Fin.succ_injective _ equal))
    have firstNonpositive : matrix row.succ 0 ≤ 0 :=
      zmatrix _ _ (Fin.succ_ne_zero row)
    have secondNonpositive : matrix 0 column.succ ≤ 0 :=
      zmatrix _ _ (fun equal => Fin.succ_ne_zero column equal.symm)
    have productNonnegative :
        0 ≤ matrix row.succ 0 * (matrix 0 0)⁻¹ * matrix 0 column.succ := by
      have hfirst : matrix row.succ 0 * (matrix 0 0)⁻¹ ≤ 0 :=
        mul_nonpos_of_nonpos_of_nonneg firstNonpositive pivotInverseNonnegative
      have hrewrite : matrix row.succ 0 * (matrix 0 0)⁻¹ * matrix 0 column.succ =
          (-matrix row.succ 0) * (matrix 0 0)⁻¹ * (-matrix 0 column.succ) := by
        ring
      rw [hrewrite]
      exact mul_nonneg (mul_nonneg (by linarith) pivotInverseNonnegative) (by linarith)
    show matrix row.succ column.succ -
        matrix row.succ 0 * (matrix 0 0)⁻¹ * matrix 0 column.succ ≤ 0
    linarith
  · refine ⟨fun index => vector index.succ, fun index => positive index.succ, ?_⟩
    intro row
    have tailImage := image row.succ
    rw [matVec_head] at tailImage
    have headImage := image 0
    rw [matVec_head] at headImage
    have firstNonpositive : matrix row.succ 0 ≤ 0 :=
      zmatrix _ _ (Fin.succ_ne_zero row)
    have headInverse :
        -vector 0 < (matrix 0 0)⁻¹ *
          (∑ index : Fin n, matrix 0 index.succ * vector index.succ) := by
      have := mul_lt_mul_of_pos_left headImage pivotInversePositive
      rw [mul_add, ← mul_assoc, inv_mul_cancel₀ (ne_of_gt pivot), one_mul,
        mul_zero] at this
      linarith
    have scaled :
        matrix row.succ 0 * vector 0 ≤
          -(matrix row.succ 0) *
            ((matrix 0 0)⁻¹ *
              ∑ index : Fin n, matrix 0 index.succ * vector index.succ) := by
      have nonneg : 0 ≤ -matrix row.succ 0 := by linarith
      have := mul_le_mul_of_nonneg_left (le_of_lt headInverse) nonneg
      nlinarith [this]
    have tailStrict :
        -matrix row.succ 0 * vector 0 <
          ∑ index : Fin n, matrix row.succ index.succ * vector index.succ := by
      nlinarith [tailImage]
    have expand :
        (∑ column : Fin n, pointSchur matrix row column * vector column.succ) =
          (∑ index : Fin n, matrix row.succ index.succ * vector index.succ) -
            matrix row.succ 0 * (matrix 0 0)⁻¹ *
              ∑ index : Fin n, matrix 0 index.succ * vector index.succ := by
      rw [show
          (∑ index : Fin n, matrix row.succ index.succ * vector index.succ) -
              matrix row.succ 0 * (matrix 0 0)⁻¹ *
                ∑ index : Fin n, matrix 0 index.succ * vector index.succ =
            ∑ index : Fin n,
              (matrix row.succ index.succ * vector index.succ -
                matrix row.succ 0 * (matrix 0 0)⁻¹ *
                  (matrix 0 index.succ * vector index.succ)) by
        rw [Finset.sum_sub_distrib, Finset.mul_sum]]
      apply Finset.sum_congr rfl
      intro index _
      show (matrix row.succ index.succ -
          matrix row.succ 0 * (matrix 0 0)⁻¹ * matrix 0 index.succ) *
          vector index.succ =
        matrix row.succ index.succ * vector index.succ -
          matrix row.succ 0 * (matrix 0 0)⁻¹ *
            (matrix 0 index.succ * vector index.succ)
      ring
    show 0 < ∑ column : Fin n, pointSchur matrix row column * vector column.succ
    rw [expand]
    linarith [tailStrict, scaled]

/-- The pivot of an H-matrix excludes zero, so the first elimination step is
defined. -/
theorem hMatrix_pivot_avoidsZero {n : Nat} (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (proper : ∀ row column, (matrix row column).IsProper)
    (criterion : IsMMatrix (intervalComparison matrix)) :
    avoidsZero (matrix 0 0) := by
  have pivot := matrix_pivot_positive criterion
  have comparant : intervalComparison matrix 0 0 =
      intervalComparantEntry (matrix 0 0) := by
    simp [intervalComparison]
  rw [comparant] at pivot
  unfold intervalComparantEntry at pivot
  split_ifs at pivot with inside
  · linarith
  · have minPositive : 0 < min |(matrix 0 0).lower| |(matrix 0 0).upper| := pivot
    have lowerPositive : 0 < |(matrix 0 0).lower| :=
      lt_of_lt_of_le minPositive (min_le_left _ _)
    have upperPositive : 0 < |(matrix 0 0).upper| :=
      lt_of_lt_of_le minPositive (min_le_right _ _)
    rcases le_total 0 (matrix 0 0).lower with hlower | hlower
    · have hlowerPositive : 0 < (matrix 0 0).lower :=
        lt_of_le_of_ne hlower (Ne.symm (abs_pos.mp lowerPositive))
      have hupperNonnegative : 0 ≤ (matrix 0 0).upper :=
        le_trans hlower (proper 0 0)
      exact Or.inl ⟨hlowerPositive,
        lt_of_le_of_ne hupperNonnegative (Ne.symm (abs_pos.mp upperPositive))⟩
    · have hupperNegative : (matrix 0 0).upper < 0 :=
        lt_of_not_ge (fun hupper => inside ⟨hlower, hupper⟩)
      have hnegative : (matrix 0 0).lower < 0 := by
        rcases lt_or_eq_of_le hlower with hlt | heq
        · exact hlt
        · exact absurd heq (abs_pos.mp lowerPositive)
      exact Or.inr ⟨hnegative, hupperNegative⟩

end AlefeldSchur

end IntvalpyKernel
