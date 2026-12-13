import kernel.Basic
import kernel.ToleranceFunctional

/-!
Book §6.2: the row-vertex description (6.12) of the tolerance solution set.

For a proper rational interval matrix `A`, a rational interval right-hand
side `b` and a point `x`, theorem 6.2.1 of the book states

`Ξtol(A, b) = ∩_i ∩_{a ∈ vert A_i:} { x | b_i.lower ≤ a x ≤ b_i.upper }`,

where `vert A_i:` is the finite set of point rows obtained by choosing one
endpoint of every entry of the `i`-th interval row.  This file
machine-checks the equivalence over finite rational data and proper
interval rows.  The matrix-vertex form (6.10), polyhedrality of the
solution set, boundedness (§6.3), Rohn's linear-programming representation
(6.13), solution enumeration and any binary64/compiled execution are not
claimed.
-/

namespace IntvalpyKernel

namespace ToleranceRowVertex

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.ToleranceFunctional

set_option maxHeartbeats 800000

/-- A point row is a vertex of an interval row when every entry is one of
the two endpoints of the corresponding interval entry. -/
def IsVertexRow {n : Nat} (row : Fin n → Interval) (vertex : Fin n → ℚ) : Prop :=
  ∀ column, vertex column = (row column).lower ∨ vertex column = (row column).upper

/-- The vertex selected by the sign of a point for the lower endpoint of a
row product: lower entry endpoints for nonnegative coordinates. -/
def lowerVertex {n : Nat} (row : Fin n → Interval) (point : Fin n → ℚ) : Fin n → ℚ :=
  fun column => if 0 ≤ point column then (row column).lower else (row column).upper

/-- The vertex selected by the sign of a point for the upper endpoint of a
row product. -/
def upperVertex {n : Nat} (row : Fin n → Interval) (point : Fin n → ℚ) : Fin n → ℚ :=
  fun column => if 0 ≤ point column then (row column).upper else (row column).lower

lemma isVertexRow_lowerVertex {n : Nat} (row : Fin n → Interval) (point : Fin n → ℚ) :
    IsVertexRow row (lowerVertex row point) := by
  intro column
  unfold lowerVertex
  by_cases hnonnegative : 0 ≤ point column
  · rw [ite_eq_left hnonnegative]
    exact Or.inl rfl
  · rw [ite_eq_right hnonnegative]
    exact Or.inr rfl

lemma isVertexRow_upperVertex {n : Nat} (row : Fin n → Interval) (point : Fin n → ℚ) :
    IsVertexRow row (upperVertex row point) := by
  intro column
  unfold upperVertex
  by_cases hnonnegative : 0 ≤ point column
  · rw [ite_eq_left hnonnegative]
    exact Or.inr rfl
  · rw [ite_eq_right hnonnegative]
    exact Or.inl rfl

lemma min_mul_eq {entryLower entryUpper value : ℚ} (proper : entryLower ≤ entryUpper) :
    min (entryLower * value) (entryUpper * value) =
      (if 0 ≤ value then entryLower else entryUpper) * value := by
  by_cases hnonnegative : 0 ≤ value
  · rw [ite_eq_left hnonnegative]
    exact min_eq_left (mul_le_mul_of_nonneg_right proper hnonnegative)
  · have hnonpositive : value ≤ 0 := le_of_lt (lt_of_not_ge hnonnegative)
    rw [ite_eq_right hnonnegative]
    exact min_eq_right (mul_le_mul_of_nonpos_right proper hnonpositive)

lemma max_mul_eq {entryLower entryUpper value : ℚ} (proper : entryLower ≤ entryUpper) :
    max (entryLower * value) (entryUpper * value) =
      (if 0 ≤ value then entryUpper else entryLower) * value := by
  by_cases hnonnegative : 0 ≤ value
  · rw [ite_eq_left hnonnegative]
    exact max_eq_right (mul_le_mul_of_nonneg_right proper hnonnegative)
  · have hnonpositive : value ≤ 0 := le_of_lt (lt_of_not_ge hnonnegative)
    rw [ite_eq_right hnonnegative]
    exact max_eq_left (mul_le_mul_of_nonpos_right proper hnonpositive)

lemma rowProduct_lower_eq {m n : Nat} (matrix : Fin (m + 1) → Fin n → Interval)
    (point : Fin n → ℚ) (row : Fin (m + 1))
    (proper : ∀ column, (matrix row column).IsProper) :
    (rowProduct matrix point row).lower =
      ∑ column, lowerVertex (matrix row) point column * point column := by
  show (∑ column,
      standardLower (matrix row column) (pointInterval (point column))) =
    ∑ column, lowerVertex (matrix row) point column * point column
  apply Finset.sum_congr rfl
  intro column _
  rw [standardLower_pointInterval, min_mul_eq (proper column)]
  rfl

lemma rowProduct_upper_eq {m n : Nat} (matrix : Fin (m + 1) → Fin n → Interval)
    (point : Fin n → ℚ) (row : Fin (m + 1))
    (proper : ∀ column, (matrix row column).IsProper) :
    (rowProduct matrix point row).upper =
      ∑ column, upperVertex (matrix row) point column * point column := by
  show (∑ column,
      standardUpper (matrix row column) (pointInterval (point column))) =
    ∑ column, upperVertex (matrix row) point column * point column
  apply Finset.sum_congr rfl
  intro column _
  rw [standardUpper_pointInterval, max_mul_eq (proper column)]
  rfl

/-- Theorem 6.2.1 (row-vertex description, book (6.12)): a point lies in the
tolerance solution set exactly when every vertex row of every interval row
satisfies the two-sided bound of the right-hand side. -/
theorem tolerance_row_vertex_iff {m n : Nat}
    (matrix : Fin (m + 1) → Fin n → Interval) (rhs : Fin (m + 1) → Interval)
    (point : Fin n → ℚ) (proper_matrix : ∀ i j, (matrix i j).IsProper) :
    toleranceMember matrix rhs point ↔
      ∀ row vertex, IsVertexRow (matrix row) vertex →
        (rhs row).lower ≤ ∑ column, vertex column * point column ∧
          ∑ column, vertex column * point column ≤ (rhs row).upper := by
  constructor
  · intro hmember row vertex hvertex
    have hrow := hmember row
    constructor
    · have hlow : (rhs row).lower ≤ (rowProduct matrix point row).lower := hrow.1
      have hsum : (rowProduct matrix point row).lower ≤
          ∑ column, vertex column * point column := by
        show (∑ column,
            standardLower (matrix row column) (pointInterval (point column))) ≤
          ∑ column, vertex column * point column
        apply Finset.sum_le_sum
        intro column _
        rw [standardLower_pointInterval]
        rcases hvertex column with h | h
        · rw [h]
          exact min_le_left _ _
        · rw [h]
          exact min_le_right _ _
      linarith
    · have hupper : (rowProduct matrix point row).upper ≤ (rhs row).upper := hrow.2
      have hsum : ∑ column, vertex column * point column ≤
          (rowProduct matrix point row).upper := by
        show ∑ column, vertex column * point column ≤
          ∑ column,
            standardUpper (matrix row column) (pointInterval (point column))
        apply Finset.sum_le_sum
        intro column _
        rw [standardUpper_pointInterval]
        rcases hvertex column with h | h
        · rw [h]
          exact le_max_left _ _
        · rw [h]
          exact le_max_right _ _
      linarith
  · intro hvertex_bounds row
    constructor
    · have hbound := (hvertex_bounds row (lowerVertex (matrix row) point)
        (isVertexRow_lowerVertex (matrix row) point)).1
      rw [rowProduct_lower_eq matrix point row (proper_matrix row)]
      exact hbound
    · have hbound := (hvertex_bounds row (upperVertex (matrix row) point)
        (isVertexRow_upperVertex (matrix row) point)).2
      rw [rowProduct_upper_eq matrix point row (proper_matrix row)]
      exact hbound

end ToleranceRowVertex

end IntvalpyKernel
