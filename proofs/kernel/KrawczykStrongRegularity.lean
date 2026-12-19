import kernel.KrawczykUniquenessCore
import kernel.KrawczykExistenceCore

/-!
Chapter 8, proposition 8.3.3: if the Krawczyk box satisfies
`K(X, x~)_i` strictly inside `X_i`, then the slope matrix `S` is strongly
nonsingular and `X` contains exactly one solution.

`KrawczykUniquenessCore` machine-checks the uniqueness of a zero from the
strict Collatz bound `|I - Lambda S| v < v` with a positive `v` (the
spectral-radius criterion replaced by its positive-invariant-vector form).
This file machine-checks the other conclusion, strong nonsingularity:

* `abs_le_mag_of_member`: a point contained in an interval is bounded by its
  magnitude;
* `member_fixed_point_nonsingular`: if the point matrix `M` is contained in
  `C` entrywise and `C v < v` with `v > 0`, then a fixed point `z = M z` is
  zero (the weighted Collatz argument);
* `fixed_point_of_zero`: for `S' z = 0` the Krawczyk point matrix
  `M = I - Lambda S'` satisfies `z = M z`;
* `matrix_member`: `I - Lambda S'` is contained in the Krawczyk width
  matrix `I - Lambda S` when `S'` is a member of `S`;
* `strong_regularity`: every member `S'` of `S` is nonsingular.

The existence of the unique solution (Brouwer) is not claimed.
-/

namespace IntvalpyKernel

namespace KrawczykStrongRegularity

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.ToleranceFunctional (pointInterval)
open _root_.IntvalpyKernel.IntervalNormCore (mag)
open _root_.IntvalpyKernel.FormalAECore (Matrix Vector)
open _root_.IntvalpyKernel.FormalAEInnerEstimate (PointVector)
open _root_.IntvalpyKernel.KrawczykUniquenessCore (weighted_strict_collatz_zero)
open _root_.IntvalpyKernel.KrawczykExistenceCore
  (row_membership included_sub Included_refl preconditionedSlope)
open _root_.IntvalpyKernel.FormalNewtonInclusion (identityRow)

set_option maxHeartbeats 1000000

noncomputable section

/-- A point contained in an interval is bounded by the magnitude of the
interval. -/
lemma abs_le_mag_of_member {interval : Interval} {point : ℚ}
    (member : Included (pointInterval point) interval) :
    |point| ≤ mag interval := by
  rcases member with ⟨lowerBound, upperBound⟩
  simp only [pointInterval] at lowerBound upperBound
  rw [mag]
  apply abs_le.mpr
  constructor
  · have := neg_abs_le interval.lower
    have := le_max_left |interval.lower| |interval.upper|
    linarith
  · have := le_abs_self interval.upper
    have := le_max_right |interval.lower| |interval.upper|
    linarith

/-- A fixed point of a point matrix contained in a strictly contracting
interval matrix is zero. -/
theorem member_fixed_point_nonsingular {n : Nat}
    (contraction : Fin n → Fin n → Interval) (witness : Fin n → ℚ)
    (witness_pos : ∀ i, 0 < witness i)
    (collatz : ∀ i,
      (∑ j, mag (contraction i j) * witness j) < witness i)
    (member : Fin n → Fin n → ℚ)
    (member_in : ∀ i j, Included (pointInterval (member i j)) (contraction i j)) :
    ∀ z : Fin n → ℚ, (∀ i, z i = ∑ j, member i j * z j) → z = 0 := by
  intro z fixed
  apply weighted_strict_collatz_zero (fun i j => mag (contraction i j))
    witness z
  · intro i j
    exact le_trans (abs_nonneg _) (le_max_left _ _)
  · exact witness_pos
  · exact collatz
  · intro i
    rw [fixed i]
    calc |∑ j, member i j * z j|
        ≤ ∑ j, |member i j * z j| := Finset.abs_sum_le_sum_abs _ _
      _ = ∑ j, |member i j| * |z j| := by
          simp only [abs_mul]
      _ ≤ ∑ j, mag (contraction i j) * |z j| :=
          Finset.sum_le_sum (fun j _ =>
            mul_le_mul_of_nonneg_right
              (abs_le_mag_of_member (member_in i j)) (abs_nonneg _))

/-- If a point slope annihilates `z`, then `z` is a fixed point of the
Krawczyk point matrix `I - Lambda S'`. -/
theorem fixed_point_of_zero {n : Nat} (preconditioner : Fin n → Fin n → ℚ)
    (slopeEntries : Fin n → Fin n → ℚ) {z : Fin n → ℚ}
    (zero : ∀ row, ∑ column, slopeEntries row column * z column = 0) :
    ∀ row, z row =
      ∑ column,
        ((if column = row then (1 : ℚ) else 0) -
          ∑ index, preconditioner row index * slopeEntries index column) *
          z column := by
  intro row
  have split : ∑ column,
        ((if column = row then (1 : ℚ) else 0) -
          ∑ index, preconditioner row index * slopeEntries index column) *
          z column =
      ∑ column, (if column = row then (1 : ℚ) else 0) * z column -
        ∑ column,
          (∑ index, preconditioner row index * slopeEntries index column) *
            z column := by
    rw [← Finset.sum_sub_distrib]
    apply Finset.sum_congr rfl
    intro column _
    ring
  have diagonal : ∑ column,
        (if column = row then (1 : ℚ) else 0) * z column = z row := by
    rw [Finset.sum_eq_single row]
    · simp
    · intro other _ different
      rw [if_neg different]
      ring
    · intro absent
      exact absurd (Finset.mem_univ row) absent
  have recombined : ∑ column,
        (∑ index, preconditioner row index * slopeEntries index column) *
          z column = 0 := by
    have swap : ∑ column,
          (∑ index, preconditioner row index * slopeEntries index column) *
            z column =
        ∑ index, preconditioner row index *
          (∑ column, slopeEntries index column * z column) := by
      simp only [Finset.sum_mul]
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl
      intro index _
      rw [Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro column _
      ring
    rw [swap]
    apply Finset.sum_eq_zero
    intro index _
    rw [zero index, mul_zero]
  rw [split, diagonal, recombined]
  ring

/-- The Krawczyk point matrix `I - Lambda S'` is contained in the width
matrix `I - Lambda S` when `S'` is a member of `S`. -/
theorem matrix_member {n : Nat} (slopeMatrix : Matrix n n)
    (preconditioner : Fin n → Fin n → ℚ) (slopeEntries : Fin n → Fin n → ℚ)
    (member : ∀ i j, Included (pointInterval (slopeEntries i j))
      (slopeMatrix i j)) (row column : Fin n) :
    Included
      (pointInterval ((if column = row then (1 : ℚ) else 0) -
        ∑ index, preconditioner row index * slopeEntries index column))
      (sub (identityRow row column)
        (preconditionedSlope preconditioner slopeMatrix row column)) := by
  have sum_member := row_membership
    (rowIntervals := fun index => PointVector (preconditioner row) index)
    (rowEntries := fun index => preconditioner row index)
    (point := fun index => slopeEntries index column)
    (box := fun index => slopeMatrix index column)
    (fun index => Included_refl _)
    (fun index => member index column)
  exact included_sub (Included_refl (identityRow row column)) sum_member

/-- Book proposition 8.3.3, strong-nonsingularity conclusion: if the
Krawczyk width matrix satisfies the strict Collatz bound with a positive
vector, every member of the slope matrix is nonsingular. -/
theorem strong_regularity {n : Nat} (slopeMatrix : Matrix n n)
    (preconditioner : Fin n → Fin n → ℚ) (witness : Fin n → ℚ)
    (witness_pos : ∀ i, 0 < witness i)
    (collatz : ∀ i, (∑ j,
      mag (sub (identityRow i j)
        (preconditionedSlope preconditioner slopeMatrix i j)) * witness j) <
      witness i) :
    ∀ slopeEntries : Fin n → Fin n → ℚ,
      (∀ i j, Included (pointInterval (slopeEntries i j))
        (slopeMatrix i j)) →
      ∀ z : Fin n → ℚ,
        (∀ i, ∑ j, slopeEntries i j * z j = 0) → z = 0 := by
  intro slopeEntries member z zero
  apply member_fixed_point_nonsingular
    (fun i j => sub (identityRow i j)
      (preconditionedSlope preconditioner slopeMatrix i j))
    witness witness_pos collatz
    (fun i j => (if j = i then (1 : ℚ) else 0) -
      ∑ index, preconditioner i index * slopeEntries index j)
  · intro i j
    exact matrix_member slopeMatrix preconditioner slopeEntries member i j
  · exact fixed_point_of_zero preconditioner slopeEntries zero

end

end KrawczykStrongRegularity

end IntvalpyKernel
