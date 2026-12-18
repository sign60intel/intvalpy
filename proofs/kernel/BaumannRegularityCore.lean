import kernel.NewtonUniquenessCore

/-!
Book §2.5, theorem 2.5.3 (Baumann's criterion): an interval matrix is
nonsingular iff the determinants of all its vertex matrices have one sign.

This file machine-checks the sufficiency direction over the rationals.  A
member of an interval matrix with bounds `lower <= upper` is a matrix
`member` with `lower <= member <= upper` entrywise, and the vertices are
the matrices where every entry is an endpoint.

* `positive_of_affine_vertices`: a function on a rational cube that is
  affine in each coordinate separately and positive at every vertex of the
  cube is positive on the whole cube.  The proof replaces coordinates one
  by one by an endpoint that does not increase the value.
* `det_affine_entry`: the determinant of the affine family
  `lower + parameter * (upper - lower)` is affine in each single parameter
  entry (column linearity of the determinant).
* `det_ne_zero_of_vertex_sign`: if there is a common sign `sign` with
  `sign * det(vertex) > 0` for every vertex, then every member has nonzero
  determinant.

The necessity direction (opposite vertex signs imply a singular member) is
the book's Bolzano-Cauchy argument over the reals: a rational singular
member need not exist (the determinant along an edge can be `t^2 - 1/2`),
so it is not claimed here.
-/

namespace IntvalpyKernel

namespace BaumannRegularity

open BigOperators
open _root_.IntvalpyKernel.NeumannRegularity

set_option maxHeartbeats 2000000

noncomputable section

/-- A function on a rational cube that is affine in each coordinate and
positive at every vertex is positive on the cube. -/
theorem positive_of_affine_vertices {ι : Type} [Fintype ι] [DecidableEq ι]
    (f : (ι → ℚ) → ℚ)
    (affine : ∀ (point : ι → ℚ) (index : ι),
      f point =
        (1 - point index) * f (Function.update point index 0) +
        point index * f (Function.update point index 1))
    (vertices_positive : ∀ point : ι → ℚ,
      (∀ index, point index = 0 ∨ point index = 1) → 0 < f point)
    (point : ι → ℚ)
    (unit : ∀ index, 0 ≤ point index ∧ point index ≤ 1) :
    0 < f point := by
  have vertex_step : ∀ cube : Finset ι, ∃ vertex : ι → ℚ,
      (∀ index ∈ cube, vertex index = 0 ∨ vertex index = 1) ∧
      (∀ index ∉ cube, vertex index = point index) ∧
      f vertex ≤ f point := by
    intro cube
    induction cube using Finset.induction_on with
    | empty => exact ⟨point,
        fun index member => absurd member (by simp),
        fun index _ => rfl, le_rfl⟩
    | insert index cube fresh ih =>
        obtain ⟨vertex, is_vertex, outside, bounded⟩ := ih
        have at_index : vertex index = point index := outside index fresh
        rcases le_total (f (Function.update vertex index 0))
            (f (Function.update vertex index 1)) with lower_le | upper_le
        · refine ⟨Function.update vertex index 0, ?_, ?_, ?_⟩
          · intro other member
            by_cases same : other = index
            · rw [same, Function.update_self]
              left
              rfl
            · rw [Function.update_of_ne same]
              exact is_vertex other (by
                rcases Finset.mem_insert.mp member with equal | inside
                · exact absurd equal same
                · exact inside)
          · intro other member
            have different : other ≠ index := by
              intro equal
              exact member (by rw [equal]; exact Finset.mem_insert_self _ _)
            rw [Function.update_of_ne different]
            exact outside other (by
              intro inside
              exact member (Finset.mem_insert_of_mem inside))
          · have expanded := affine vertex index
            rw [at_index] at expanded
            have point_unit := unit index
            nlinarith [expanded, lower_le, bounded]
        · refine ⟨Function.update vertex index 1, ?_, ?_, ?_⟩
          · intro other member
            by_cases same : other = index
            · rw [same, Function.update_self]
              right
              rfl
            · rw [Function.update_of_ne same]
              exact is_vertex other (by
                rcases Finset.mem_insert.mp member with equal | inside
                · exact absurd equal same
                · exact inside)
          · intro other member
            have different : other ≠ index := by
              intro equal
              exact member (by rw [equal]; exact Finset.mem_insert_self _ _)
            rw [Function.update_of_ne different]
            exact outside other (by
              intro inside
              exact member (Finset.mem_insert_of_mem inside))
          · have expanded := affine vertex index
            rw [at_index] at expanded
            have point_unit := unit index
            nlinarith [expanded, upper_le, bounded]
  obtain ⟨vertex, is_vertex, _, bounded⟩ := vertex_step Finset.univ
  exact lt_of_lt_of_le
    (vertices_positive vertex
      (fun index => is_vertex index (Finset.mem_univ index))) bounded

/-- Vertex matrix of an interval matrix for a choice vector. -/
def vertexMatrix {n : Nat} (lower upper : Matrix n)
    (choice : Fin n × Fin n → ℚ) : Matrix n :=
  fun row column =>
    if choice (row, column) = 0 then lower row column else upper row column

/-- Affine family of member matrices. -/
def familyMatrix {n : Nat} (lower upper : Matrix n)
    (parameter : Fin n × Fin n → ℚ) : Matrix n :=
  fun row column =>
    lower row column +
      parameter (row, column) * (upper row column - lower row column)

/-- Determinant of the affine family is affine in each parameter entry. -/
theorem det_affine_entry {n : Nat} (lower upper : Matrix n)
    (parameter : Fin n × Fin n → ℚ) (index : Fin n × Fin n) :
    Matrix.det (familyMatrix lower upper parameter) =
      (1 - parameter index) *
        Matrix.det (familyMatrix lower upper
          (Function.update parameter index 0)) +
      parameter index *
        Matrix.det (familyMatrix lower upper
          (Function.update parameter index 1)) := by
  obtain ⟨row, column⟩ := index
  let F : _root_.Matrix (Fin n) (Fin n) ℚ := familyMatrix lower upper parameter
  have F_eq : F = familyMatrix lower upper parameter := rfl
  have update_family : ∀ scalar,
      familyMatrix lower upper
          (Function.update parameter (row, column) scalar) =
        _root_.Matrix.updateCol F column
          (fun coordinate =>
            F coordinate column +
              (scalar - parameter (row, column)) *
                (if coordinate = row then
                  upper row column - lower row column else 0)) := by
    intro scalar
    funext coordinate other
    by_cases same_column : other = column
    · subst same_column
      by_cases same_row : coordinate = row
      · subst same_row
        show lower coordinate other +
            Function.update parameter (coordinate, other) scalar
              (coordinate, other) *
              (upper coordinate other - lower coordinate other) =
          _root_.Matrix.updateCol F other
            (fun coordinate =>
              F coordinate other +
                (scalar - parameter (coordinate, other)) *
                  (if coordinate = coordinate then
                    upper coordinate other - lower coordinate other else 0))
            coordinate other
        rw [Function.update_self, _root_.Matrix.updateCol_self, if_pos rfl,
          F_eq]
        simp only [familyMatrix]
        ring
      · show lower coordinate other +
            Function.update parameter (row, other) scalar (coordinate, other) *
              (upper coordinate other - lower coordinate other) =
          _root_.Matrix.updateCol F other
            (fun coordinate =>
              F coordinate other +
                (scalar - parameter (row, other)) *
                  (if coordinate = row then
                    upper row other - lower row other else 0))
            coordinate other
        rw [Function.update_of_ne (fun equal => same_row (congrArg Prod.fst equal)),
          _root_.Matrix.updateCol_self, if_neg same_row, mul_zero, add_zero,
          F_eq]
        simp only [familyMatrix]
    · have different : ¬ (coordinate, other) = (row, column) := fun equal =>
        same_column (congrArg Prod.snd equal)
      show lower coordinate other +
          Function.update parameter (row, column) scalar (coordinate, other) *
            (upper coordinate other - lower coordinate other) =
        _root_.Matrix.updateCol F column
          (fun coordinate =>
            F coordinate column +
              (scalar - parameter (row, column)) *
                (if coordinate = row then
                  upper row column - lower row column else 0))
          coordinate other
      rw [Function.update_of_ne different,
        _root_.Matrix.updateCol_ne same_column, F_eq]
      simp only [familyMatrix]
  have self_column :
      _root_.Matrix.updateCol F column
        (fun coordinate => F coordinate column) = F := by
    funext coordinate other
    by_cases same : other = column
    · subst same
      simp [_root_.Matrix.updateCol]
    · simp [_root_.Matrix.updateCol, same]
  have unit_column : (fun coordinate : Fin n =>
      if coordinate = row then upper row column - lower row column else 0) =
      (upper row column - lower row column) •
        (Pi.single row (1 : ℚ)) := by
    funext coordinate
    rw [Pi.smul_apply]
    by_cases same : coordinate = row
    · rw [same, if_pos rfl, Pi.single_eq_same]
      simp
    · rw [if_neg same, Pi.single_eq_of_ne same]
      simp
  have split : ∀ scalar,
      (fun coordinate =>
        F coordinate column +
          (scalar - parameter (row, column)) *
            (if coordinate = row then
              upper row column - lower row column else 0)) =
      (fun coordinate => F coordinate column) +
        (scalar - parameter (row, column)) • (fun coordinate =>
          if coordinate = row then
            upper row column - lower row column else 0) := by
    intro scalar
    funext coordinate
    simp [Pi.add_apply, Pi.smul_apply]
  have at_zero : Matrix.det (familyMatrix lower upper
        (Function.update parameter (row, column) 0)) =
      Matrix.det F - parameter (row, column) *
        (upper row column - lower row column) *
          Matrix.det (_root_.Matrix.updateCol F column
            (Pi.single row (1 : ℚ))) := by
    rw [update_family 0, split 0, _root_.Matrix.det_updateCol_add,
      self_column, unit_column]
    simp only [_root_.Matrix.det_updateCol_smul]
    ring
  have at_one : Matrix.det (familyMatrix lower upper
        (Function.update parameter (row, column) 1)) =
      Matrix.det F + (1 - parameter (row, column)) *
        (upper row column - lower row column) *
          Matrix.det (_root_.Matrix.updateCol F column
            (Pi.single row (1 : ℚ))) := by
    rw [update_family 1, split 1, _root_.Matrix.det_updateCol_add,
      self_column, unit_column]
    simp only [_root_.Matrix.det_updateCol_smul]
    ring
  rw [at_zero, at_one, ← F_eq]
  ring

/-- Book theorem 2.5.3, sufficiency: when all vertex determinants share one
sign, no member is singular. -/
theorem det_ne_zero_of_vertex_sign {n : Nat}
    (lower upper : Matrix n) (sign : ℚ)
    (vertices : ∀ choice : Fin n × Fin n → ℚ,
      (∀ index, choice index = 0 ∨ choice index = 1) →
      0 < sign * Matrix.det (vertexMatrix lower upper choice))
    (member : Matrix n)
    (within : ∀ row column, lower row column ≤ member row column ∧
      member row column ≤ upper row column) :
    Matrix.det member ≠ 0 := by
  let parameter : Fin n × Fin n → ℚ := fun index =>
    if upper index.1 index.2 = lower index.1 index.2 then 0
    else (member index.1 index.2 - lower index.1 index.2) /
      (upper index.1 index.2 - lower index.1 index.2)
  have member_eq : familyMatrix lower upper parameter = member := by
    funext row column
    show lower row column +
        parameter (row, column) * (upper row column - lower row column) =
      member row column
    by_cases flat : upper row column = lower row column
    · have squeezed := within row column
      have flat_member : member row column = lower row column := by
        rw [flat] at squeezed
        linarith [squeezed.1, squeezed.2]
      have parameter_zero : parameter (row, column) = 0 := by
        unfold parameter
        rw [if_pos flat]
      rw [parameter_zero, flat_member]
      ring
    · have parameter_value : parameter (row, column) =
          (member row column - lower row column) /
            (upper row column - lower row column) := by
        unfold parameter
        rw [if_neg flat]
      rw [parameter_value, div_mul_cancel₀ _ (sub_ne_zero.mpr flat)]
      ring
  have unit : ∀ index, 0 ≤ parameter index ∧ parameter index ≤ 1 := by
    intro index
    obtain ⟨row, column⟩ := index
    show 0 ≤ (if upper row column = lower row column then (0 : ℚ)
        else (member row column - lower row column) /
          (upper row column - lower row column)) ∧
      (if upper row column = lower row column then (0 : ℚ)
        else (member row column - lower row column) /
          (upper row column - lower row column)) ≤ 1
    by_cases flat : upper row column = lower row column
    · rw [if_pos flat]
      exact ⟨le_rfl, zero_le_one⟩
    · rw [if_neg flat]
      have positive_width : 0 < upper row column - lower row column :=
        sub_pos.mpr (lt_of_le_of_ne
          (le_trans (within row column).1 (within row column).2)
          (Ne.symm flat))
      have lower_bound := (within row column).1
      have upper_bound := (within row column).2
      constructor
      · exact div_nonneg (by linarith) (le_of_lt positive_width)
      · rw [div_le_one positive_width]
        linarith
  have affine : ∀ (point : Fin n × Fin n → ℚ) (index : Fin n × Fin n),
      sign * Matrix.det (familyMatrix lower upper point) =
        (1 - point index) *
          (sign * Matrix.det (familyMatrix lower upper
            (Function.update point index 0))) +
        point index *
          (sign * Matrix.det (familyMatrix lower upper
            (Function.update point index 1))) := by
    intro point index
    rw [det_affine_entry]
    ring
  have vertices_positive : ∀ choice : Fin n × Fin n → ℚ,
      (∀ index, choice index = 0 ∨ choice index = 1) →
      0 < sign * Matrix.det (familyMatrix lower upper choice) := by
    intro choice is_vertex
    have vertex_eq : familyMatrix lower upper choice =
        vertexMatrix lower upper choice := by
      funext row column
      show lower row column +
          choice (row, column) * (upper row column - lower row column) =
        if choice (row, column) = 0 then lower row column
        else upper row column
      rcases is_vertex (row, column) with zero | single
      · rw [zero, if_pos rfl]
        ring
      · rw [single, if_neg (by norm_num)]
        ring
    rw [vertex_eq]
    exact vertices choice is_vertex
  have positive := positive_of_affine_vertices
    (fun point => sign * Matrix.det (familyMatrix lower upper point))
    affine vertices_positive parameter unit
  rw [member_eq] at positive
  intro zero
  rw [zero, mul_zero] at positive
  exact lt_irrefl _ positive

end

end BaumannRegularity

end IntvalpyKernel
