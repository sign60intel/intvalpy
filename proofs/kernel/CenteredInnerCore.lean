import kernel.ToleranceBoxRadius
import kernel.AeCharacterization

/-!
Book §11.7, theorem 11.7.1: the centered approach to inner estimation.

For a point `y` of the united solution set `Xi_uni(A, b)` and

`rho = min_i max_{A in A} ( rad b_i - |mid b_i - (A y)_i| ) / ( sum_j |a_ij| )`

the box `U = y + rho e` is contained in `Xi_uni(A, b)`.  The book computes
the maximum over the interval matrix `A` by taking, for every point matrix
`A` of `A`, the radius `rho_A = min_i` of the row fractions and maximizing
`rho_A` over `A` (formula (11.43)); negative values for point matrices that
do not contain `y` in their own solution set do not affect the maximum.

This file machine-checks the rational core with the point matrix given
explicitly (a witness form of (11.43): any `A*` of `A` supplies the bound
`rho <= rho_{A*}`):

* `united_member_of_slope_solution`: a solution of one point member of the
  interval system lies in the united solution set;
* `centered_cube_in_united_solution`: for `A*` in `A`, `rho >= 0` and
  `rho * sum_j |a*_ij| <= rad b_i - |mid b_i - (A* y)_i|` for every row, every
  point `x` with `|x_j - y_j| <= rho` is a solution of the interval system.

The maximum over `A`, the real-valued radius of (11.39), the quasiconcavity
of theorem 11.7.2, the weighted rescaling and any algorithm computing the
radius are not claimed.
-/

namespace IntvalpyKernel

namespace CenteredInner

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.ToleranceFunctional (mid rad)
open _root_.IntvalpyKernel.AeCharacterization (MatrixMember VectorMember)

set_option maxHeartbeats 1000000

noncomputable section

/-- Product of a rectangular rational matrix with a point vector. -/
def rectMatVec {m n : Nat} (matrix : Fin m → Fin n → ℚ)
    (vector : Fin n → ℚ) : Fin m → ℚ :=
  fun row => ∑ column, matrix row column * vector column

/-- The pointwise united solution set of an interval linear system. -/
def UnitedMember {m n : Nat} (matrix : Fin m → Fin n → Interval)
    (rhs : Fin m → Interval) (point : Fin n → ℚ) : Prop :=
  ∃ pointMatrix : Fin m → Fin n → ℚ,
    MatrixMember matrix pointMatrix ∧
    ∃ pointRhs : Fin m → ℚ,
      VectorMember rhs pointRhs ∧ rectMatVec pointMatrix point = pointRhs

/-- A solution of one point member of the interval system lies in the united
solution set. -/
lemma united_member_of_slope_solution {m n : Nat}
    (matrix : Fin m → Fin n → Interval) (rhs : Fin m → Interval)
    (slope : Fin m → Fin n → ℚ) (slope_member : MatrixMember matrix slope)
    (point : Fin n → ℚ) (pointRhs : Fin m → ℚ)
    (rhs_member : VectorMember rhs pointRhs)
    (solution : rectMatVec slope point = pointRhs) :
    UnitedMember matrix rhs point :=
  ⟨slope, slope_member, pointRhs, rhs_member, solution⟩

/-- Book theorem 11.7.1, rational witness form: if `A*` is a point matrix of
`A` and `rho >= 0` is bounded by the row fractions at `A*`, then the cube
`y + rho e` is contained in the united solution set. -/
theorem centered_cube_in_united_solution {m n : Nat}
    (matrix : Fin m → Fin n → Interval) (rhs : Fin m → Interval)
    (center : Fin n → ℚ)
    (slope : Fin m → Fin n → ℚ)
    (slope_member : MatrixMember matrix slope)
    (radius_value : ℚ) (radius_nonneg : 0 ≤ radius_value)
    (row_bound : ∀ row,
      radius_value * (∑ column, |slope row column|) ≤
        rad (rhs row) - |mid (rhs row) - rectMatVec slope center row|)
    (point : Fin n → ℚ)
    (inside : ∀ index, |point index - center index| ≤ radius_value) :
    UnitedMember matrix rhs point := by
  have product_bound : ∀ row,
      |mid (rhs row) - rectMatVec slope point row| ≤ rad (rhs row) := by
    intro row
    have split : rectMatVec slope point row = rectMatVec slope center row +
        ∑ column, slope row column * (point column - center column) := by
      show (∑ column, slope row column * point column) =
        (∑ column, slope row column * center column) +
          ∑ column, slope row column * (point column - center column)
      rw [← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl
      intro column _
      ring
    have deviation_bound :
        |∑ column, slope row column * (point column - center column)| ≤
          (∑ column, |slope row column|) * radius_value := by
      calc
        |∑ column, slope row column * (point column - center column)|
            ≤ ∑ column, |slope row column * (point column - center column)| :=
                Finset.abs_sum_le_sum_abs _ _
        _ = ∑ column, |slope row column| * |point column - center column| := by
              apply Finset.sum_congr rfl
              intro column _
              rw [abs_mul]
        _ ≤ ∑ column, |slope row column| * radius_value := by
              apply Finset.sum_le_sum
              intro column _
              exact mul_le_mul_of_nonneg_left (inside column) (abs_nonneg _)
        _ = (∑ column, |slope row column|) * radius_value := by
              rw [Finset.sum_mul]
    have triangle : |mid (rhs row) - rectMatVec slope point row| ≤
        |mid (rhs row) - rectMatVec slope center row| +
          |∑ column, slope row column * (point column - center column)| := by
      have expanded : mid (rhs row) - rectMatVec slope point row =
          (mid (rhs row) - rectMatVec slope center row) +
            -(∑ column, slope row column * (point column - center column)) := by
        rw [split]
        ring
      rw [expanded]
      simpa using abs_add_le (mid (rhs row) - rectMatVec slope center row)
        (-(∑ column, slope row column * (point column - center column)))
    have bounded := row_bound row
    linarith
  have rhs_member : VectorMember rhs (rectMatVec slope point) := by
    intro row
    have bounded := product_bound row
    have split_abs := abs_le.mp bounded
    constructor
    · show (rhs row).lower ≤ rectMatVec slope point row
      have lower := split_abs.2
      simp only [mid, rad] at lower
      linarith
    · show rectMatVec slope point row ≤ (rhs row).upper
      have upper := split_abs.1
      simp only [mid, rad] at upper
      linarith
  exact united_member_of_slope_solution matrix rhs slope slope_member point
    (rectMatVec slope point) rhs_member rfl

end

end CenteredInner

end IntvalpyKernel
