import kernel.ParameterCorrection
import kernel.ComplexIntervalCore

/-!
Book theorem 7.4.1 (Mayer–Warnke).  For an interval system `x = C x + d` with
solution set `Xi = {x | exists C in C, d in d, x = C x + d}` and a formal
solution `x*` of `C x* + d = x*`:

(i) every point system has a solution inside `x*`;
(ii) `Xi` is contained in `x*` if and only if the interval matrix `I - C` is
nonsingular.

The proof of (i) uses Brouwer's fixed point theorem, which stays outside the
claim boundary.  This file machine-checks the algebraic part:

* `point_map_maps_box_into_itself`: for a formal solution box and any point
  data `C' in C`, `d' in d`, the affine map `x -> C' x + d'` maps the box into
  itself (the hypothesis of Brouwer's theorem);
* `unique_solution_of_left_inverse`: if `(I - C')` has a left inverse, a point
  system has at most one solution;
* `solution_member_of_box_witness`: given one solution inside the box, every
  solution of the point system lies in the box, which is the forward half of
  (ii) once Brouwer supplies the witness.

The converse half of (ii), the interval nonsingularity criterion `I - C`, the
AE/tolerance variants and compiled execution are not claimed.
-/

namespace IntvalpyKernel

namespace MayerWarnkeCore

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalNormCore (sumInterval)
open _root_.IntvalpyKernel.NeumannRegularity
open _root_.IntvalpyKernel.NeumannRegularity.Inverse
open _root_.IntvalpyKernel.NeumannRegularity.InitialEstimate (IMatrix IVector iMatVec)
open _root_.IntvalpyKernel.ParameterCorrection
  (included_refl included_trans included_sumInterval)
open _root_.IntvalpyKernel.ComplexIntervalCore (krMul_point point_included)

set_option maxHeartbeats 800000

def matrixMember {n : Nat} (outer : IMatrix n) (inner : Matrix (n + 1)) : Prop :=
  ∀ row column, (outer row column).lower ≤ inner row column ∧
    inner row column ≤ (outer row column).upper

def vectorMember {n : Nat} (outer : IVector n) (inner : Vector (n + 1)) : Prop :=
  ∀ index, (outer index).lower ≤ inner index ∧ inner index ≤ (outer index).upper

def boxMember {n : Nat} (box : IVector n) (inner : Vector (n + 1)) : Prop :=
  ∀ index, (box index).lower ≤ inner index ∧ inner index ≤ (box index).upper

def pointIntervalMatrix {n : Nat} (matrix : Matrix (n + 1)) : IMatrix n :=
  fun row column => ⟨matrix row column, matrix row column⟩

lemma irMul_eq_krMul {left right : Interval} (hleft : left.IsProper)
    (hright : right.IsProper) : irMul left right = krMul left right := by
  apply Interval.ext
  · show standardLower left right = (krMul left right).lower
    rw [krMul_lower_eq_standardLower hleft hright]
  · show standardUpper left right = (krMul left right).upper
    rw [krMul_upper_eq_standardUpper hleft hright]

lemma value_included {n : Nat} (matrix : Matrix (n + 1)) (box : IVector n)
    (box_proper : ∀ index, (box index).IsProper)
    (point : Vector (n + 1)) (point_member : boxMember box point)
    (row : Fin (n + 1)) :
    Included ⟨matVec matrix point row, matVec matrix point row⟩
      (iMatVec (pointIntervalMatrix matrix) box row) := by
  have hsum : Included
      (sumInterval Finset.univ (fun column =>
        krMul ⟨matrix row column, matrix row column⟩
          ⟨point column, point column⟩))
      (sumInterval Finset.univ (fun column =>
        irMul (pointIntervalMatrix matrix row column) (box column))) := by
    apply included_sumInterval
    intro column _
    show Included
      (krMul ⟨matrix row column, matrix row column⟩
        ⟨point column, point column⟩)
      (irMul ⟨matrix row column, matrix row column⟩ (box column))
    rw [irMul_eq_krMul (show (⟨matrix row column, matrix row column⟩ :
      Interval).IsProper from le_rfl) (box_proper column)]
    exact included_krMul (show (⟨matrix row column, matrix row column⟩ :
          Interval).IsProper from le_rfl)
      (show (⟨point column, point column⟩ : Interval).IsProper from le_rfl)
      (show (⟨matrix row column, matrix row column⟩ : Interval).IsProper from le_rfl)
      (box_proper column) (included_refl _) (point_included (point_member column))
  have hleft : sumInterval Finset.univ (fun column =>
        krMul ⟨matrix row column, matrix row column⟩
          ⟨point column, point column⟩) =
      ⟨matVec matrix point row, matVec matrix point row⟩ := by
    apply Interval.ext
    · show (∑ column, (krMul ⟨matrix row column, matrix row column⟩
          ⟨point column, point column⟩).lower) =
        ∑ column, matrix row column * point column
      apply Finset.sum_congr rfl
      intro column _
      rw [krMul_point]
    · show (∑ column, (krMul ⟨matrix row column, matrix row column⟩
          ⟨point column, point column⟩).upper) =
        ∑ column, matrix row column * point column
      apply Finset.sum_congr rfl
      intro column _
      rw [krMul_point]
  rw [hleft] at hsum
  exact hsum

/-- Mayer–Warnke, part (i), algebraic step: the point affine map sends the
formal-solution box into itself. -/
theorem point_map_maps_box_into_itself {n : Nat} (matrix : IMatrix n)
    (rhs : IVector n) (box : IVector n)
    (matrix_proper : ∀ row column, (matrix row column).IsProper)
    (box_proper : ∀ index, (box index).IsProper)
    (formal : ∀ row, add (iMatVec matrix box row) (rhs row) = box row)
    (pointMatrix : Matrix (n + 1)) (pointRhs : Vector (n + 1))
    (matrix_member : matrixMember matrix pointMatrix)
    (rhs_member : vectorMember rhs pointRhs)
    (point : Vector (n + 1)) (point_member : boxMember box point) :
    boxMember box (fun row => matVec pointMatrix point row + pointRhs row) := by
  intro row
  have hpoint := value_included pointMatrix box box_proper point point_member row
  have hmatrix : Included (iMatVec (pointIntervalMatrix pointMatrix) box row)
      (iMatVec matrix box row) := by
    apply included_sumInterval
    intro column _
    show Included
      (irMul ⟨pointMatrix row column, pointMatrix row column⟩ (box column))
      (irMul (matrix row column) (box column))
    rw [irMul_eq_krMul (show (⟨pointMatrix row column, pointMatrix row column⟩ :
          Interval).IsProper from le_rfl) (box_proper column),
      irMul_eq_krMul (matrix_proper row column) (box_proper column)]
    exact included_krMul (show (⟨pointMatrix row column, pointMatrix row column⟩ :
          Interval).IsProper from le_rfl) (box_proper column)
      (matrix_proper row column) (box_proper column)
      ⟨(matrix_member row column).1, (matrix_member row column).2⟩ (included_refl _)
  have hrhs : Included ⟨pointRhs row, pointRhs row⟩ (rhs row) :=
    point_included (rhs_member row)
  have hchain := included_trans (included_add hpoint hrhs)
    (included_add hmatrix (included_refl (rhs row)))
  have hbox : Included (add (iMatVec matrix box row) (rhs row)) (box row) := by
    rw [formal row]
    exact included_refl _
  exact included_trans hchain hbox

lemma matVec_sub {n : Nat} (matrix : Matrix (n + 1))
    (left right : Vector (n + 1)) :
    matVec matrix (left - right) = matVec matrix left - matVec matrix right := by
  funext row
  show (∑ column, matrix row column * (left column - right column)) =
    (∑ column, matrix row column * left column) -
      ∑ column, matrix row column * right column
  rw [← Finset.sum_sub_distrib]
  apply Finset.sum_congr rfl
  intro column _
  ring

lemma matVec_zero {n : Nat} (matrix : Matrix (n + 1)) :
    matVec matrix (0 : Vector (n + 1)) = 0 := by
  funext row
  show (∑ column, matrix row column * 0) = 0
  simp

/-- Mayer–Warnke, part (ii), uniqueness: a left inverse of `I - C` makes the
point system `x = C x + d` have at most one solution. -/
theorem unique_solution_of_left_inverse {n : Nat} (matrix inverse : Matrix (n + 1))
    (rhs first second : Vector (n + 1))
    (left_inverse : matMul inverse (sub one matrix) = one)
    (first_solves : first = matVec matrix first + rhs)
    (second_solves : second = matVec matrix second + rhs) :
    first = second := by
  have hdifference : first - second = matVec matrix (first - second) := by
    conv_lhs => rw [first_solves, second_solves]
    rw [matVec_sub]
    funext row
    show matVec matrix first row + rhs row -
        (matVec matrix second row + rhs row) =
      matVec matrix first row - matVec matrix second row
    ring
  have hzero : matVec (sub one matrix) (first - second) = 0 := by
    calc
      matVec (sub one matrix) (first - second)
          = (first - second) - matVec matrix (first - second) :=
          sub_one_matVec _ _
      _ = (first - second) - (first - second) := by rw [← hdifference]
      _ = 0 := sub_self _
  have himage : matVec inverse (matVec (sub one matrix) (first - second)) =
      first - second := by
    rw [← matVec_matMul, left_inverse, matVec_one]
  rw [hzero, matVec_zero] at himage
  exact sub_eq_zero.mp himage.symm

/-- Mayer–Warnke, part (ii), forward half: if one solution of the point system
lies in the box and solutions are unique, every solution lies in the box. -/
theorem solution_member_of_box_witness {n : Nat} (matrix inverse : Matrix (n + 1))
    (rhs witness solution : Vector (n + 1)) (box : IVector n)
    (left_inverse : matMul inverse (sub one matrix) = one)
    (witness_member : boxMember box witness)
    (witness_solves : witness = matVec matrix witness + rhs)
    (solution_solves : solution = matVec matrix solution + rhs) :
    boxMember box solution := by
  have hunique := unique_solution_of_left_inverse matrix inverse rhs witness
    solution left_inverse witness_solves solution_solves
  rw [← hunique]
  exact witness_member

end MayerWarnkeCore

end IntvalpyKernel
