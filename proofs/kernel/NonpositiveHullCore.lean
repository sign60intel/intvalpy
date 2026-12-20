import kernel.NonnegativeHullCore

/-!
Book §7.2, theorem 7.2.2 (Barth-Nuding-Beck): for an M-matrix `A` and a
sign-definite right-hand side `b`, the interval Gauss method returns the
optimal outer estimate of the solution set.

`NonnegativeHullCore` machine-checks the hull formula for a nonnegative
right-hand side.  This file machine-checks the nonpositive sign case by
negating the system:

* `included_neg`: interval negation is inclusion monotone;
* `solution_neg_rhs`: a united solution of `A x = b` is a united solution of
  `A x = -b` at `-x`;
* `hull_outer_nonpositive`: every solution with `b <= 0` lies in
  `[A_l^-1 b_l, A_u^-1 b_u]`;
* `hull_attained_nonpositive`: both endpoints are attained by the vertex
  data `(A_l, b_l)` and `(A_u, b_u)`.

The case `0 in b` is machine-checked as well:

* `hull_zero_member`: for `b_l <= 0 <= b_u`, every united solution lies in
  `[A_l^-1 b_l, A_l^-1 b_u]`;
* `hull_zero_member_attained`: both endpoints are attained by united
  solutions with the vertex data `(A_l, b_l)` and `(A_l, b_u)`.

The optimality of the interval Gauss result itself is not claimed.
-/

namespace IntvalpyKernel

namespace NonpositiveHullCore

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.ToleranceFunctional (pointInterval)
open _root_.IntvalpyKernel.FormalAECore (Matrix Vector)
open _root_.IntvalpyKernel.NonnegativeHullCore
  (PointSolution lowerMatrix upperMatrix hull_outer matVec_mono_vector
    matVec_mono_matrix inverse_antitone)

set_option maxHeartbeats 1000000

noncomputable section

/-- Interval negation is inclusion monotone. -/
lemma included_neg {inner outer : Interval} (included : Included inner outer) :
    Included (neg inner) (neg outer) := by
  rcases included with ⟨low, up⟩
  exact ⟨by simp only [neg]; linarith, by simp only [neg]; linarith⟩

/-- Negating the right-hand side and the point preserves united solutions. -/
lemma solution_neg_rhs {n : Nat} {matrix : Matrix n n} {rhs : Vector n}
    {point : Fin n → ℚ} (solution : PointSolution matrix rhs point) :
    PointSolution matrix (fun index => neg (rhs index))
      (fun index => -point index) := by
  rcases solution with
    ⟨slope, slope_member, rhsEntry, rhs_member, inverse, inverse_nonneg,
      inverse_left, inverse_right, point_eq⟩
  refine ⟨slope, slope_member, fun index => -rhsEntry index, ?_, inverse,
    inverse_nonneg, inverse_left, inverse_right, ?_⟩
  · intro index
    exact included_neg (rhs_member index)
  · funext index
    rw [point_eq]
    show -(∑ j, inverse index j * rhsEntry j) =
      ∑ j, inverse index j * -rhsEntry j
    rw [← Finset.sum_neg_distrib]
    apply Finset.sum_congr rfl
    intro j _
    ring

/-- Every solution of a system with nonpositive right-hand side lies in
`[A_l^-1 b_l, A_u^-1 b_u]`. -/
theorem hull_outer_nonpositive {n : Nat} (matrix : Matrix n n) (rhs : Vector n)
    (rhs_lower_nonpos : ∀ j, (rhs j).lower ≤ 0)
    (rhs_upper_nonpos : ∀ j, (rhs j).upper ≤ 0)
    {invLower invUpper : _root_.Matrix (Fin n) (Fin n) ℚ}
    (invLower_nonneg : ∀ i j, 0 ≤ invLower i j)
    (invUpper_nonneg : ∀ i j, 0 ≤ invUpper i j)
    (lowerLeft : invLower * lowerMatrix matrix = 1)
    (upperRight : upperMatrix matrix * invUpper = 1)
    {point : Fin n → ℚ} (solution : PointSolution matrix rhs point) :
    (∀ i, (∑ j, invLower i j * (rhs j).lower) ≤ point i) ∧
      (∀ i, point i ≤ ∑ j, invUpper i j * (rhs j).upper) := by
  have mirrored := hull_outer matrix (fun index => neg (rhs index))
    (fun j => by show 0 ≤ -(rhs j).upper; linarith [rhs_upper_nonpos j])
    (fun j => by show 0 ≤ -(rhs j).lower; linarith [rhs_lower_nonpos j])
    invLower_nonneg invUpper_nonneg lowerLeft upperRight (solution_neg_rhs solution)
  constructor
  · intro i
    have lower_bound := mirrored.2 i
    have rewrite : ∑ j, invLower i j * (neg (rhs j)).upper =
        -∑ j, invLower i j * (rhs j).lower := by
      rw [← Finset.sum_neg_distrib]
      apply Finset.sum_congr rfl
      intro j _
      show invLower i j * -(rhs j).lower = -(invLower i j * (rhs j).lower)
      ring
    rw [rewrite] at lower_bound
    linarith
  · intro i
    have upper_bound := mirrored.1 i
    have rewrite : ∑ j, invUpper i j * (neg (rhs j)).lower =
        -∑ j, invUpper i j * (rhs j).upper := by
      rw [← Finset.sum_neg_distrib]
      apply Finset.sum_congr rfl
      intro j _
      show invUpper i j * -(rhs j).upper = -(invUpper i j * (rhs j).upper)
      ring
    rw [rewrite] at upper_bound
    linarith

/-- Both endpoints `[A_l^-1 b_l, A_u^-1 b_u]` are attained by united
solutions. -/
theorem hull_attained_nonpositive {n : Nat} (matrix : Matrix n n)
    (rhs : Vector n)
    (matrix_proper : ∀ i j, (matrix i j).IsProper)
    (rhs_proper : ∀ j, (rhs j).IsProper)
    {invLower invUpper : _root_.Matrix (Fin n) (Fin n) ℚ}
    (invLower_nonneg : ∀ i j, 0 ≤ invLower i j)
    (invUpper_nonneg : ∀ i j, 0 ≤ invUpper i j)
    (lowerLeft : invLower * lowerMatrix matrix = 1)
    (lowerRight : lowerMatrix matrix * invLower = 1)
    (upperLeft : invUpper * upperMatrix matrix = 1)
    (upperRight : upperMatrix matrix * invUpper = 1) :
    PointSolution matrix rhs (fun i => ∑ j, invLower i j * (rhs j).lower) ∧
      PointSolution matrix rhs (fun i => ∑ j, invUpper i j * (rhs j).upper) := by
  constructor
  · exact ⟨lowerMatrix matrix, fun i j => ⟨le_rfl, matrix_proper i j⟩,
      fun i => (rhs i).lower, fun i => ⟨le_rfl, rhs_proper i⟩,
      invLower, invLower_nonneg, lowerLeft, lowerRight, rfl⟩
  · exact ⟨upperMatrix matrix, fun i j => ⟨matrix_proper i j, le_rfl⟩,
      fun i => (rhs i).upper, fun i => ⟨rhs_proper i, le_rfl⟩,
      invUpper, invUpper_nonneg, upperLeft, upperRight, rfl⟩


/-- A nonnegative matrix times a nonpositive vector is antitone in the
matrix. -/
lemma matVec_mono_matrix_nonpos {m n : Nat}
    {A B : _root_.Matrix (Fin m) (Fin n) ℚ} {u : Fin n → ℚ}
    (vector_nonpos : ∀ j, u j ≤ 0) (matrix_order : ∀ i j, A i j ≤ B i j) :
    ∀ i, (∑ j, B i j * u j) ≤ ∑ j, A i j * u j := by
  intro i
  exact Finset.sum_le_sum (fun j _ =>
    mul_le_mul_of_nonpos_right (matrix_order i j) (vector_nonpos j))

/-- For `0 ∈ b`, every united solution lies in `[A_l^-1 b_l, A_l^-1 b_u]`. -/
theorem hull_zero_member {n : Nat} (matrix : Matrix n n) (rhs : Vector n)
    (rhs_lower_nonpos : ∀ j, (rhs j).lower ≤ 0)
    (rhs_upper_nonneg : ∀ j, 0 ≤ (rhs j).upper)
    {invLower invUpper : _root_.Matrix (Fin n) (Fin n) ℚ}
    (invLower_nonneg : ∀ i j, 0 ≤ invLower i j)
    (invUpper_nonneg : ∀ i j, 0 ≤ invUpper i j)
    (lowerLeft : invLower * lowerMatrix matrix = 1)
    (upperRight : upperMatrix matrix * invUpper = 1)
    {point : Fin n → ℚ} (solution : PointSolution matrix rhs point) :
    (∀ i, (∑ j, invLower i j * (rhs j).lower) ≤ point i) ∧
      (∀ i, point i ≤ ∑ j, invLower i j * (rhs j).upper) := by
  rcases solution with
    ⟨slope, slope_member, rhsEntry, rhs_member, inverse, inverse_nonneg,
      inverse_left, inverse_right, point_eq⟩
  have slope_lower : ∀ i j, lowerMatrix matrix i j ≤ slope i j :=
    fun i j => (slope_member i j).1
  have slope_upper : ∀ i j, slope i j ≤ upperMatrix matrix i j :=
    fun i j => (slope_member i j).2
  have upper_le : ∀ i j, invUpper i j ≤ inverse i j :=
    inverse_antitone inverse_left upperRight inverse_nonneg invUpper_nonneg
      slope_upper
  have inverse_le : ∀ i j, inverse i j ≤ invLower i j :=
    inverse_antitone lowerLeft inverse_right invLower_nonneg inverse_nonneg
      slope_lower
  have rhs_lower : ∀ i, (rhs i).lower ≤ rhsEntry i :=
    fun i => (rhs_member i).1
  have rhs_upper : ∀ i, rhsEntry i ≤ (rhs i).upper :=
    fun i => (rhs_member i).2
  constructor
  · intro i
    rw [point_eq]
    have step_one : (∑ j, invLower i j * (rhs j).lower) ≤
        ∑ j, inverse i j * (rhs j).lower :=
      matVec_mono_matrix_nonpos rhs_lower_nonpos inverse_le i
    have step_two : (∑ j, inverse i j * (rhs j).lower) ≤
        ∑ j, inverse i j * rhsEntry j :=
      matVec_mono_vector inverse_nonneg rhs_lower i
    linarith
  · intro i
    rw [point_eq]
    calc ∑ j, inverse i j * rhsEntry j
        ≤ ∑ j, inverse i j * (rhs j).upper :=
          matVec_mono_vector inverse_nonneg rhs_upper i
      _ ≤ ∑ j, invLower i j * (rhs j).upper :=
          matVec_mono_matrix rhs_upper_nonneg inverse_le i

/-- Both endpoints `[A_l^-1 b_l, A_l^-1 b_u]` are attained by united
solutions when `0 ∈ b`. -/
theorem hull_zero_member_attained {n : Nat} (matrix : Matrix n n)
    (rhs : Vector n)
    (matrix_proper : ∀ i j, (matrix i j).IsProper)
    (rhs_proper : ∀ j, (rhs j).IsProper)
    {invLower : _root_.Matrix (Fin n) (Fin n) ℚ}
    (invLower_nonneg : ∀ i j, 0 ≤ invLower i j)
    (lowerLeft : invLower * lowerMatrix matrix = 1)
    (lowerRight : lowerMatrix matrix * invLower = 1) :
    PointSolution matrix rhs (fun i => ∑ j, invLower i j * (rhs j).lower) ∧
      PointSolution matrix rhs (fun i => ∑ j, invLower i j * (rhs j).upper) := by
  constructor
  · exact ⟨lowerMatrix matrix, fun i j => ⟨le_rfl, matrix_proper i j⟩,
      fun i => (rhs i).lower, fun i => ⟨le_rfl, rhs_proper i⟩,
      invLower, invLower_nonneg, lowerLeft, lowerRight, rfl⟩
  · exact ⟨lowerMatrix matrix, fun i j => ⟨le_rfl, matrix_proper i j⟩,
      fun i => (rhs i).upper, fun i => ⟨rhs_proper i, le_rfl⟩,
      invLower, invLower_nonneg, lowerLeft, lowerRight, rfl⟩




end

end NonpositiveHullCore

end IntvalpyKernel
