import kernel.BeckRegularityCore
import kernel.HMatrix
import kernel.ZyuzinFormalCore

/-!
Book §7.3, theorem 7.3.1: the limit of the interval Gauss-Seidel method.

For an interval linear system `A x = b` with zero-free diagonal, the interval
Gauss-Seidel iteration produces a nested sequence of interval vectors whose
limit `X*` satisfies, by the limit of the computational formulas,

`X*_i = X*_i ∩ ( ( b_i - sum_{j != i} a_ij X*_j ) / a_ii )`.

Instead of formalizing the limit (real completeness, proposition 2.4.2) this
file takes the fixed-point inclusion as a hypothesis and machine-checks the
conclusions (7.22) and (7.23):

* `limit_comparant_bound`: if `X*_i` is included in
  `(b_i - sum_{j != i} a_ij X*_j) / a_ii` for every row and the diagonal is
  zero-free, then `(<A> |X*|)_i <= |b_i|` for every row (theorem 7.3.1,
  (7.22));
* `limit_inverse_bound`: if additionally the comparant `<A>` is an M-matrix
  with a nonnegative inverse, then `|X*| <= <A>^{-1} |b|` entrywise in
  magnitude (theorem 7.3.1, (7.23)).

The existence of the limit, the nested-iteration convergence, real
completeness, binary64 arithmetic and compiled execution are not claimed.
-/

namespace IntvalpyKernel

namespace GaussSeidelLimit

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalNormCore
  (mag mag_nonneg mag_add_le mag_irMul_le mag_monotone)
open _root_.IntvalpyKernel.HMatrix
  (intervalComparison intervalComparantEntry)
open _root_.IntvalpyKernel.MMatrix
open _root_.IntvalpyKernel.NeumannRegularity
open _root_.IntvalpyKernel.NeumannRegularity.Inverse

set_option maxHeartbeats 2000000

noncomputable section

/-- A sum of interval terms with endpointwise sums. -/
def intervalSum {ι : Type} (set : Finset ι) (term : ι → Interval) : Interval where
  lower := ∑ index ∈ set, (term index).lower
  upper := ∑ index ∈ set, (term index).upper

lemma mag_intervalSum_le {ι : Type} [DecidableEq ι]
    (set : Finset ι) (term : ι → Interval) :
    mag (intervalSum set term) ≤ ∑ index ∈ set, mag (term index) := by
  induction set using Finset.induction_on with
  | empty =>
      show mag ⟨0, 0⟩ ≤ ∑ index ∈ (∅ : Finset ι), mag (term index)
      rw [Finset.sum_empty]
      show max |(0 : ℚ)| |(0 : ℚ)| ≤ 0
      rw [abs_zero, max_self]
  | insert index rest fresh ih =>
      rw [Finset.sum_insert fresh]
      have step : intervalSum (insert index rest) term =
          add ⟨(term index).lower, (term index).upper⟩ (intervalSum rest term) := by
        apply Interval.ext <;>
          simp [intervalSum, add, Finset.sum_insert fresh]
      rw [step]
      have first : mag (⟨(term index).lower, (term index).upper⟩ : Interval) =
          mag (term index) := rfl
      calc
        mag (add ⟨(term index).lower, (term index).upper⟩
            (intervalSum rest term))
            ≤ mag ⟨(term index).lower, (term index).upper⟩ +
                mag (intervalSum rest term) := mag_add_le _ _
        _ ≤ mag (term index) + ∑ index ∈ rest, mag (term index) := by
              rw [first]
              linarith [ih]

/-- Magnitude of the opposite interval. -/
lemma mag_neg (interval : Interval) : mag (neg interval) = mag interval := by
  show max |-interval.upper| |-interval.lower| =
    max |interval.lower| |interval.upper|
  rw [abs_neg, abs_neg, max_comm]

/-- The product of proper intervals is a proper interval. -/
lemma standardLower_le_standardUpper (left right : Interval) :
    standardLower left right ≤ standardUpper left right := by
  unfold standardLower standardUpper
  exact le_trans (le_trans (min_le_left _ _) (min_le_left _ _))
    (le_trans (le_max_left _ _) (le_max_left _ _))

lemma irMul_proper (left right : Interval) : (irMul left right).IsProper :=
  standardLower_le_standardUpper left right

lemma reciprocal_proper {interval : Interval} (proper : interval.IsProper)
    (zero_free : avoidsZero interval) : (reciprocal interval).IsProper := by
  show 1 / interval.upper ≤ 1 / interval.lower
  rcases zero_free with ⟨lower_pos, upper_pos⟩ | ⟨lower_neg, upper_neg⟩
  · exact one_div_le_one_div_of_le lower_pos proper
  · have product_positive : 0 < interval.upper * interval.lower :=
      mul_pos_of_neg_of_neg upper_neg lower_neg
    apply le_of_mul_le_mul_right _ product_positive
    rw [show (1 : ℚ) / interval.upper * (interval.upper * interval.lower) =
        interval.lower from by
          rw [one_div]
          calc interval.upper⁻¹ * (interval.upper * interval.lower)
              = (interval.upper⁻¹ * interval.upper) * interval.lower := by ring
            _ = 1 * interval.lower := by
                rw [inv_mul_cancel₀ (ne_of_lt upper_neg)]
            _ = interval.lower := one_mul _,
      show (1 : ℚ) / interval.lower * (interval.upper * interval.lower) =
        interval.upper from by
          rw [one_div]
          calc interval.lower⁻¹ * (interval.upper * interval.lower)
              = (interval.lower⁻¹ * interval.lower) * interval.upper := by ring
            _ = 1 * interval.upper := by
                rw [inv_mul_cancel₀ (ne_of_lt lower_neg)]
            _ = interval.upper := one_mul _]
    exact proper

lemma irDiv_proper (left right : Interval) :
    (irDiv left right).IsProper :=
  irMul_proper left (reciprocal right)

/-- The comparant entry of a zero-free interval is its closest-endpoint
magnitude. -/
lemma intervalComparantEntry_eq_min (interval : Interval)
    (zero_free : avoidsZero interval) :
    intervalComparantEntry interval =
      min |interval.lower| |interval.upper| := by
  unfold intervalComparantEntry
  have not_contains : ¬ (interval.lower ≤ 0 ∧ 0 ≤ interval.upper) := by
    rintro ⟨lower_nonpos, upper_nonneg⟩
    rcases zero_free with ⟨lower_pos, _⟩ | ⟨_, upper_neg⟩
    · linarith
    · linarith
  rw [ite_eq_right not_contains]

/-- The magnitude of the reciprocal is the reciprocal of the closest-endpoint
magnitude. -/
lemma mag_reciprocal_mul_min (interval : Interval) (zero_free : avoidsZero interval) :
    mag (reciprocal interval) * min |interval.lower| |interval.upper| = 1 := by
  have inv_form : mag (reciprocal interval) = mag (inv interval zero_free) := by
    show max |1 / interval.upper| |1 / interval.lower| =
      max |1 / interval.lower| |1 / interval.upper|
    rw [max_comm]
  rw [inv_form]
  exact ZyuzinFormal.mag_inv_mul_minMag interval zero_free

/-- The off-diagonal part of the interval matrix-vector product. -/
def offDiagonalProduct {n : Nat}
    (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (vector : Fin (n + 1) → Interval) (row : Fin (n + 1)) : Interval :=
  intervalSum (Finset.univ.erase row)
    (fun column => irMul (matrix row column) (vector column))

/-- One interval Gauss-Seidel step for a row. -/
def gaussSeidelImage {n : Nat}
    (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (rhs : Fin (n + 1) → Interval) (vector : Fin (n + 1) → Interval)
    (row : Fin (n + 1)) : Interval :=
  irDiv (add (rhs row) (neg (offDiagonalProduct matrix vector row)))
    (matrix row row)

theorem mag_offDiagonalProduct_le {n : Nat}
    (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (vector : Fin (n + 1) → Interval) (row : Fin (n + 1)) :
    mag (offDiagonalProduct matrix vector row) ≤
      ∑ column ∈ Finset.univ.erase row,
        mag (matrix row column) * mag (vector column) :=
  le_trans (mag_intervalSum_le _ _) (Finset.sum_le_sum (fun _ _ =>
    mag_irMul_le))

/-- Book theorem 7.3.1, (7.22): a limit of the interval Gauss-Seidel
iteration satisfies `<A> |X*| <= |b|`. -/
theorem limit_comparant_bound {n : Nat}
    (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (rhs : Fin (n + 1) → Interval)
    (limit : Fin (n + 1) → Interval)
    (limit_proper : ∀ index, (limit index).IsProper)
    (diagonal_zero_free : ∀ index, avoidsZero (matrix index index))
    (fixed : ∀ row,
      Included (limit row) (gaussSeidelImage matrix rhs limit row)) :
    ∀ row,
      matVec (intervalComparison matrix)
        (fun index => mag (limit index)) row ≤ mag (rhs row) := by
  intro row
  have magnitude : mag (limit row) ≤
      mag (gaussSeidelImage matrix rhs limit row) :=
    mag_monotone (limit_proper row) (fixed row)
  have reciprocal_positive : 0 < mag (reciprocal (matrix row row)) := by
    have product := mag_reciprocal_mul_min (matrix row row)
      (diagonal_zero_free row)
    have positive : 0 < min |(matrix row row).lower| |(matrix row row).upper| := by
      apply lt_min
      · apply abs_pos.mpr
        rcases diagonal_zero_free row with ⟨lower_pos, _⟩ | ⟨lower_neg, _⟩
        · exact ne_of_gt lower_pos
        · exact ne_of_lt lower_neg
      · apply abs_pos.mpr
        rcases diagonal_zero_free row with ⟨_, upper_pos⟩ | ⟨_, upper_neg⟩
        · exact ne_of_gt upper_pos
        · exact ne_of_lt upper_neg
    nlinarith [product]
  have division_mag : mag (gaussSeidelImage matrix rhs limit row) ≤
      (mag (rhs row) + mag (offDiagonalProduct matrix limit row)) *
        mag (reciprocal (matrix row row)) := by
    show mag (irMul (add (rhs row) (neg (offDiagonalProduct matrix limit row)))
      (reciprocal (matrix row row))) ≤ _
    calc
      mag (irMul (add (rhs row) (neg (offDiagonalProduct matrix limit row)))
          (reciprocal (matrix row row)))
          ≤ mag (add (rhs row) (neg (offDiagonalProduct matrix limit row))) *
              mag (reciprocal (matrix row row)) := mag_irMul_le
      _ ≤ (mag (rhs row) + mag (offDiagonalProduct matrix limit row)) *
              mag (reciprocal (matrix row row)) := by
            apply mul_le_mul_of_nonneg_right _ (mag_nonneg _)
            calc
              mag (add (rhs row) (neg (offDiagonalProduct matrix limit row)))
                  ≤ mag (rhs row) +
                      mag (neg (offDiagonalProduct matrix limit row)) :=
                    mag_add_le _ _
              _ = mag (rhs row) +
                    mag (offDiagonalProduct matrix limit row) := by
                    rw [mag_neg]
  have off_mag := mag_offDiagonalProduct_le matrix limit row
  have product_inequality :
      min |(matrix row row).lower| |(matrix row row).upper| * mag (limit row) ≤
        mag (rhs row) +
          ∑ column ∈ Finset.univ.erase row,
            mag (matrix row column) * mag (limit column) := by
    have step : min |(matrix row row).lower| |(matrix row row).upper| *
        mag (limit row) ≤
        min |(matrix row row).lower| |(matrix row row).upper| *
          ((mag (rhs row) + mag (offDiagonalProduct matrix limit row)) *
            mag (reciprocal (matrix row row))) := by
      exact mul_le_mul_of_nonneg_left (le_trans magnitude division_mag)
        (le_min (abs_nonneg _) (abs_nonneg _))
    have factor : min |(matrix row row).lower| |(matrix row row).upper| *
          mag (reciprocal (matrix row row)) = 1 := by
      rw [mul_comm]
      exact mag_reciprocal_mul_min _ (diagonal_zero_free row)
    calc
      min |(matrix row row).lower| |(matrix row row).upper| * mag (limit row)
          ≤ min |(matrix row row).lower| |(matrix row row).upper| *
              ((mag (rhs row) + mag (offDiagonalProduct matrix limit row)) *
                mag (reciprocal (matrix row row))) := step
      _ = (mag (rhs row) + mag (offDiagonalProduct matrix limit row)) *
              (min |(matrix row row).lower| |(matrix row row).upper| *
                mag (reciprocal (matrix row row))) := by ring
      _ = mag (rhs row) + mag (offDiagonalProduct matrix limit row) := by
            rw [factor, mul_one]
      _ ≤ mag (rhs row) +
            ∑ column ∈ Finset.univ.erase row,
              mag (matrix row column) * mag (limit column) := by
            linarith
  have split : matVec (intervalComparison matrix)
      (fun index => mag (limit index)) row =
      intervalComparantEntry (matrix row row) * mag (limit row) +
        ∑ column ∈ Finset.univ.erase row,
          (-mag (matrix row column)) * mag (limit column) := by
    show (∑ column, intervalComparison matrix row column *
        mag (limit column)) = _
    rw [← Finset.sum_erase_add Finset.univ
      (fun column => intervalComparison matrix row column * mag (limit column))
      (Finset.mem_univ row)]
    have diagonal : intervalComparison matrix row row * mag (limit row) =
        intervalComparantEntry (matrix row row) * mag (limit row) := by
      rw [show intervalComparison matrix row row =
          intervalComparantEntry (matrix row row) from by
        unfold intervalComparison
        rw [if_pos rfl]]
    have off_diagonal :
        (∑ column ∈ Finset.univ.erase row,
          intervalComparison matrix row column * mag (limit column)) =
        ∑ column ∈ Finset.univ.erase row,
          (-mag (matrix row column)) * mag (limit column) := by
      apply Finset.sum_congr rfl
      intro column member
      have different : column ≠ row := Finset.ne_of_mem_erase member
      rw [show intervalComparison matrix row column = -mag (matrix row column) from by
        unfold intervalComparison
        rw [if_neg (fun equal => different equal.symm)]]
    rw [diagonal, off_diagonal, add_comm]
  rw [split]
  have entry_eq := intervalComparantEntry_eq_min (matrix row row)
    (diagonal_zero_free row)
  have sum_neg : (∑ column ∈ Finset.univ.erase row,
      (-mag (matrix row column)) * mag (limit column)) =
      -(∑ column ∈ Finset.univ.erase row,
        mag (matrix row column) * mag (limit column)) := by
    rw [← Finset.sum_neg_distrib]
    apply Finset.sum_congr rfl
    intro column _
    ring
  rw [sum_neg, entry_eq]
  linarith [product_inequality]

/-- Book theorem 7.3.1, (7.23): for an H-matrix the limit is entrywise
bounded in magnitude by `<A>^{-1} |b|`. -/
theorem limit_inverse_bound {n : Nat}
    (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (rhs : Fin (n + 1) → Interval)
    (limit : Fin (n + 1) → Interval)
    (criterion : IsMMatrix (intervalComparison matrix))
    (inverse : Matrix (n + 1))
    (right_inverse : matMul (intervalComparison matrix) inverse = one)
    (bound : ∀ row,
      matVec (intervalComparison matrix)
        (fun index => mag (limit index)) row ≤ mag (rhs row)) :
    ∀ row,
      mag (limit row) ≤
        matVec inverse (fun index => mag (rhs index)) row := by
  intro row
  obtain ⟨canonical, canonical_right, canonical_left, canonical_nonnegative⟩ :=
    criterion.nonsingular_inverse_nonnegative
  have inverse_eq : inverse = canonical :=
    right_inverse_eq_left_inverse canonical_left right_inverse
  have step : matVec canonical
      (matVec (intervalComparison matrix) (fun index => mag (limit index))) ≤
      matVec canonical (fun index => mag (rhs index)) :=
    BeckRegularity.matVec_monotone_vector
      (fun _ _ => canonical_nonnegative _ _) bound
  have identity : matVec canonical
      (matVec (intervalComparison matrix) (fun index => mag (limit index))) =
      fun index => mag (limit index) := by
    rw [← matVec_matMul, canonical_left, matVec_one]
  rw [identity] at step
  rw [inverse_eq]
  exact step row

end

end GaussSeidelLimit

end IntvalpyKernel
