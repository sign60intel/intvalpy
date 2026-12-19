import kernel.KaucherStrictMonotonicity
import kernel.FormalUnitedCore

/-!
Book §10.2, theorem 10.2.3: for a nonnegative proper interval matrix `A` with
`rho(|I - A|) < 1`, the formal solution of `x = (I - A) x + b` is the optimal
outer interval estimate of the united solution set.

This file machine-checks the optimality core over exact rational data:

* `krMul_nonneg_endpoints` and `productAt_nonneg_endpoints`: proposition
  10.2.2, the endpoint formulas of the Kaucher product for nonnegative
  factors;
* `inverse_antitone`: for point matrices `A <= B` with nonnegative inverses,
  `B^-1 <= A^-1`, from the identity `A^-1 - B^-1 = A^-1 (B - A) B^-1`;
* `hull_outer` and `hull_attained`: for a united solution set with
  inverse-nonnegative members and nonnegative right-hand side, the
  componentwise hull is `[A_u^-1 b_l, A_l^-1 b_u]`: every solution lies in
  it, and both endpoints are attained by vertex data.

The identification of this hull with the formal solution of
`x = (I - A) x + b` (existence and uniqueness via `rho(|I - A|) < 1` and
Schroeder's fixed-point theorem) is not claimed.
-/

namespace IntvalpyKernel

namespace NonnegativeHullCore

open BigOperators
open _root_.Matrix
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.ToleranceFunctional (pointInterval)
open _root_.IntvalpyKernel.FormalAECore (productAt Matrix Vector)
open _root_.IntvalpyKernel.FormalAEInnerEstimate (PointVector)
open _root_.IntvalpyKernel.KaucherStrictMonotonicity
  (krMul_lower_eq_of_pos krMul_upper_eq_of_pos)

set_option maxHeartbeats 1000000

noncomputable section

/-! ## Proposition 10.2.2: nonnegative endpoint formulas -/

/-- Proposition 10.2.2: for nonnegative factors the Kaucher product acts on
the endpoints. -/
lemma krMul_nonneg_endpoints {a x : Interval}
    (a_low : 0 ≤ a.lower) (a_up : 0 ≤ a.upper)
    (x_low : 0 ≤ x.lower) (x_up : 0 ≤ x.upper) :
    (krMul a x).lower = a.lower * x.lower ∧
      (krMul a x).upper = a.upper * x.upper := by
  constructor
  · rw [krMul_lower_eq_of_pos a_low a_up, if_pos x_low]
  · rw [krMul_upper_eq_of_pos a_low a_up, if_pos x_up]

/-- Endpoint formulas of the interval matrix-vector product for nonnegative
data. -/
lemma productAt_nonneg_endpoints {m n : Nat} (matrix : Matrix m n)
    (vector : Vector n)
    (matrix_low : ∀ i j, 0 ≤ (matrix i j).lower)
    (matrix_up : ∀ i j, 0 ≤ (matrix i j).upper)
    (vector_low : ∀ j, 0 ≤ (vector j).lower)
    (vector_up : ∀ j, 0 ≤ (vector j).upper) (row : Fin m) :
    (productAt matrix vector row).lower =
      ∑ column, (matrix row column).lower * (vector column).lower ∧
    (productAt matrix vector row).upper =
      ∑ column, (matrix row column).upper * (vector column).upper := by
  constructor
  · show (∑ column, (krMul (matrix row column) (vector column)).lower) = _
    apply Finset.sum_congr rfl
    intro column _
    exact (krMul_nonneg_endpoints (matrix_low row column)
      (matrix_up row column) (vector_low column) (vector_up column)).1
  · show (∑ column, (krMul (matrix row column) (vector column)).upper) = _
    apply Finset.sum_congr rfl
    intro column _
    exact (krMul_nonneg_endpoints (matrix_low row column)
      (matrix_up row column) (vector_low column) (vector_up column)).2

/-! ## Inverse antitonicity -/

/-- A nonnegative point matrix times a vector is monotone in the vector. -/
lemma matVec_mono_vector {m n : Nat} {A : _root_.Matrix (Fin m) (Fin n) ℚ}
    {u v : Fin n → ℚ} (matrix_nonneg : ∀ i j, 0 ≤ A i j)
    (vector_order : ∀ j, u j ≤ v j) :
    ∀ i, (∑ j, A i j * u j) ≤ ∑ j, A i j * v j := by
  intro i
  exact Finset.sum_le_sum (fun j _ =>
    mul_le_mul_of_nonneg_left (vector_order j) (matrix_nonneg i j))

/-- A nonnegative vector makes matrix multiplication monotone in the
matrix. -/
lemma matVec_mono_matrix {m n : Nat} {A B : _root_.Matrix (Fin m) (Fin n) ℚ}
    {u : Fin n → ℚ} (vector_nonneg : ∀ j, 0 ≤ u j)
    (matrix_order : ∀ i j, A i j ≤ B i j) :
    ∀ i, (∑ j, A i j * u j) ≤ ∑ j, B i j * u j := by
  intro i
  exact Finset.sum_le_sum (fun j _ =>
    mul_le_mul_of_nonneg_right (matrix_order i j) (vector_nonneg j))

/-- Inverse antitonicity: if `A <= B` and both have nonnegative inverses,
then `B^-1 <= A^-1`. -/
theorem inverse_antitone {n : Nat}
    {A B invA invB : _root_.Matrix (Fin n) (Fin n) ℚ}
    (leftInverse : invA * A = 1) (rightInverse : B * invB = 1)
    (invA_nonneg : ∀ i j, 0 ≤ invA i j)
    (invB_nonneg : ∀ i j, 0 ≤ invB i j)
    (order : ∀ i j, A i j ≤ B i j) :
    ∀ i j, invB i j ≤ invA i j := by
  have identity : invA - invB = invA * (B - A) * invB := by
    rw [_root_.Matrix.mul_sub, _root_.Matrix.sub_mul,
      _root_.Matrix.mul_assoc invA B invB, rightInverse,
      _root_.Matrix.mul_one, leftInverse, _root_.Matrix.one_mul]
  intro i j
  have entry := congrFun (congrFun identity i) j
  rw [_root_.Matrix.sub_apply, _root_.Matrix.mul_apply] at entry
  have nonneg : 0 ≤ ∑ p, (invA * (B - A)) i p * invB p j := by
    apply Finset.sum_nonneg
    intro p _
    apply mul_nonneg _ (invB_nonneg p j)
    rw [_root_.Matrix.mul_apply]
    apply Finset.sum_nonneg
    intro q _
    exact mul_nonneg (invA_nonneg i q)
      (by rw [_root_.Matrix.sub_apply]; linarith [order q p])
  linarith

/-! ## The componentwise hull of the united solution set -/

/-- Lower endpoint matrix of an interval matrix. -/
def lowerMatrix {m n : Nat} (matrix : Matrix m n) :
    _root_.Matrix (Fin m) (Fin n) ℚ :=
  fun i j => (matrix i j).lower

/-- Upper endpoint matrix of an interval matrix. -/
def upperMatrix {m n : Nat} (matrix : Matrix m n) :
    _root_.Matrix (Fin m) (Fin n) ℚ :=
  fun i j => (matrix i j).upper

/-- A point of the united solution set, together with a slope matrix, a
right-hand side entry and an inverse of the slope with nonnegative entries. -/
def PointSolution {n : Nat} (matrix : Matrix n n) (rhs : Vector n)
    (point : Fin n → ℚ) : Prop :=
  ∃ slope : _root_.Matrix (Fin n) (Fin n) ℚ,
    (∀ i j, Included (pointInterval (slope i j)) (matrix i j)) ∧
    ∃ rhsEntry : Fin n → ℚ,
      (∀ i, Included (pointInterval (rhsEntry i)) (rhs i)) ∧
      ∃ inverse : _root_.Matrix (Fin n) (Fin n) ℚ,
        (∀ i j, 0 ≤ inverse i j) ∧
        inverse * slope = 1 ∧
        slope * inverse = 1 ∧
        point = fun i => ∑ j, inverse i j * rhsEntry j

/-- Every solution lies in the hull `[A_u^-1 b_l, A_l^-1 b_u]`. -/
theorem hull_outer {n : Nat} (matrix : Matrix n n) (rhs : Vector n)
    (rhs_lower_nonneg : ∀ j, 0 ≤ (rhs j).lower)
    (rhs_upper_nonneg : ∀ j, 0 ≤ (rhs j).upper)
    {invLower invUpper : _root_.Matrix (Fin n) (Fin n) ℚ}
    (invLower_nonneg : ∀ i j, 0 ≤ invLower i j)
    (invUpper_nonneg : ∀ i j, 0 ≤ invUpper i j)
    (lowerLeft : invLower * lowerMatrix matrix = 1)
    (upperRight : upperMatrix matrix * invUpper = 1)
    {point : Fin n → ℚ} (solution : PointSolution matrix rhs point) :
    (∀ i, (∑ j, invUpper i j * (rhs j).lower) ≤ point i) ∧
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
    calc (∑ j, invUpper i j * (rhs j).lower)
        ≤ ∑ j, inverse i j * (rhs j).lower :=
          matVec_mono_matrix rhs_lower_nonneg upper_le i
      _ ≤ ∑ j, inverse i j * rhsEntry j :=
          matVec_mono_vector inverse_nonneg rhs_lower i
  · intro i
    rw [point_eq]
    calc (∑ j, inverse i j * rhsEntry j)
        ≤ ∑ j, inverse i j * (rhs j).upper :=
          matVec_mono_vector inverse_nonneg rhs_upper i
      _ ≤ ∑ j, invLower i j * (rhs j).upper :=
          matVec_mono_matrix rhs_upper_nonneg inverse_le i

/-- Both hull endpoints are attained by united solutions. -/
theorem hull_attained {n : Nat} (matrix : Matrix n n) (rhs : Vector n)
    (matrix_proper : ∀ i j, (matrix i j).IsProper)
    (rhs_proper : ∀ j, (rhs j).IsProper)
    {invLower invUpper : _root_.Matrix (Fin n) (Fin n) ℚ}
    (invLower_nonneg : ∀ i j, 0 ≤ invLower i j)
    (invUpper_nonneg : ∀ i j, 0 ≤ invUpper i j)
    (lowerLeft : invLower * lowerMatrix matrix = 1)
    (lowerRight : lowerMatrix matrix * invLower = 1)
    (upperLeft : invUpper * upperMatrix matrix = 1)
    (upperRight : upperMatrix matrix * invUpper = 1) :
    PointSolution matrix rhs (fun i => ∑ j, invUpper i j * (rhs j).lower) ∧
      PointSolution matrix rhs (fun i => ∑ j, invLower i j * (rhs j).upper) := by
  constructor
  · refine ⟨upperMatrix matrix, ?_, fun i => (rhs i).lower, ?_,
      invUpper, invUpper_nonneg, upperLeft, upperRight, rfl⟩
    · intro i j
      exact ⟨matrix_proper i j, le_rfl⟩
    · intro i
      exact ⟨le_rfl, rhs_proper i⟩
  · refine ⟨lowerMatrix matrix, ?_, fun i => (rhs i).upper, ?_,
      invLower, invLower_nonneg, lowerLeft, lowerRight, rfl⟩
    · intro i j
      exact ⟨le_rfl, matrix_proper i j⟩
    · intro i
      exact ⟨rhs_proper i, le_rfl⟩

end

end NonnegativeHullCore

end IntvalpyKernel
