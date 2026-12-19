import kernel.FormalAEInnerEstimate
import kernel.CenteredInnerCore

/-!
Book §11.2, theorem 11.2.1: a proper formal solution `x*` of the dualization
system `(dual A) x = b` is an inner estimate of the united solution set,
`x* ⊆ Xi_uni(A, b)`.

The book proves it through the characterization (11.5) of point solutions

`x ∈ Xi_uni(A, b)  ⇔  (dual A) x ⊆ b`

and monotonicity of the Kaucher arithmetic operations.

This file machine-checks both steps for a proper interval matrix `A`, a
proper right-hand side `b` and a proper formal solution box `x*`:

* `intersect_iff_dual_included`: a proper interval and another proper
  interval intersect iff the dual of the first is included in the second;
* `united_member_iff`: a point lies in the united solution set (some member
  matrix and member right-hand side solve the system) iff every row of the
  dual row product is included in the right-hand side, using
  `rowSum_mem_iff` for the range of the interval row product;
* `productAt_dual_point`: the Kaucher product of the dual matrix at a point
  vector is the dual of the classical row product;
* `included_productAt_of_point`: Kaucher products are inclusion monotone in
  the right argument;
* `formal_solution_subset_united`: if `(dual A) x* = b` row by row, then
  every point of `x*` lies in `Xi_uni(A, b)`, i.e. `x* ⊆ Xi_uni(A, b)`.

The existence of a formal solution, its computation, and the case of
improper source data are not claimed.  The statement is over finite rational
intervals only.
-/

namespace IntvalpyKernel

namespace FormalUnited

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.AeCharacterization
  (MatrixMember VectorMember rowSum rowSum_mem_iff rowSum_proper
    rowSum_lower_eq rowSum_upper_eq linear_sum_bounds_holds)
open _root_.IntvalpyKernel.CenteredInner (UnitedMember)
open _root_.IntvalpyKernel.FormalAEInnerEstimate
  (PointVector included_krMul_of_right productAt_point_eq_kaucherRowSum)
open _root_.IntvalpyKernel.FormalAECore (productAt)
open _root_.IntvalpyKernel.ToleranceFunctional (pointInterval)

set_option maxHeartbeats 1000000

noncomputable section

/-- Entrywise dual of an interval matrix. -/
def dualMatrix {m n : Nat} (matrix : Fin m → Fin n → Interval) :
    Fin m → Fin n → Interval :=
  fun row column => dual (matrix row column)

/-- The interval row product is proper. -/
lemma rowSum_isProper {n : Nat} (row : Fin n → Interval) (point : Fin n → ℚ) :
    (rowSum row point).IsProper :=
  rowSum_proper row point

/-- A proper interval intersects another proper interval exactly when the
dual of the first is included in the second. -/
lemma intersect_iff_dual_included {outer rhs : Interval}
    (outer_proper : outer.IsProper) (rhs_proper : rhs.IsProper) :
    (∃ value : ℚ, outer.lower ≤ value ∧ value ≤ outer.upper ∧
        rhs.lower ≤ value ∧ value ≤ rhs.upper) ↔
      Included (dual outer) rhs := by
  constructor
  · rintro ⟨value, outer_low, outer_up, rhs_low, rhs_up⟩
    constructor
    · show rhs.lower ≤ outer.upper
      linarith
    · show outer.lower ≤ rhs.upper
      linarith
  · rintro ⟨rhs_le_upper, lower_le_rhs⟩
    refine ⟨max outer.lower rhs.lower, le_max_left _ _, ?_, le_max_right _ _, ?_⟩
    · exact max_le outer_proper rhs_le_upper
    · exact max_le lower_le_rhs rhs_proper

/-- Row form of (11.5): a point solves one interval equation for some member
row and member right-hand side iff the dual row product is included in the
right-hand side. -/
lemma united_row_iff {n : Nat} (row : Fin n → Interval) (rhs_row : Interval)
    (row_proper : ∀ column, (row column).IsProper)
    (rhs_proper : rhs_row.IsProper) (point : Fin n → ℚ) :
    (∃ entry : Fin n → ℚ, (∀ column, (row column).lower ≤ entry column ∧
        entry column ≤ (row column).upper) ∧
      ∃ rhs_value : ℚ, rhs_row.lower ≤ rhs_value ∧
        rhs_value ≤ rhs_row.upper ∧
        ∑ column, entry column * point column = rhs_value) ↔
      Included (dual (rowSum row point)) rhs_row := by
  constructor
  · rintro ⟨entry, member, rhs_value, rhs_low, rhs_up, value_eq⟩
    have bounds := linear_sum_bounds_holds row point entry member
    have commuted : (∑ column, entry column * point column) =
        ∑ column, point column * entry column := by
      apply Finset.sum_congr rfl
      intro column _
      ring
    constructor
    · show rhs_row.lower ≤ (rowSum row point).upper
      rw [rowSum_upper_eq]
      calc rhs_row.lower ≤ rhs_value := rhs_low
        _ = ∑ column, entry column * point column := value_eq.symm
        _ = ∑ column, point column * entry column := commuted
        _ ≤ ∑ column, max (point column * (row column).lower)
              (point column * (row column).upper) := bounds.2
    · show (rowSum row point).lower ≤ rhs_row.upper
      rw [rowSum_lower_eq]
      calc ∑ column, min (point column * (row column).lower)
            (point column * (row column).upper)
          ≤ ∑ column, point column * entry column := bounds.1
        _ = ∑ column, entry column * point column := commuted.symm
        _ = rhs_value := value_eq
        _ ≤ rhs_row.upper := rhs_up
  · intro included
    obtain ⟨value, sum_low, sum_up, rhs_low, rhs_up⟩ :=
      (intersect_iff_dual_included (rowSum_isProper row point) rhs_proper).mpr
        included
    obtain ⟨entry, member, entry_eq⟩ :=
      (rowSum_mem_iff row point row_proper value).mpr ⟨sum_low, sum_up⟩
    exact ⟨entry, member, value, rhs_low, rhs_up, entry_eq⟩

/-- Theorem 11.2.1's step (11.5): point membership in the united solution set
is the Kaucher inclusion of the dual row products. -/
theorem united_member_iff {m n : Nat} (matrix : Fin m → Fin n → Interval)
    (rhs : Fin m → Interval) (point : Fin n → ℚ)
    (matrix_proper : ∀ row column, (matrix row column).IsProper)
    (rhs_proper : ∀ row, (rhs row).IsProper) :
    UnitedMember matrix rhs point ↔
      ∀ row, Included (dual (rowSum (matrix row) point)) (rhs row) := by
  unfold UnitedMember
  constructor
  · rintro ⟨point_matrix, matrix_member, point_rhs, rhs_member, product_eq⟩
    intro row
    apply (united_row_iff (matrix row) (rhs row) (matrix_proper row)
      (rhs_proper row) point).mp
    refine ⟨point_matrix row, fun column => matrix_member row column,
      point_rhs row, (rhs_member row).1, (rhs_member row).2, ?_⟩
    show (∑ column, point_matrix row column * point column) = point_rhs row
    rw [← product_eq]
    rfl
  · intro rows
    choose entry member rhs_value rhs_low rhs_up value_eq using fun row =>
      (united_row_iff (matrix row) (rhs row) (matrix_proper row)
        (rhs_proper row) point).mpr (rows row)
    exact ⟨entry, member, rhs_value, fun row => ⟨rhs_low row, rhs_up row⟩,
      funext value_eq⟩

/-- The Kaucher product of the dual matrix at a point vector is the dual of
the classical row product. -/
lemma productAt_dual_point {m n : Nat} (matrix : Fin m → Fin n → Interval)
    (matrix_proper : ∀ row column, (matrix row column).IsProper)
    (point : Fin n → ℚ) (row : Fin m) :
    productAt (dualMatrix matrix) (PointVector point) row =
      dual (rowSum (matrix row) point) := by
  rw [productAt_point_eq_kaucherRowSum]
  ext
  · show (∑ column,
        (if 0 ≤ point column then (dual (matrix row column)).lower
          else (dual (matrix row column)).upper) * point column) =
      (dual (rowSum (matrix row) point)).lower
    show (∑ column,
        (if 0 ≤ point column then (matrix row column).upper
          else (matrix row column).lower) * point column) =
      (rowSum (matrix row) point).upper
    rw [rowSum_upper_eq]
    apply Finset.sum_congr rfl
    intro column _
    by_cases nonnegative : 0 ≤ point column
    · rw [if_pos nonnegative]
      have ordered : point column * (matrix row column).lower ≤
          point column * (matrix row column).upper :=
        mul_le_mul_of_nonneg_left (matrix_proper row column) nonnegative
      rw [max_eq_right ordered]
      ring
    · rw [if_neg nonnegative]
      have ordered : point column * (matrix row column).upper ≤
          point column * (matrix row column).lower :=
        mul_le_mul_of_nonpos_left (matrix_proper row column) (le_of_not_ge nonnegative)
      rw [max_eq_left ordered]
      ring
  · show (∑ column,
        (if 0 ≤ point column then (dual (matrix row column)).upper
          else (dual (matrix row column)).lower) * point column) =
      (dual (rowSum (matrix row) point)).upper
    show (∑ column,
        (if 0 ≤ point column then (matrix row column).lower
          else (matrix row column).upper) * point column) =
      (rowSum (matrix row) point).lower
    rw [rowSum_lower_eq]
    apply Finset.sum_congr rfl
    intro column _
    by_cases nonnegative : 0 ≤ point column
    · rw [if_pos nonnegative]
      have ordered : point column * (matrix row column).lower ≤
          point column * (matrix row column).upper :=
        mul_le_mul_of_nonneg_left (matrix_proper row column) nonnegative
      rw [min_eq_left ordered]
      ring
    · rw [if_neg nonnegative]
      have ordered : point column * (matrix row column).upper ≤
          point column * (matrix row column).lower :=
        mul_le_mul_of_nonpos_left (matrix_proper row column) (le_of_not_ge nonnegative)
      rw [min_eq_right ordered]
      ring

/-- Inclusion of interval sums from inclusion of the terms. -/
lemma included_interval_sum {n : Nat} {left right : Fin n → Interval}
    (included : ∀ index, Included (left index) (right index)) :
    Included ⟨∑ index, (left index).lower, ∑ index, (left index).upper⟩
      ⟨∑ index, (right index).lower, ∑ index, (right index).upper⟩ :=
  ⟨Finset.sum_le_sum (fun index _ => (included index).1),
    Finset.sum_le_sum (fun index _ => (included index).2)⟩

/-- Kaucher products are inclusion monotone in the right argument. -/
lemma included_productAt_of_point {m n : Nat} (matrix : Fin m → Fin n → Interval)
    (solution : Fin n → Interval) (point : Fin n → ℚ)
    (within : ∀ index, (solution index).lower ≤ point index ∧
      point index ≤ (solution index).upper)
    (row : Fin m) :
    Included (productAt matrix (PointVector point) row)
      (productAt matrix solution row) :=
  included_interval_sum (fun column =>
    included_krMul_of_right
      (inner := PointVector point column) (outer := solution column)
      ⟨within column |>.1, within column |>.2⟩)

/-- Book theorem 11.2.1: a proper formal solution of `(dual A) x = b` is an
inner estimate of the united solution set. -/
theorem formal_solution_subset_united {m n : Nat}
    (matrix : Fin m → Fin n → Interval) (rhs : Fin m → Interval)
    (solution : Fin n → Interval)
    (matrix_proper : ∀ row column, (matrix row column).IsProper)
    (rhs_proper : ∀ row, (rhs row).IsProper)
    (formal : ∀ row, productAt (dualMatrix matrix) solution row = rhs row) :
    ∀ point : Fin n → ℚ,
      (∀ index, (solution index).lower ≤ point index ∧
        point index ≤ (solution index).upper) →
      UnitedMember matrix rhs point := by
  intro point within
  rw [united_member_iff matrix rhs point matrix_proper rhs_proper]
  intro row
  have monotone := included_productAt_of_point (dualMatrix matrix) solution
    point within row
  rw [formal row] at monotone
  rwa [show productAt (dualMatrix matrix) (PointVector point) row =
    dual (rowSum (matrix row) point) from
      productAt_dual_point matrix matrix_proper point row] at monotone

end

end FormalUnited

end IntvalpyKernel
