import kernel.KernelMathlib
import kernel.Basic
import kernel.RationalExpressionCore

/-!
Post-Stage 6 algebraic core: family-hull enclosure for rational polynomial DAGs.

The machine-checked statement says that if a rational point belongs to one box
of a nonempty finite family of proper rational boxes, then evaluating a finite
polynomial DAG at that point is included in the DAG evaluation on the
componentwise hull of the family. This is a rational-point enclosure only. No
claim is made about solution sets, optimality, division, powers, transcendental
functions, compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64
conformance.
-/

namespace IntvalpyKernel

namespace MultiBoxHullEnclosure

open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.RationalExpressionCore
open _root_.IntvalpyKernel.RationalExpressionCore.PolynomialDag

set_option maxHeartbeats 800000

abbrev Box (n : Nat) := Fin n → Interval

/-- A rational point box, used as the inner DAG input. -/
def pointBox {n : Nat} (point : Fin n → ℚ) : Box n :=
  fun index => ⟨point index, point index⟩

/-- Endpoint membership for a rational point. -/
def pointInBox {n : Nat} (box : Box n) (point : Fin n → ℚ) : Prop :=
  ∀ index, (box index).lower ≤ point index ∧ point index ≤ (box index).upper

/-- Membership in one member of a finite box family. -/
def pointInFamily {n m : Nat} (boxes : Fin m → Box n) (point : Fin n → ℚ) :
    Prop :=
  ∃ index, pointInBox (boxes index) point

/-- Every coordinate of a box is a proper rational interval. -/
def boxProper {n : Nat} (box : Box n) : Prop :=
  ∀ index, IsProper (box index)

/-- Endpointwise inclusion of rational boxes. -/
def boxIncluded {n : Nat} (inner outer : Box n) : Prop :=
  ∀ index, Included (inner index) (outer index)

/-- Componentwise hull of a nonempty finite family of rational boxes. -/
def familyHull {n m : Nat} [Nonempty (Fin m)]
    (boxes : Fin m → Box n) : Box n :=
  fun index =>
    let lowerValues :=
      Finset.univ.image (fun member : Fin m => (boxes member index).lower)
    let upperValues :=
      Finset.univ.image (fun member : Fin m => (boxes member index).upper)
    ⟨lowerValues.min' (Finset.image_nonempty.mpr Finset.univ_nonempty),
      upperValues.max' (Finset.image_nonempty.mpr Finset.univ_nonempty)⟩

theorem pointBox_proper {n : Nat} (point : Fin n → ℚ) : boxProper (pointBox point) := by
  intro index
  change point index ≤ point index
  exact le_rfl

theorem point_box_included_iff {n : Nat} {box : Box n} {point : Fin n → ℚ} :
    boxIncluded (pointBox point) box ↔ pointInBox box point := by
  constructor <;> intro hypothesis index
  · exact hypothesis index
  · exact hypothesis index

theorem included_transitive {inner middle outer : Interval}
    (inner_middle : Included inner middle) (middle_outer : Included middle outer) :
    Included inner outer := by
  rcases inner_middle with ⟨outer_lower_le_inner_lower, inner_upper_le_middle_upper⟩
  rcases middle_outer with ⟨middle_lower_le_outer_lower, middle_upper_le_outer_upper⟩
  exact
    ⟨le_trans middle_lower_le_outer_lower outer_lower_le_inner_lower,
      le_trans inner_upper_le_middle_upper middle_upper_le_outer_upper⟩

theorem family_hull_lower_le_member {n m : Nat} [Nonempty (Fin m)]
    (boxes : Fin m → Box n) (member : Fin m) (coordinate : Fin n) :
    (familyHull boxes coordinate).lower ≤ (boxes member coordinate).lower := by
  unfold familyHull
  apply Finset.min'_le
  exact Finset.mem_image.mpr ⟨member, Finset.mem_univ member, rfl⟩

theorem member_upper_le_family_hull_upper {n m : Nat} [Nonempty (Fin m)]
    (boxes : Fin m → Box n) (member : Fin m) (coordinate : Fin n) :
    (boxes member coordinate).upper ≤ (familyHull boxes coordinate).upper := by
  unfold familyHull
  apply Finset.le_max'
  exact Finset.mem_image.mpr ⟨member, Finset.mem_univ member, rfl⟩

theorem family_hull_contains_member {n m : Nat} [Nonempty (Fin m)]
    (boxes : Fin m → Box n) (member : Fin m) :
    boxIncluded (boxes member) (familyHull boxes) := by
  intro coordinate
  exact ⟨family_hull_lower_le_member boxes member coordinate,
    member_upper_le_family_hull_upper boxes member coordinate⟩

theorem family_hull_proper {n m : Nat} [Nonempty (Fin m)]
    (boxes : Fin m → Box n) (boxes_proper : ∀ member, boxProper (boxes member)) :
    boxProper (familyHull boxes) := by
  let member : Fin m := Classical.choice (inferInstance : Nonempty (Fin m))
  intro coordinate
  exact le_trans (family_hull_lower_le_member boxes member coordinate)
    (le_trans (boxes_proper member coordinate)
      (member_upper_le_family_hull_upper boxes member coordinate))

/-- Family-hull enclosure for finite rational polynomial DAGs. -/
theorem rational_polynomial_dag_family_hull_enclosure {n m : Nat}
    [Nonempty (Fin m)]
    (dag : PolynomialDag n)
    (constants_proper : constantsProper dag)
    {boxes : Fin m → Box n} (boxes_proper : ∀ member, boxProper (boxes member))
    {point : Fin n → ℚ} (point_in_family : pointInFamily boxes point) :
    Included (evaluate dag (pointBox point))
      (evaluate dag (familyHull boxes)) := by
  rcases point_in_family with ⟨member, point_in_member⟩
  have point_included : boxIncluded (pointBox point) (boxes member) :=
    point_box_included_iff.mpr point_in_member
  have point_value_in_member :=
    rational_polynomial_dag_inclusion_core dag constants_proper
      (pointBox_proper point) (boxes_proper member) point_included
  have member_included : boxIncluded (boxes member) (familyHull boxes) :=
    family_hull_contains_member boxes member
  have member_value_in_hull :=
    rational_polynomial_dag_inclusion_core dag constants_proper
      (boxes_proper member) (family_hull_proper boxes boxes_proper) member_included
  exact included_transitive point_value_in_member member_value_in_hull

end MultiBoxHullEnclosure

end IntvalpyKernel
