import kernel.MMatrix

/-!
Book theorem 7.2.2 (Barth–Nuding–Beck): for an M-matrix `A` and a right-hand
side `b` that is sign-definite (or contains zero), the interval Gauss method
returns the optimal outer estimate of the solution set.

The optimality proof relies on the fact that all solutions of an interval
M-matrix system are sign-definite, so every elementary interval operation in
the elimination is exact.  This file machine-checks that sign core:

* if `A` is an interval M-matrix (both boundaries satisfy Fan Tzu's
  criterion), `b >= 0` and `A' in A`, `b' in b`, `A' x = b'`, then `x >= 0`;
* if `b <= 0` then `x <= 0` componentwise.

The optimality of the Gauss result itself, the exactness of the backward
substitution and compiled execution are not claimed.
-/

namespace IntvalpyKernel

namespace MMatrixSolutionSign

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.NeumannRegularity
open _root_.IntvalpyKernel.NeumannRegularity.Inverse
open _root_.IntvalpyKernel.MMatrix

set_option maxHeartbeats 800000

/-- Sign core of theorem 7.2.2: every solution of a point system from a
nonnegative right-hand side and an interval M-matrix is nonnegative. -/
theorem solution_nonnegative {n : Nat} (matrix : IMatrix (n + 1))
    (proper : ∀ row column, (matrix row column).IsProper)
    (lower_criterion : IsMMatrix (lowerBoundary matrix))
    (upper_criterion : IsMMatrix (upperBoundary matrix))
    (rhs : Fin (n + 1) → Interval)
    (rhs_nonnegative : ∀ index, 0 ≤ (rhs index).lower)
    (point_matrix : Matrix (n + 1)) (matrix_member : Member matrix point_matrix)
    (point_rhs : Vector (n + 1))
    (rhs_member : ∀ index,
      (rhs index).lower ≤ point_rhs index ∧ point_rhs index ≤ (rhs index).upper)
    (solution : Vector (n + 1))
    (solves : matVec point_matrix solution = point_rhs) :
    ∀ index, 0 ≤ solution index := by
  have all_members :=
    (interval_m_matrix_criterion matrix proper).mpr
      ⟨lower_criterion, upper_criterion⟩
  have criterion : IsMMatrix point_matrix := all_members point_matrix matrix_member
  obtain ⟨inverse, right_inverse, left_inverse, inverse_nonnegative⟩ :=
    criterion.nonsingular_inverse_nonnegative
  have solution_eq : solution = matVec inverse point_rhs := by
    have := congrArg (matVec inverse) solves
    rw [← matVec_matMul, left_inverse, matVec_one] at this
    exact this
  intro index
  rw [solution_eq]
  exact Finset.sum_nonneg (fun column _ =>
    mul_nonneg (inverse_nonnegative index column)
      (le_trans (rhs_nonnegative column) (rhs_member column).1))

/-- Sign core of theorem 7.2.2, negative right-hand side: every solution is
nonpositive. -/
theorem solution_nonpositive {n : Nat} (matrix : IMatrix (n + 1))
    (proper : ∀ row column, (matrix row column).IsProper)
    (lower_criterion : IsMMatrix (lowerBoundary matrix))
    (upper_criterion : IsMMatrix (upperBoundary matrix))
    (rhs : Fin (n + 1) → Interval)
    (rhs_nonpositive : ∀ index, (rhs index).upper ≤ 0)
    (point_matrix : Matrix (n + 1)) (matrix_member : Member matrix point_matrix)
    (point_rhs : Vector (n + 1))
    (rhs_member : ∀ index,
      (rhs index).lower ≤ point_rhs index ∧ point_rhs index ≤ (rhs index).upper)
    (solution : Vector (n + 1))
    (solves : matVec point_matrix solution = point_rhs) :
    ∀ index, solution index ≤ 0 := by
  have all_members :=
    (interval_m_matrix_criterion matrix proper).mpr
      ⟨lower_criterion, upper_criterion⟩
  have criterion : IsMMatrix point_matrix := all_members point_matrix matrix_member
  obtain ⟨inverse, right_inverse, left_inverse, inverse_nonnegative⟩ :=
    criterion.nonsingular_inverse_nonnegative
  have solution_eq : solution = matVec inverse point_rhs := by
    have := congrArg (matVec inverse) solves
    rw [← matVec_matMul, left_inverse, matVec_one] at this
    exact this
  intro index
  rw [solution_eq]
  exact Finset.sum_nonpos (fun column _ =>
    mul_nonpos_of_nonneg_of_nonpos (inverse_nonnegative index column)
      (le_trans (rhs_member column).2 (rhs_nonpositive column)))

end MMatrixSolutionSign

end IntvalpyKernel
