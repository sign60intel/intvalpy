import kernel.Basic

/-!
Book §5.2, theorem 5.2.5 (vertices of the intersection with an orthant):
the polyhedral core of the vertex characterization.

For a finite system of linear inequalities
`rows : Fin (m+1) → (Fin n → ℚ) × ℚ` and a point of the polyhedron, a vertex
is a point that is not the midpoint of two distinct points of the polyhedron.
This file machine-checks the standard active-set characterization:

* `DirectionFree`: every direction that keeps all active rows unchanged is
  zero;
* `direction_free_of_vertex`: a vertex is direction-free (otherwise a small
  step in the direction stays in the polyhedron on both sides);
* `vertex_of_direction_free`: conversely, if a midpoint of two points of the
  polyhedron is direction-free, the two points coincide.

* `exists_active_linearIndependent`: from direction-freeness one extracts
  `n` active rows whose normals are linearly independent: the active normals
  span the whole space (otherwise a nonzero direction would vanish on all of
  them), and a spanning family contains a basis of cardinality `n`.

The polyhedral algorithms are not claimed.
-/

namespace IntvalpyKernel

namespace PolyhedralVertexCore

open BigOperators

set_option maxHeartbeats 800000

variable {n m : Nat}

/-- A row of a linear inequality system: normal and right-hand side. -/
abbrev Row (n : Nat) := (Fin n → ℚ) × ℚ

/-- Dot product of a normal with a point. -/
def rowDot (normal point : Fin n → ℚ) : ℚ :=
  ∑ k, normal k * point k

/-- Membership in the polyhedron defined by the rows. -/
def Polyhedron (rows : Fin (m + 1) → Row n) (point : Fin n → ℚ) : Prop :=
  ∀ i, rowDot (rows i).1 point ≤ (rows i).2

/-- The row is active at the point. -/
def Active (rows : Fin (m + 1) → Row n) (point : Fin n → ℚ)
    (i : Fin (m + 1)) : Prop :=
  rowDot (rows i).1 point = (rows i).2

/-- A vertex: a point of the polyhedron that is not the midpoint of two
distinct points of it. -/
def Vertex (rows : Fin (m + 1) → Row n) (point : Fin n → ℚ) : Prop :=
  Polyhedron rows point ∧
    ∀ left right, Polyhedron rows left → Polyhedron rows right →
      point = (fun k => (left k + right k) / 2) → left = point

/-- Active rows determine the point: every direction vanishing on the active
rows is zero. -/
def DirectionFree (rows : Fin (m + 1) → Row n) (point : Fin n → ℚ) : Prop :=
  ∀ direction : Fin n → ℚ,
    (∀ i, Active rows point i → rowDot (rows i).1 direction = 0) →
      direction = 0

lemma rowDot_zero (normal : Fin n → ℚ) : rowDot normal 0 = 0 := by
  unfold rowDot
  simp

lemma rowDot_add (normal left right : Fin n → ℚ) :
    rowDot normal (fun k => left k + right k) =
      rowDot normal left + rowDot normal right := by
  unfold rowDot
  rw [← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro k _
  ring

lemma rowDot_smul (normal : Fin n → ℚ) (scalar : ℚ) (point : Fin n → ℚ) :
    rowDot normal (fun k => scalar * point k) = scalar * rowDot normal point := by
  unfold rowDot
  rw [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro k _
  ring

lemma rowDot_sub (normal left right : Fin n → ℚ) :
    rowDot normal (fun k => left k - right k) =
      rowDot normal left - rowDot normal right := by
  unfold rowDot
  rw [← Finset.sum_sub_distrib]
  apply Finset.sum_congr rfl
  intro k _
  ring

/-- The step-size arithmetic: a positive lower bound on the slack and an upper
bound on the direction control the step. -/
lemma step_bound_generic {rows : Fin (m + 1) → Row n}
    {point direction : Fin n → ℚ} {minSlack maxAbs : ℚ}
    (minSlack_nonneg : 0 ≤ minSlack)
    (slack_nonneg : ∀ i, 0 ≤ (rows i).2 - rowDot (rows i).1 point)
    (direction_abs : ∀ i, |rowDot (rows i).1 direction| ≤ maxAbs)
    (vanishing : ∀ i, Active rows point i →
      rowDot (rows i).1 direction = 0)
    (slack_lower : ∀ i, ¬ Active rows point i →
      minSlack ≤ (rows i).2 - rowDot (rows i).1 point) :
    ∀ i, minSlack / (1 + maxAbs) * |rowDot (rows i).1 direction| ≤
      (rows i).2 - rowDot (rows i).1 point := by
  intro i
  by_cases active : Active rows point i
  · rw [vanishing i active, abs_zero, mul_zero]
    exact slack_nonneg i
  · have maxAbs_nonneg : 0 ≤ maxAbs := le_trans (abs_nonneg _) (direction_abs i)
    have ratio : |rowDot (rows i).1 direction| / (1 + maxAbs) ≤ 1 := by
      rw [div_le_one (by linarith)]
      linarith [direction_abs i]
    calc minSlack / (1 + maxAbs) * |rowDot (rows i).1 direction|
        = |rowDot (rows i).1 direction| / (1 + maxAbs) * minSlack := by ring
      _ ≤ 1 * minSlack := mul_le_mul_of_nonneg_right ratio minSlack_nonneg
      _ ≤ (rows i).2 - rowDot (rows i).1 point := by
          rw [one_mul]
          exact slack_lower i active

/-- The shared step: a positive step keeping `x ± step d` in the polyhedron
contradicts extremality. -/
lemma step_contradiction {rows : Fin (m + 1) → Row n} {point direction : Fin n → ℚ}
    (member : Polyhedron rows point)
    (extremal : ∀ left right, Polyhedron rows left → Polyhedron rows right →
      point = (fun k => (left k + right k) / 2) → left = point)
    (nonzero : direction ≠ 0)
    (step : ℚ) (step_pos : 0 < step)
    (step_bound : ∀ i, step * |rowDot (rows i).1 direction| ≤
      (rows i).2 - rowDot (rows i).1 point) : False := by
  have left_member : Polyhedron rows (fun k => point k + step * direction k) := by
    intro i
    have bounded := step_bound i
    have split : rowDot (rows i).1 (fun k => point k + step * direction k) =
        rowDot (rows i).1 point + step * rowDot (rows i).1 direction := by
      rw [show (fun k => point k + step * direction k) =
          fun k => point k + (fun j => step * direction j) k from rfl,
        rowDot_add, rowDot_smul]
    rw [split]
    have upper := le_abs_self (step * rowDot (rows i).1 direction)
    rw [abs_mul, abs_of_pos step_pos] at upper
    linarith [member i, upper, bounded]
  have right_member : Polyhedron rows (fun k => point k - step * direction k) := by
    intro i
    have bounded := step_bound i
    have split : rowDot (rows i).1 (fun k => point k - step * direction k) =
        rowDot (rows i).1 point - step * rowDot (rows i).1 direction := by
      rw [show (fun k => point k - step * direction k) =
          fun k => point k - (fun j => step * direction j) k from rfl,
        rowDot_sub, rowDot_smul]
    rw [split]
    have lower := neg_abs_le (step * rowDot (rows i).1 direction)
    rw [abs_mul, abs_of_pos step_pos] at lower
    linarith [member i, lower, bounded]
  have midpoint : point = (fun k => ((point k + step * direction k) +
      (point k - step * direction k)) / 2) := by
    funext k
    ring
  have left_eq := extremal _ _ left_member right_member midpoint
  have distinct : (fun k => point k + step * direction k) ≠
      (fun k => point k - step * direction k) := by
    intro equal
    apply nonzero
    funext k
    have entry := congrFun equal k
    have multiplied : step * direction k = 0 := by linarith
    exact (mul_eq_zero.mp multiplied).resolve_left (ne_of_gt step_pos)
  apply distinct
  funext k
  have left_value := congrFun left_eq k
  have middle_value := congrFun midpoint k
  linarith

/-- A vertex is direction-free. -/
theorem direction_free_of_vertex {rows : Fin (m + 1) → Row n}
    {point : Fin n → ℚ} (vertex : Vertex rows point) :
    DirectionFree rows point := by
  rintro direction vanishing
  by_contra nonzero
  classical
  rcases vertex with ⟨member, extremal⟩
  have slack_nonneg : ∀ i, 0 ≤ (rows i).2 - rowDot (rows i).1 point :=
    fun i => by linarith [member i]
  -- maximum of the direction row products
  have maxAbs_nonneg : 0 ≤ Finset.univ.sup'
      Finset.univ_nonempty (fun i => |rowDot (rows i).1 direction|) :=
    le_trans (abs_nonneg _)
      (Finset.le_sup' (fun i => |rowDot (rows i).1 direction|)
        (Finset.mem_univ (0 : Fin (m + 1))))
  rcases em (Finset.univ.filter (fun i => ¬ Active rows point i)).Nonempty with
    inactive | none
  · let slackSet : Finset ℚ :=
      (Finset.univ.filter (fun i => ¬ Active rows point i)).image
        (fun i => (rows i).2 - rowDot (rows i).1 point)
    have slackSet_nonempty : slackSet.Nonempty := inactive.image _
    have min_pos : 0 < slackSet.min' slackSet_nonempty := by
      have member := Finset.min'_mem slackSet slackSet_nonempty
      obtain ⟨chosen, chosen_member, chosen_value⟩ := Finset.mem_image.mp member
      have positive : 0 < (rows chosen).2 - rowDot (rows chosen).1 point := by
        have not_active := (Finset.mem_filter.mp chosen_member).2
        by_contra not_positive
        exact not_active (by
          show rowDot (rows chosen).1 point = (rows chosen).2
          linarith [slack_nonneg chosen, le_of_not_gt not_positive])
      rwa [← chosen_value]
    apply step_contradiction member extremal nonzero
      (slackSet.min' slackSet_nonempty /
        (1 + Finset.univ.sup' Finset.univ_nonempty
          (fun i => |rowDot (rows i).1 direction|)))
    · exact div_pos min_pos (by linarith [maxAbs_nonneg])
    · apply step_bound_generic (le_of_lt min_pos) slack_nonneg
      · intro i
        exact Finset.le_sup' (fun i => |rowDot (rows i).1 direction|)
          (Finset.mem_univ i)
      · exact fun i active => vanishing i active
      · intro i not_active
        apply Finset.min'_le
        exact Finset.mem_image.mpr ⟨i,
          Finset.mem_filter.mpr ⟨Finset.mem_univ i, not_active⟩, rfl⟩
  · apply step_contradiction member extremal nonzero 1 (by norm_num)
    intro i
    have all_active : Active rows point i := by
      by_contra not_active
      apply none
      exact ⟨i, Finset.mem_filter.mpr ⟨Finset.mem_univ i, not_active⟩⟩
    rw [vanishing i all_active, abs_zero, mul_zero]
    exact slack_nonneg i

/-- Conversely, a midpoint that is direction-free forces the two endpoints to
coincide. -/
theorem vertex_of_direction_free {rows : Fin (m + 1) → Row n}
    {point left right : Fin n → ℚ} (free : DirectionFree rows point)
    (left_member : Polyhedron rows left)
    (right_member : Polyhedron rows right)
    (midpoint : point = fun k => (left k + right k) / 2) :
    left = point := by
  have direction_zero : (fun k => left k - right k) = 0 := by
    apply free
    intro i active
    have left_bound := left_member i
    have right_bound := right_member i
    have middle_value : rowDot (rows i).1 point = (rows i).2 := active
    rw [midpoint] at middle_value
    have split : rowDot (rows i).1 (fun k => (left k + right k) / 2) =
        (rowDot (rows i).1 left + rowDot (rows i).1 right) / 2 := by
      rw [show (fun k => (left k + right k) / 2) =
          fun k => (1 / 2) * (fun j => left j + right j) k from by
            funext k
            ring,
        rowDot_smul, rowDot_add]
      ring
    rw [split] at middle_value
    rw [rowDot_sub]
    linarith
  funext k
  have difference : left k - right k = 0 := by
    simpa using congrFun direction_zero k
  have middle : point k = (left k + right k) / 2 := congrFun midpoint k
  linarith

theorem exists_active_linearIndependent {rows : Fin (m + 1) → Row n}
    {point : Fin n → ℚ} (free : DirectionFree rows point) :
    ∃ sel : Fin n → Fin (m + 1),
      (∀ j, Active rows point (sel j)) ∧
      LinearIndependent ℚ (fun j => (rows (sel j)).1) := by
  classical
  let α := {i : Fin (m + 1) // Active rows point i}
  let v : α → Fin n → ℚ := fun i => (rows i.1).1
  have hrow : Submodule.span ℚ (Set.range v) = ⊤ := by
    apply Submodule.eq_top_of_finrank_eq
    let A : Matrix α (Fin n) ℚ := fun i k => v i k
    have hker : LinearMap.ker A.mulVecLin = ⊥ := by
      rw [Submodule.eq_bot_iff]
      intro x hx
      rw [LinearMap.mem_ker] at hx
      have hx0 : A.mulVec x = 0 := by
        rw [← Matrix.mulVecLin_apply]
        exact hx
      have hzero : x = 0 := by
        apply free
        intro i active
        have entry := congrFun hx0 ⟨i, active⟩
        simpa [A, v, Matrix.mulVec, dotProduct, rowDot] using entry
      exact hzero
    have hrange : Module.finrank ℚ (LinearMap.range A.mulVecLin) = n := by
      have h := LinearMap.finrank_range_add_finrank_ker A.mulVecLin
      rw [hker, finrank_bot, Module.finrank_fintype_fun_eq_card, Fintype.card_fin] at h
      omega
    have hrank : A.rank = n := by
      rw [← Matrix.finrank_range_mulVecLin]
      exact hrange
    have hcol : A.transpose.col = v := by
      funext i k
      rw [Matrix.col_apply, Matrix.transpose_apply]
    have h := Matrix.finrank_span_range_col A.transpose
    rw [hcol, Matrix.rank_transpose, hrank] at h
    rw [h, Module.finrank_fintype_fun_eq_card, Fintype.card_fin]
  obtain ⟨κ, a, hinj, hspan, hind⟩ := exists_linearIndependent' ℚ v
  letI : Fintype κ := Fintype.ofInjective a hinj
  have hspan_top : Submodule.span ℚ (Set.range (v ∘ a)) = ⊤ := by
    rw [hspan, hrow]
  let basis : Module.Basis κ ℚ (Fin n → ℚ) :=
    Module.Basis.mk hind (by rw [hspan_top])
  have hcard : Fintype.card κ = n := by
    have h := Module.finrank_eq_card_basis basis
    rw [Module.finrank_fintype_fun_eq_card, Fintype.card_fin] at h
    exact h.symm
  let e : κ ≃ Fin n := Fintype.equivFinOfCardEq hcard
  refine ⟨fun j => (a (e.symm j)).1, fun j => (a (e.symm j)).2, ?_⟩
  have hcomp : LinearIndependent ℚ ((v ∘ a) ∘ e.symm) :=
    hind.comp e.symm e.symm.injective
  exact hcomp

end PolyhedralVertexCore

end IntvalpyKernel
