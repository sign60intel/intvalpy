import kernel.Basic

/-!
Book §2.5/§2.7: a norm-based Neumann regularity criterion.

For point rational matrices `C`, `A`, if `‖I − C·A‖∞ < 1` in the row-sum
operator norm, then the linear map `x ↦ A x` is injective: `A` is nonsingular
in the sense used by the book's regularity criterion.

The proof is the contraction argument: `(I − C A) x = x` forces `x = 0`.
The statements are over finite rational matrices only. They do not construct
the inverse matrix, do not assert a spectral-radius criterion, and say nothing
about binary64 or compiled execution.
-/

namespace IntvalpyKernel

namespace NeumannRegularity

open _root_.IntvalpyKernel.Interval

set_option maxHeartbeats 800000

open BigOperators

abbrev Matrix (n : Nat) := Fin n → Fin n → ℚ

abbrev Vector (n : Nat) := Fin n → ℚ

/-- Matrix-vector product over rational endpoints. -/
def matVec {n : Nat} (matrix : Matrix n) (vector : Vector n) : Vector n :=
  fun index => ∑ other, matrix index other * vector other

/-- Matrix product over rational endpoints. -/
def matMul {n : Nat} (left right : Matrix n) : Matrix n :=
  fun row column => ∑ index, left row index * right index column

/-- Identity matrix. -/
def one {n : Nat} : Matrix n :=
  fun row column => if column = row then 1 else 0

/-- Pointwise matrix difference. -/
def sub {n : Nat} (left right : Matrix n) : Matrix n :=
  fun row column => left row column - right row column

/-- Sup-norm of a rational vector. -/
def vecNorm {n : Nat} (vector : Vector (n + 1)) : ℚ :=
  Finset.univ.sup' Finset.univ_nonempty (fun index => |vector index|)

/-- Row sum of absolute values. -/
def rowSum {n : Nat} (matrix : Matrix (n + 1)) (row : Fin (n + 1)) : ℚ :=
  ∑ column, |matrix row column|

/-- Row-sum operator norm of a rational matrix. -/
def matNorm {n : Nat} (matrix : Matrix (n + 1)) : ℚ :=
  Finset.univ.sup' Finset.univ_nonempty (fun row => rowSum matrix row)

lemma le_vecNorm {n : Nat} (vector : Vector (n + 1))
    (index : Fin (n + 1)) : |vector index| ≤ vecNorm vector := by
  unfold vecNorm
  exact Finset.le_sup' (f := fun other => |vector other|)
    (Finset.mem_univ index)

lemma vecNorm_nonneg {n : Nat} (vector : Vector (n + 1)) :
    0 ≤ vecNorm vector :=
  le_trans (abs_nonneg _) (le_vecNorm vector 0)

lemma le_rowSum {n : Nat} (matrix : Matrix (n + 1))
    (row : Fin (n + 1)) : rowSum matrix row ≤ matNorm matrix := by
  unfold matNorm
  exact Finset.le_sup' (f := fun other => rowSum matrix other)
    (Finset.mem_univ row)

lemma abs_matVec_le {n : Nat} (matrix : Matrix (n + 1))
    (vector : Vector (n + 1)) (row : Fin (n + 1)) :
    |matVec matrix vector row| ≤ matNorm matrix * vecNorm vector := by
  calc
    |matVec matrix vector row| = |∑ column, matrix row column * vector column| := rfl
    _ ≤ ∑ column, |matrix row column * vector column| :=
        Finset.abs_sum_le_sum_abs _ _
    _ = ∑ column, |matrix row column| * |vector column| := by
        refine Finset.sum_congr rfl ?_
        intro column _
        rw [abs_mul]
    _ ≤ ∑ column, |matrix row column| * vecNorm vector := by
        refine Finset.sum_le_sum ?_
        intro column _
        exact mul_le_mul_of_nonneg_left (le_vecNorm vector column) (abs_nonneg _)
    _ = (∑ column, |matrix row column|) * vecNorm vector := by
        rw [Finset.sum_mul]
    _ ≤ matNorm matrix * vecNorm vector := by
        exact mul_le_mul_of_nonneg_right (le_rowSum matrix row)
          (vecNorm_nonneg vector)

lemma vecNorm_matVec_le {n : Nat} (matrix : Matrix (n + 1))
    (vector : Vector (n + 1)) :
    vecNorm (matVec matrix vector) ≤ matNorm matrix * vecNorm vector := by
  unfold vecNorm
  refine Finset.sup'_le Finset.univ_nonempty _ ?_
  intro row _
  exact abs_matVec_le matrix vector row

/-- A strict contraction in the row-sum norm has only the zero fixed point. -/
theorem fixed_point_zero {n : Nat} (matrix : Matrix (n + 1))
    (contractive : matNorm matrix < 1) (vector : Vector (n + 1))
    (fixed : matVec matrix vector = vector) : vector = 0 := by
  have bound : vecNorm vector ≤ matNorm matrix * vecNorm vector := by
    calc
      vecNorm vector = vecNorm (matVec matrix vector) := by rw [fixed]
      _ ≤ matNorm matrix * vecNorm vector := vecNorm_matVec_le matrix vector
  have zero : vecNorm vector = 0 := by
    by_contra nonzero
    have positive : 0 < vecNorm vector :=
      lt_of_le_of_ne (vecNorm_nonneg vector) (Ne.symm nonzero)
    nlinarith [bound, contractive, positive]
  funext index
  apply abs_eq_zero.mp
  refine le_antisymm ?_ (abs_nonneg _)
  simpa [zero] using le_vecNorm vector index

/-- `(I − C A) x = x` whenever `A x = 0`. -/
lemma sub_one_mulVec_eq_self {n : Nat} (preconditioner matrix : Matrix (n + 1))
    (vector : Vector (n + 1)) (annihilates : matVec matrix vector = 0) :
    matVec (sub one (matMul preconditioner matrix)) vector = vector := by
  funext row
  have delta :
      (∑ other, (if other = row then (1 : ℚ) else 0) * vector other) =
        vector row := by
    rw [Finset.sum_eq_single row]
    · simp
    · intro other _ different
      simp [different]
    · intro absent
      exact absurd (Finset.mem_univ row) absent
  have cross :
      (∑ other,
        (∑ index, preconditioner row index * matrix index other) *
          vector other) = 0 := by
    calc
      (∑ other,
        (∑ index, preconditioner row index * matrix index other) *
          vector other)
          = ∑ other, ∑ index,
              (preconditioner row index * matrix index other) * vector other := by
            apply Finset.sum_congr rfl
            intro other _
            rw [Finset.sum_mul]
      _ = ∑ index, ∑ other,
              (preconditioner row index * matrix index other) * vector other := by
            rw [Finset.sum_comm]
      _ = ∑ index,
              preconditioner row index *
                (∑ other, matrix index other * vector other) := by
            apply Finset.sum_congr rfl
            intro index _
            rw [Finset.mul_sum]
            apply Finset.sum_congr rfl
            intro other _
            rw [mul_assoc]
      _ = 0 := by
            apply Finset.sum_eq_zero
            intro index _
            have zero_row : (∑ other, matrix index other * vector other) = 0 := by
              simpa [matVec] using congrFun annihilates index
            rw [zero_row, mul_zero]
  calc
    matVec (sub one (matMul preconditioner matrix)) vector row
        = ∑ other,
            ((if other = row then (1 : ℚ) else 0) -
              ∑ index, preconditioner row index * matrix index other) *
              vector other := rfl
    _ = ∑ other,
            ((if other = row then (1 : ℚ) else 0) * vector other -
              (∑ index, preconditioner row index * matrix index other) *
                vector other) := by
          apply Finset.sum_congr rfl
          intro other _
          rw [sub_mul]
    _ = (∑ other, (if other = row then (1 : ℚ) else 0) * vector other) -
          (∑ other,
            (∑ index, preconditioner row index * matrix index other) *
              vector other) := by
          rw [Finset.sum_sub_distrib]
    _ = vector row - 0 := by rw [delta, cross]
    _ = vector row := by ring

/-- Neumann regularity: `‖I − C A‖∞ < 1` makes `A` injective. -/
theorem neumann_regular {n : Nat} (preconditioner matrix : Matrix (n + 1))
    (contractive : matNorm (sub one (matMul preconditioner matrix)) < 1) :
    ∀ vector, matVec matrix vector = 0 → vector = 0 := by
  intro vector annihilates
  have fixed : matVec (sub one (matMul preconditioner matrix)) vector = vector :=
    sub_one_mulVec_eq_self preconditioner matrix vector annihilates
  exact fixed_point_zero _ contractive vector fixed

end NeumannRegularity

end IntvalpyKernel
