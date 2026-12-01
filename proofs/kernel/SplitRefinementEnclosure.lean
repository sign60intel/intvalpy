import kernel.KernelMathlib
import kernel.Basic
import kernel.RationalExpressionCore

/-!
Post-Stage 6 algebraic core: one-step split refinement enclosure for rational
polynomial DAGs.

The machine-checked statement says that if a rational point lies in a parent
box, then evaluating a finite polynomial DAG at that point is included in the
interval hull of the DAG evaluations on the two boxes obtained by splitting the
parent at one coordinate. This is a rational-point enclosure only. No claim is
made about solution sets, optimality, division, powers, transcendental
functions, compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64
conformance.
-/

namespace IntvalpyKernel

namespace SplitRefinementEnclosure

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

/-- Every coordinate of a box is a proper rational interval. -/
def boxProper {n : Nat} (box : Box n) : Prop :=
  ∀ index, IsProper (box index)

/-- Endpointwise inclusion of rational boxes. -/
def boxIncluded {n : Nat} (inner outer : Box n) : Prop :=
  ∀ index, Included (inner index) (outer index)

/-- Split one coordinate at a cut, keeping the other coordinates unchanged. -/
def splitBox {n : Nat} (box : Box n) (coordinate : Fin n) (cut : ℚ) :
    Box n × Box n :=
  (fun index =>
    if index = coordinate then ⟨(box index).lower, cut⟩ else box index,
   fun index =>
    if index = coordinate then ⟨cut, (box index).upper⟩ else box index)

/-- Endpointwise hull of two rational intervals. -/
def intervalHull (left right : Interval) : Interval where
  lower := min left.lower right.lower
  upper := max left.upper right.upper

theorem pointBox_proper {n : Nat} (point : Fin n → ℚ) : boxProper (pointBox point) := by
  intro index
  change point index ≤ point index
  exact le_rfl

theorem point_box_included_iff {n : Nat} {box : Box n} {point : Fin n → ℚ} :
    boxIncluded (pointBox point) box ↔ pointInBox box point := by
  constructor <;> intro hypothesis index
  · exact hypothesis index
  · exact hypothesis index

theorem included_intervalHull_left (left right : Interval) :
    Included left (intervalHull left right) := by
  constructor
  · dsimp [intervalHull]
    exact min_le_left _ _
  · dsimp [intervalHull]
    exact le_max_left _ _

theorem included_intervalHull_right (left right : Interval) :
    Included right (intervalHull left right) := by
  constructor
  · dsimp [intervalHull]
    exact min_le_right _ _
  · dsimp [intervalHull]
    exact le_max_right _ _

theorem included_transitive {inner middle outer : Interval}
    (inner_middle : Included inner middle) (middle_outer : Included middle outer) :
    Included inner outer := by
  rcases inner_middle with ⟨outer_lower_le_inner_lower, inner_upper_le_middle_upper⟩
  rcases middle_outer with ⟨middle_lower_le_outer_lower, middle_upper_le_outer_upper⟩
  exact
    ⟨le_trans middle_lower_le_outer_lower outer_lower_le_inner_lower,
      le_trans inner_upper_le_middle_upper middle_upper_le_outer_upper⟩

theorem split_boxes_proper {n : Nat} (box : Box n) (parent_proper : boxProper box)
    (coordinate : Fin n) (cut : ℚ)
    (cut_lower : (box coordinate).lower ≤ cut)
    (cut_upper : cut ≤ (box coordinate).upper) :
    boxProper (splitBox box coordinate cut).1 ∧
      boxProper (splitBox box coordinate cut).2 := by
  constructor
  · intro index
    by_cases hindex : index = coordinate
    · subst index
      simpa [splitBox, IsProper] using cut_lower
    · simpa [splitBox, hindex] using parent_proper index
  · intro index
    by_cases hindex : index = coordinate
    · subst index
      simpa [splitBox, IsProper] using cut_upper
    · simpa [splitBox, hindex] using parent_proper index

theorem split_boxes_subset_parent {n : Nat} (box : Box n)
    (coordinate : Fin n) (cut : ℚ)
    (cut_lower : (box coordinate).lower ≤ cut)
    (cut_upper : cut ≤ (box coordinate).upper) :
    boxIncluded (splitBox box coordinate cut).1 box ∧
      boxIncluded (splitBox box coordinate cut).2 box := by
  constructor
  · intro index
    by_cases hindex : index = coordinate
    · subst index
      simpa [splitBox, Included] using
        (show (box coordinate).lower ≤ (box coordinate).lower ∧
            cut ≤ (box coordinate).upper from ⟨le_rfl, cut_upper⟩)
    · simp [splitBox, hindex, Included]
  · intro index
    by_cases hindex : index = coordinate
    · subst index
      simpa [splitBox, Included] using
        (show (box coordinate).lower ≤ cut ∧
            (box coordinate).upper ≤ (box coordinate).upper from ⟨cut_lower, le_rfl⟩)
    · simp [splitBox, hindex, Included]

theorem point_in_split_box {n : Nat} (box : Box n) (coordinate : Fin n)
    (cut : ℚ) {point : Fin n → ℚ} (point_in_parent : pointInBox box point) :
    pointInBox (splitBox box coordinate cut).1 point ∨
      pointInBox (splitBox box coordinate cut).2 point := by
  by_cases hle : point coordinate ≤ cut
  · left
    intro index
    by_cases hindex : index = coordinate
    · subst index
      simpa [splitBox] using
        (show (box coordinate).lower ≤ point coordinate ∧
            point coordinate ≤ cut from ⟨(point_in_parent coordinate).1, hle⟩)
    · simpa [splitBox, hindex] using point_in_parent index
  · right
    have hcut_le : cut ≤ point coordinate := le_of_lt (lt_of_not_ge hle)
    intro index
    by_cases hindex : index = coordinate
    · subst index
      simpa [splitBox] using
        (show cut ≤ point coordinate ∧
            point coordinate ≤ (box coordinate).upper from ⟨hcut_le, (point_in_parent coordinate).2⟩)
    · simpa [splitBox, hindex] using point_in_parent index

/-- One-step split refinement enclosure for finite rational polynomial DAGs. -/
theorem split_refinement_polynomial_dag_enclosure {n : Nat}
    (dag : PolynomialDag n)
    (constants_proper : constantsProper dag)
    {parent : Box n} (parent_proper : boxProper parent)
    (coordinate : Fin n) (cut : ℚ)
    (cut_lower : (parent coordinate).lower ≤ cut)
    (cut_upper : cut ≤ (parent coordinate).upper)
    {point : Fin n → ℚ} (point_in_parent : pointInBox parent point) :
    Included
      (evaluate dag (pointBox point))
      (intervalHull
        (evaluate dag (splitBox parent coordinate cut).1)
        (evaluate dag (splitBox parent coordinate cut).2)) := by
  have halves_proper :=
    split_boxes_proper parent parent_proper coordinate cut cut_lower cut_upper
  have point_member := point_in_split_box parent coordinate cut point_in_parent
  rcases point_member with point_lower | point_upper
  · have point_included :
        boxIncluded (pointBox point) (splitBox parent coordinate cut).1 :=
      point_box_included_iff.mpr point_lower
    have value_included :=
      rational_polynomial_dag_inclusion_core
        dag constants_proper (pointBox_proper point) halves_proper.1 point_included
    exact included_transitive value_included
      (included_intervalHull_left
        (evaluate dag (splitBox parent coordinate cut).1)
        (evaluate dag (splitBox parent coordinate cut).2))
  · have point_included :
        boxIncluded (pointBox point) (splitBox parent coordinate cut).2 :=
      point_box_included_iff.mpr point_upper
    have value_included :=
      rational_polynomial_dag_inclusion_core
        dag constants_proper (pointBox_proper point) halves_proper.2 point_included
    exact included_transitive value_included
      (included_intervalHull_right
        (evaluate dag (splitBox parent coordinate cut).1)
        (evaluate dag (splitBox parent coordinate cut).2))

end SplitRefinementEnclosure

end IntvalpyKernel
