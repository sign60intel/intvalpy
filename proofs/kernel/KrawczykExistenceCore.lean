import kernel.FormalUnitedCore
import kernel.FormalNewtonInclusionCore

/-!
Chapter 8, proposition 8.3.2: if `K(X, x~) included X` and the preconditioner
`Lambda` is nonsingular, then the box `X` contains a solution of `F(x) = 0`.

The book proves this with Brouwer's fixed-point theorem: the Newton map
`Phi(x) = x - Lambda F(x)` maps `X` into itself, so it has a fixed point
`x*` in `X`, and `x* = x* - Lambda F(x*)` with nonsingular `Lambda` forces
`F(x*) = 0`.

This file machine-checks the rational algebraic part:

* `row_membership`: point data contained in an interval row and an interval
  vector lie in the interval row product (the inclusion
  `{Phi(x) | x in X} included K(X, x~)` for the Krawczyk operator);
* `newton_step_mem_box`: when the Krawczyk operator is contained in the box,
  the Newton step `Phi(x)` of every `x in X` (with the slope identity
  `F(x) - F(x~) = S' (x - x~)`, `S'` a member of the slope matrix) lies in
  the box;
* `Separating`, `fixed_point_yields_zero`: a fixed point of `Phi` under a
  separating preconditioner is a zero of `F`.

The existence of the fixed point itself (Brouwer) is the external
hypothesis of the position and is not claimed.
-/

namespace IntvalpyKernel

namespace KrawczykExistenceCore

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.ToleranceFunctional (pointInterval)
open _root_.IntvalpyKernel.FormalAECore (productAt Matrix Vector)
open _root_.IntvalpyKernel.FormalAEInnerEstimate
  (PointVector Included_trans included_krMul_of_left included_krMul_of_right
    krMul_point_lower krMul_point_upper productAt_point_eq_kaucherRowSum)
open _root_.IntvalpyKernel.AeKaucher (kaucherRowSum)
open _root_.IntvalpyKernel.FormalNewtonInclusion (identityRow)

set_option maxHeartbeats 1000000

noncomputable section

/-- The Kaucher row product of singleton entries at a point is the point
interval of the ordinary scalar product. -/
lemma kaucherRowSum_point {n : Nat} (entries point : Fin n → ℚ) :
    kaucherRowSum (fun column => pointInterval (entries column)) point =
      pointInterval (∑ column, entries column * point column) := by
  ext <;> simp [kaucherRowSum, pointInterval]

/-- The Kaucher row product is inclusion monotone in the row entries. -/
lemma kaucherRowSum_mono {n : Nat} {left right : Fin n → Interval}
    (within : ∀ column, Included (left column) (right column)) (point : Fin n → ℚ) :
    Included (kaucherRowSum left point) (kaucherRowSum right point) := by
  constructor
  · show (∑ column, (if 0 ≤ point column then (right column).lower
        else (right column).upper) * point column) ≤
      ∑ column, (if 0 ≤ point column then (left column).lower
        else (left column).upper) * point column
    apply Finset.sum_le_sum
    intro column _
    by_cases nonnegative : 0 ≤ point column
    · rw [if_pos nonnegative, if_pos nonnegative]
      exact mul_le_mul_of_nonneg_right (within column).1 nonnegative
    · rw [if_neg nonnegative, if_neg nonnegative]
      exact mul_le_mul_of_nonpos_right (within column).2
        (le_of_lt (not_le.mp nonnegative))
  · show (∑ column, (if 0 ≤ point column then (left column).upper
        else (left column).lower) * point column) ≤
      ∑ column, (if 0 ≤ point column then (right column).upper
        else (right column).lower) * point column
    apply Finset.sum_le_sum
    intro column _
    by_cases nonnegative : 0 ≤ point column
    · rw [if_pos nonnegative, if_pos nonnegative]
      exact mul_le_mul_of_nonneg_right (within column).2 nonnegative
    · rw [if_neg nonnegative, if_neg nonnegative]
      exact mul_le_mul_of_nonpos_right (within column).1
        (le_of_lt (not_le.mp nonnegative))

/-- Point data contained in an interval row and an interval vector lie in the
interval row product.  This is the inclusion `{Phi(x) | x in X} included
K(X, x~)` for a single row. -/
theorem row_membership {n : Nat} (rowIntervals : Fin n → Interval)
    (rowEntries point : Fin n → ℚ) (box : Vector n)
    (row_member : ∀ column,
      Included (pointInterval (rowEntries column)) (rowIntervals column))
    (point_member : ∀ column,
      Included (pointInterval (point column)) (box column)) :
    Included
      (pointInterval (∑ column, rowEntries column * point column))
      ⟨∑ column, (krMul (rowIntervals column) (box column)).lower,
        ∑ column, (krMul (rowIntervals column) (box column)).upper⟩ := by
  have step_one : Included
      (kaucherRowSum (fun column => pointInterval (rowEntries column)) point)
      (kaucherRowSum rowIntervals point) :=
    kaucherRowSum_mono row_member point
  have step_two : Included (kaucherRowSum rowIntervals point)
      ⟨∑ column, (krMul (rowIntervals column) (box column)).lower,
        ∑ column, (krMul (rowIntervals column) (box column)).upper⟩ := by
    constructor
    · show (∑ column, (krMul (rowIntervals column) (box column)).lower) ≤
        ∑ column, (if 0 ≤ point column then (rowIntervals column).lower
          else (rowIntervals column).upper) * point column
      have inner : ∑ column, (if 0 ≤ point column then (rowIntervals column).lower
          else (rowIntervals column).upper) * point column =
          ∑ column,
            (krMul (rowIntervals column) (pointInterval (point column))).lower := by
        apply Finset.sum_congr rfl
        intro column _
        rw [krMul_point_lower]
        by_cases nonnegative : 0 ≤ point column <;> simp [nonnegative]
      rw [inner]
      exact Finset.sum_le_sum
        (fun column _ => (included_krMul_of_right (point_member column)).1)
    · show (∑ column, (if 0 ≤ point column then (rowIntervals column).upper
          else (rowIntervals column).lower) * point column) ≤
        ∑ column, (krMul (rowIntervals column) (box column)).upper
      have inner : ∑ column, (if 0 ≤ point column then (rowIntervals column).upper
          else (rowIntervals column).lower) * point column =
          ∑ column,
            (krMul (rowIntervals column) (pointInterval (point column))).upper := by
        apply Finset.sum_congr rfl
        intro column _
        rw [krMul_point_upper]
        by_cases nonnegative : 0 ≤ point column <;> simp [nonnegative]
      rw [inner]
      exact Finset.sum_le_sum
        (fun column _ => (included_krMul_of_right (point_member column)).2)
  have chain := Included_trans step_one step_two
  rwa [kaucherRowSum_point] at chain

/-- Kaucher inclusion is reflexive. -/
lemma Included_refl (interval : Interval) : Included interval interval :=
  ⟨le_rfl, le_rfl⟩

/-- Kaucher difference is inclusion monotone. -/
lemma included_sub {innerLeft outerLeft innerRight outerRight : Interval}
    (left : Included innerLeft outerLeft)
    (right : Included innerRight outerRight) :
    Included (sub innerLeft innerRight) (sub outerLeft outerRight) := by
  rcases left with ⟨leftLow, leftUp⟩
  rcases right with ⟨rightLow, rightUp⟩
  exact ⟨by simp only [sub]; linarith, by simp only [sub]; linarith⟩

/-- Kaucher addition is inclusion monotone. -/
lemma included_add {innerLeft outerLeft innerRight outerRight : Interval}
    (left : Included innerLeft outerLeft)
    (right : Included innerRight outerRight) :
    Included (add innerLeft innerRight) (add outerLeft outerRight) := by
  rcases left with ⟨leftLow, leftUp⟩
  rcases right with ⟨rightLow, rightUp⟩
  exact ⟨by simp only [add]; linarith, by simp only [add]; linarith⟩

/-- A rational square matrix is separating when it annihilates only the zero
vector. -/
def Separating {n : Nat} (matrix : Fin n → Fin n → ℚ) : Prop :=
  ∀ vector : Fin n → ℚ,
    (∀ row, ∑ column, matrix row column * vector column = 0) → vector = 0

/-- A separating matrix annihilates only the zero vector. -/
lemma eq_zero_of_separating {n : Nat} {matrix : Fin n → Fin n → ℚ}
    (separating : Separating matrix) {value : Fin n → ℚ}
    (zero : ∀ row, ∑ column, matrix row column * value column = 0) :
    value = 0 :=
  separating value zero

/-- The fixed-point step of proposition 8.3.2: if `x = x - Lambda F(x)` and
`Lambda` is separating, then `F(x) = 0`. -/
theorem fixed_point_yields_zero {n : Nat} (matrix : Fin n → Fin n → ℚ)
    (separating : Separating matrix) (value point : Fin n → ℚ)
    (fixed : ∀ row,
      point row = point row - ∑ column, matrix row column * value column) :
    value = 0 := by
  apply eq_zero_of_separating separating
  intro row
  have := fixed row
  linarith

/-- The Kaucher product matrix `Lambda S`. -/
def preconditionedSlope {n : Nat} (preconditioner : Fin n → Fin n → ℚ)
    (slope : Matrix n n) : Matrix n n :=
  fun row column =>
    productAt (fun _ index => PointVector (preconditioner row) index)
      (fun index => slope index column) row

/-- Book proposition 8.3.2, rational kernel: if the Krawczyk operator
`K(X, x~)` is contained in the box `X`, then the Newton step
`Phi(x) = x - Lambda F(x)` of every `x in X` lies in `X`.  The slope identity
`F(x) - F(x~) = S' (x - x~)` with `S'` a member of the slope matrix `S` is
the mean-value hypothesis of the proof. -/
theorem newton_step_mem_box {n : Nat}
    (box : Vector n) (center point : Fin n → ℚ)
    (center_member : ∀ column,
      Included (pointInterval (center column)) (box column))
    (point_member : ∀ column,
      Included (pointInterval (point column)) (box column))
    (slopeMatrix : Matrix n n) (slopeEntries : Fin n → Fin n → ℚ)
    (slope_member : ∀ row column,
      Included (pointInterval (slopeEntries row column)) (slopeMatrix row column))
    (preconditioner : Fin n → Fin n → ℚ)
    (centerValue value : Fin n → ℚ)
    (slope : ∀ row, value row - centerValue row =
      ∑ column, slopeEntries row column * (point column - center column))
    (operator_subset : ∀ row, Included
      (add (PointVector (fun index => center index -
          ∑ column, preconditioner index column * centerValue column) row)
        (productAt (fun row column =>
            sub (identityRow row column)
              (preconditionedSlope preconditioner slopeMatrix row column))
          (fun column => sub (box column) (PointVector center column)) row))
      (box row)) :
    ∀ row, Included
      (pointInterval (point row -
        ∑ column, preconditioner row column * value column))
      (box row) := by
  intro row
  let widthMatrix : Matrix n n := fun row column =>
    sub (identityRow row column)
      (preconditionedSlope preconditioner slopeMatrix row column)
  let offset : Vector n := fun column =>
    sub (box column) (PointVector center column)
  let base : Fin n → ℚ := fun index =>
    center index - ∑ column, preconditioner index column * centerValue column
  let pointOffset : Fin n → ℚ := fun column => point column - center column
  have offset_member : ∀ column,
      Included (pointInterval (pointOffset column)) (offset column) := by
    intro column
    rcases point_member column with ⟨pointLow, pointUp⟩
    show Included (pointInterval (point column - center column))
      (sub (box column) (PointVector center column))
    constructor <;>
      simp only [pointInterval, sub, PointVector] at pointLow pointUp ⊢ <;>
      linarith
  have matrix_member : ∀ column, Included
      (pointInterval ((if column = row then (1 : ℚ) else 0) -
        ∑ index, preconditioner row index * slopeEntries index column))
      (widthMatrix row column) := by
    intro column
    have sum_member := row_membership
      (rowIntervals := fun index => PointVector (preconditioner row) index)
      (rowEntries := fun index => preconditioner row index)
      (point := fun index => slopeEntries index column)
      (box := fun index => slopeMatrix index column)
      (fun index => Included_refl _)
      (fun index => slope_member index column)
    exact included_sub
      (Included_refl (identityRow row column)) sum_member
  have membership := row_membership
    (rowIntervals := fun column => widthMatrix row column)
    (rowEntries := fun column => (if column = row then (1 : ℚ) else 0) -
      ∑ index, preconditioner row index * slopeEntries index column)
    (point := pointOffset) (box := offset)
    matrix_member offset_member
  have combined_add : Included
      (pointInterval (base row + ∑ column,
        ((if column = row then (1 : ℚ) else 0) -
          ∑ index, preconditioner row index * slopeEntries index column) *
          pointOffset column))
      (add (PointVector base row) (productAt widthMatrix offset row)) := by
    have add_step := included_add
      (Included_refl (PointVector base row)) membership
    exact add_step
  have identity : point row -
      ∑ column, preconditioner row column * value column =
      base row + ∑ column,
        ((if column = row then (1 : ℚ) else 0) -
          ∑ index, preconditioner row index * slopeEntries index column) *
          pointOffset column := by
    have reindex : ∑ column, preconditioner row column *
          (∑ index, slopeEntries column index * pointOffset index) =
        ∑ index, (∑ column,
            preconditioner row column * slopeEntries column index) *
          pointOffset index := by
      simp only [Finset.mul_sum]
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl
      intro index _
      rw [Finset.sum_mul]
      apply Finset.sum_congr rfl
      intro column _
      ring
    have delta : point row - center row =
        ∑ column, (if column = row then (1 : ℚ) else 0) *
          pointOffset column := by
      rw [Finset.sum_eq_single row]
      · simp [pointOffset]
      · intro other _ different
        rw [if_neg different]
        ring
      · intro absent
        exact absurd (Finset.mem_univ row) absent
    have distributed : ∑ column, preconditioner row column * value column =
        ∑ column, preconditioner row column * centerValue column +
          ∑ column, preconditioner row column *
            (∑ index, slopeEntries column index * pointOffset index) := by
      rw [← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl
      intro column _
      have diff := slope column
      have : value column = centerValue column +
          ∑ index, slopeEntries column index * pointOffset index := by
        simp only [pointOffset]
        linarith
      rw [this, mul_add]
    have split : ∑ column,
          ((if column = row then (1 : ℚ) else 0) -
            ∑ index, preconditioner row index * slopeEntries index column) *
            pointOffset column =
        ∑ column, (if column = row then (1 : ℚ) else 0) *
            pointOffset column -
          ∑ column, (∑ index,
              preconditioner row index * slopeEntries index column) *
            pointOffset column := by
      rw [← Finset.sum_sub_distrib]
      apply Finset.sum_congr rfl
      intro column _
      ring
    rw [distributed, reindex, split, ← delta]
    simp only [base]
    ring
  have chain := Included_trans combined_add (operator_subset row)
  rwa [← identity] at chain

end

end KrawczykExistenceCore

end IntvalpyKernel
