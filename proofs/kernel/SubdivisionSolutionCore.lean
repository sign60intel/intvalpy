import kernel.KrawczykExistenceCore

/-!
Chapter 9, theorem 9.4.1 (subdivision methods for solution sets): the
sequence of leading estimates converges from below to `min { x_nu | x in Xi }`.

The book's proof combines proposition 3.6.1 (the estimate `Omega(Q)` is a
lower bound for `x_nu` on `Xi`), the lower semicontinuity of `Omega` on its
domain (proposition 9.4.1, under the condition (NZ)), the compactness of
`Xi` and the uniform continuity of `Omega` on the compact domain.

This file machine-checks the rational discrete kernel of the method:

* `SolutionIn`: a point solution of the interval system together with the
  memberships `point in box`, `slope in matrix`, `rhs entry in rhs` and the
  equation `slope * point = rhs entry`;
* `zero_mem_of_solution`: every point solution puts zero in the interval
  residual `A box - b` of every row (the interval exclusion test);
* `not_solution_of_excluded`: a row whose residual does not contain zero
  excludes every solution from the box;
* `splitLeft`, `splitRight`: the two children of a box split at a cut;
* `solution_in_child`: a solution of the parent is a solution of one of the
  two children;
* `solution_in_surviving_child`: if the left child is excluded, every
  solution of the parent is a solution of the right child.

The convergence of the leading estimates to the minimum over the solution set
(real completeness, lower semicontinuity of `Omega`, compactness and uniform
continuity) is the external part of theorem 9.4.1 and is not claimed.
-/

namespace IntvalpyKernel

namespace SubdivisionSolutionCore

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.ToleranceFunctional (pointInterval)
open _root_.IntvalpyKernel.FormalAECore
  (productAt Matrix Vector containsZero)
open _root_.IntvalpyKernel.FormalAEInnerEstimate (PointVector)
open _root_.IntvalpyKernel.KrawczykExistenceCore
  (row_membership included_sub)

set_option maxHeartbeats 1000000

noncomputable section

/-- A point solution of an interval linear system, with the memberships that
witness it: the point is in the box, the slope is a member of the interval
matrix, the right-hand side entry is a member of the interval right-hand side,
and the slope equation holds at the point. -/
def SolutionIn {m n : Nat} (matrix : Matrix m n) (rhs : Vector m)
    (box : Vector n) (point : Fin n → ℚ) : Prop :=
  (∀ column, Included (PointVector point column) (box column)) ∧
    ∃ slope : Fin m → Fin n → ℚ,
      (∀ row column,
        Included (PointVector (slope row) column) (matrix row column)) ∧
      ∃ rhsEntry : Fin m → ℚ,
        (∀ row, Included (PointVector rhsEntry row) (rhs row)) ∧
        ∀ row, ∑ column, slope row column * point column = rhsEntry row

/-- A point contained in an interval puts zero there in the Kaucher
inclusion order. -/
lemma containsZero_of_mem_zero {value : Interval}
    (member : Included (pointInterval 0) value) : containsZero value :=
  ⟨le_trans (min_le_left _ _) member.1,
    le_trans member.2 (le_max_right _ _)⟩

/-- Interval subtraction contains differences of members. -/
lemma included_difference {innerLeft outerLeft innerRight outerRight : Interval}
    (left : Included innerLeft outerLeft)
    (right : Included innerRight outerRight) :
    Included (sub innerLeft innerRight) (sub outerLeft outerRight) :=
  included_sub left right

/-- Every point solution puts zero in the interval residual of every row. -/
theorem zero_mem_of_solution {m n : Nat} {matrix : Matrix m n}
    {rhs : Vector m} {box : Vector n} {point : Fin n → ℚ}
    (solution : SolutionIn matrix rhs box point) (row : Fin m) :
    containsZero (sub (productAt matrix box row) (rhs row)) := by
  rcases solution with
    ⟨point_member, slope, slope_member, rhsEntry, rhs_member, equation⟩
  have product_member := row_membership (rowIntervals := matrix row)
    (rowEntries := slope row) (point := point) (box := box)
    (fun column => slope_member row column) point_member
  have difference := included_difference product_member (rhs_member row)
  have zero_eq : ∑ column, slope row column * point column - rhsEntry row = 0 := by
    rw [equation row]
    ring
  apply containsZero_of_mem_zero
  have combined := difference
  rw [show sub (pointInterval (∑ column, slope row column * point column))
        (pointInterval (rhsEntry row)) =
      pointInterval (∑ column, slope row column * point column - rhsEntry row)
      from rfl,
    zero_eq] at combined
  exact combined

/-- A row whose interval residual does not contain zero excludes every
solution from the box. -/
theorem not_solution_of_excluded {m n : Nat} {matrix : Matrix m n}
    {rhs : Vector m} {box : Vector n} {point : Fin n → ℚ}
    (excluded : ∃ row,
      ¬ containsZero (sub (productAt matrix box row) (rhs row))) :
    ¬ SolutionIn matrix rhs box point := by
  rintro solution
  obtain ⟨row, not_zero⟩ := excluded
  exact not_zero (zero_mem_of_solution solution row)

/-- Left child of a box split at a cut in one coordinate. -/
def splitLeft {n : Nat} (box : Vector n) (coordinate : Fin n) (cut : ℚ) :
    Vector n :=
  fun index => if index = coordinate then ⟨(box index).lower, cut⟩ else box index

/-- Right child of a box split at a cut in one coordinate. -/
def splitRight {n : Nat} (box : Vector n) (coordinate : Fin n) (cut : ℚ) :
    Vector n :=
  fun index => if index = coordinate then ⟨cut, (box index).upper⟩ else box index

/-- A solution of the parent box is a solution of one of its two children. -/
theorem solution_in_child {m n : Nat} {matrix : Matrix m n}
    {rhs : Vector m} {box : Vector n} {point : Fin n → ℚ}
    (solution : SolutionIn matrix rhs box point) (coordinate : Fin n)
    {cut : ℚ} (cut_low : (box coordinate).lower ≤ cut)
    (cut_up : cut ≤ (box coordinate).upper) :
    SolutionIn matrix rhs (splitLeft box coordinate cut) point ∨
      SolutionIn matrix rhs (splitRight box coordinate cut) point := by
  rcases solution with
    ⟨point_member, slope, slope_member, rhsEntry, rhs_member, equation⟩
  have value_member := point_member coordinate
  rcases le_total (point coordinate) cut with below | above
  · refine Or.inl ⟨?_, slope, slope_member, rhsEntry, rhs_member, equation⟩
    intro index
    have member := point_member index
    by_cases same : index = coordinate
    · subst same
      show Included (PointVector point index)
        (if index = index then ⟨(box index).lower, cut⟩ else box index)
      rw [if_pos rfl]
      exact ⟨member.1, below⟩
    · show Included (PointVector point index)
        (if index = coordinate then ⟨(box index).lower, cut⟩ else box index)
      rw [if_neg same]
      exact member
  · refine Or.inr ⟨?_, slope, slope_member, rhsEntry, rhs_member, equation⟩
    intro index
    have member := point_member index
    by_cases same : index = coordinate
    · subst same
      show Included (PointVector point index)
        (if index = index then ⟨cut, (box index).upper⟩ else box index)
      rw [if_pos rfl]
      exact ⟨above, member.2⟩
    · show Included (PointVector point index)
        (if index = coordinate then ⟨cut, (box index).upper⟩ else box index)
      rw [if_neg same]
      exact member

/-- If the left child is excluded by the interval residual test, every
solution of the parent is a solution of the right child. -/
theorem solution_in_surviving_child {m n : Nat} {matrix : Matrix m n}
    {rhs : Vector m} {box : Vector n} {point : Fin n → ℚ}
    (solution : SolutionIn matrix rhs box point) (coordinate : Fin n)
    {cut : ℚ} (cut_low : (box coordinate).lower ≤ cut)
    (cut_up : cut ≤ (box coordinate).upper)
    (left_excluded : ∃ row,
      ¬ containsZero (sub (productAt matrix (splitLeft box coordinate cut) row)
        (rhs row))) :
    SolutionIn matrix rhs (splitRight box coordinate cut) point := by
  rcases solution_in_child solution coordinate cut_low cut_up with left | right
  · exact absurd left (not_solution_of_excluded left_excluded)
  · exact right

end

end SubdivisionSolutionCore

end IntvalpyKernel
