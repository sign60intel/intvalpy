import kernel.BaumannRegularityCore

/-!
Book §2.5, theorem 2.5.3 (Baumann's criterion): an interval matrix is
nonsingular iff the determinants of all its vertex matrices have one sign.

`BaumannRegularityCore` machine-checks the sufficiency direction.  This file
machine-checks the necessity direction over the rationals.  The book uses the
Bolzano-Cauchy theorem on the segment between two vertices, but the singular
member can be found rationally: flipping the differing coordinates of the
unit cube one at a time, the determinant is affine along each edge
(multilinearity), so an edge whose endpoints have opposite signs has a
rational root.

* `family_eq_vertex`: a `0/1` parameter gives the vertex matrix;
* `det_edge_affine`: the determinant is affine along an edge;
* `edge_root_of_opposite`: an affine function with opposite endpoint signs
  has a rational root in `[0, 1]`;
* `edge_zero_or_middle_negative`: for an edge with a negative right endpoint
  there is either a zero on the edge or the flipped endpoint is negative;
* `exists_singular_of_opposite_signs`: opposite vertex signs yield a
  singular member with a rational parameter.
-/

namespace IntvalpyKernel

namespace BaumannNecessity

open BigOperators
open _root_.IntvalpyKernel.NeumannRegularity

set_option maxHeartbeats 2000000

noncomputable section

/-- Coordinates on which two vertex choices differ. -/
def differences {n : Nat} (left right : Fin n × Fin n → ℚ) :
    Finset (Fin n × Fin n) :=
  Finset.univ.filter (fun index => left index ≠ right index)

lemma mem_differences {n : Nat} {left right : Fin n × Fin n → ℚ}
    {index : Fin n × Fin n} :
    index ∈ differences left right ↔ left index ≠ right index := by
  simp [differences]

/-- On a `0/1` parameter the affine family is the vertex matrix. -/
lemma family_eq_vertex {n : Nat} (lower upper : Matrix n)
    (choice : Fin n × Fin n → ℚ)
    (vertex : ∀ index, choice index = 0 ∨ choice index = 1) :
    BaumannRegularity.familyMatrix lower upper choice =
      BaumannRegularity.vertexMatrix lower upper choice := by
  funext row column
  have entry := vertex (row, column)
  unfold BaumannRegularity.familyMatrix BaumannRegularity.vertexMatrix
  rcases entry with hzero | hone
  · rw [hzero]
    simp
  · rw [hone]
    simp

/-- On an edge of the cube the determinant is affine in the edge parameter. -/
lemma det_edge_affine {n : Nat} (lower upper : Matrix n)
    (base : Fin n × Fin n → ℚ) (index : Fin n × Fin n) (value : ℚ) :
    Matrix.det (BaumannRegularity.familyMatrix lower upper
        (Function.update base index value)) =
      (1 - value) * Matrix.det (BaumannRegularity.familyMatrix lower upper
        (Function.update base index 0)) +
      value * Matrix.det (BaumannRegularity.familyMatrix lower upper
        (Function.update base index 1)) := by
  have affine := BaumannRegularity.det_affine_entry lower upper
    (Function.update base index value) index
  simpa only [Function.update_idem, Function.update_self] using affine

/-- An affine function with opposite endpoint signs has a rational root in
`[0, 1]`. -/
lemma edge_root_of_opposite {first second : ℚ} (opposite : first * second < 0) :
    ∃ root : ℚ, 0 ≤ root ∧ root ≤ 1 ∧
      (1 - root) * first + root * second = 0 := by
  have signs : (first < 0 ∧ 0 < second) ∨ (0 < first ∧ second < 0) := by
    rcases lt_trichotomy first 0 with h1 | h1 | h1 <;>
      rcases lt_trichotomy second 0 with h2 | h2 | h2 <;>
      first
        | exfalso; nlinarith
        | exfalso; nlinarith
        | exact Or.inl ⟨h1, h2⟩
        | exfalso; nlinarith
        | exfalso; nlinarith
        | exfalso; nlinarith
        | exact Or.inr ⟨h1, h2⟩
        | exfalso; nlinarith
        | exfalso; nlinarith
  rcases signs with ⟨firstNegative, secondPositive⟩ | ⟨firstPositive, secondNegative⟩
  · refine ⟨-first / (second - first), ?_, ?_, ?_⟩
    · exact div_nonneg (by linarith) (by linarith)
    · rw [div_le_one (by linarith)]
      linarith
    · have key : -first / (second - first) * (second - first) = -first :=
        div_mul_cancel₀ _ (by linarith)
      calc (1 - -first / (second - first)) * first +
            (-first / (second - first)) * second
          = first + (-first / (second - first)) * (second - first) := by ring
        _ = first + -first := by rw [key]
        _ = 0 := by ring
  · refine ⟨first / (first - second), ?_, ?_, ?_⟩
    · exact div_nonneg (le_of_lt firstPositive) (by linarith)
    · rw [div_le_one (by linarith)]
      linarith
    · have key : first / (first - second) * (first - second) = first :=
        div_mul_cancel₀ _ (by linarith)
      calc (1 - first / (first - second)) * first +
            (first / (first - second)) * second
          = first + (first / (first - second)) * (second - first) := by ring
        _ = first - (first / (first - second)) * (first - second) := by ring
        _ = first - first := by rw [key]
        _ = 0 := by ring

/-- Along an edge with a negative right endpoint, either the edge carries a
zero of the determinant or the flipped endpoint is negative. -/
lemma edge_zero_or_middle_negative {n : Nat} (lower upper : Matrix n)
    (right : Fin n × Fin n → ℚ)
    (right_vertex : ∀ index, right index = 0 ∨ right index = 1)
    (index : Fin n × Fin n) (target : ℚ)
    (target_vertex : target = 0 ∨ target = 1)
    (right_sign : Matrix.det
      (BaumannRegularity.vertexMatrix lower upper right) < 0) :
    (∃ parameter : Fin n × Fin n → ℚ,
      (∀ other, 0 ≤ parameter other ∧ parameter other ≤ 1) ∧
      Matrix.det (BaumannRegularity.familyMatrix lower upper parameter) = 0) ∨
    Matrix.det (BaumannRegularity.vertexMatrix lower upper
      (Function.update right index target)) < 0 := by
  have unit_of_endpoint : ∀ value : ℚ, value = 0 ∨ value = 1 →
      0 ≤ value ∧ value ≤ 1 := by
    intro value endpoint
    rcases endpoint with hzero | hone
    · rw [hzero]
      norm_num
    · rw [hone]
      norm_num
  have vertex_zero : ∀ other,
      Function.update right index 0 other = 0 ∨
        Function.update right index 0 other = 1 := by
    intro other
    by_cases same : other = index
    · rw [same, Function.update_self]
      norm_num
    · rw [Function.update_of_ne same]
      exact right_vertex other
  have vertex_one : ∀ other,
      Function.update right index 1 other = 0 ∨
        Function.update right index 1 other = 1 := by
    intro other
    by_cases same : other = index
    · rw [same, Function.update_self]
      norm_num
    · rw [Function.update_of_ne same]
      exact right_vertex other
  have cube_zero : ∀ parameter : Fin n × Fin n → ℚ,
      parameter = Function.update right index 0 →
      ∀ other, 0 ≤ parameter other ∧ parameter other ≤ 1 := by
    intro parameter equal other
    rw [equal]
    by_cases same : other = index
    · rw [same, Function.update_self]
      norm_num
    · rw [Function.update_of_ne same]
      exact unit_of_endpoint _ (right_vertex other)
  have cube_one : ∀ parameter : Fin n × Fin n → ℚ,
      parameter = Function.update right index 1 →
      ∀ other, 0 ≤ parameter other ∧ parameter other ≤ 1 := by
    intro parameter equal other
    rw [equal]
    by_cases same : other = index
    · rw [same, Function.update_self]
      norm_num
    · rw [Function.update_of_ne same]
      exact unit_of_endpoint _ (right_vertex other)
  have root_case : ∀ (opposite : Matrix.det (BaumannRegularity.vertexMatrix
        lower upper (Function.update right index 0)) *
        Matrix.det (BaumannRegularity.vertexMatrix lower upper
          (Function.update right index 1)) < 0),
      ∃ parameter : Fin n × Fin n → ℚ,
        (∀ other, 0 ≤ parameter other ∧ parameter other ≤ 1) ∧
        Matrix.det (BaumannRegularity.familyMatrix lower upper parameter) = 0 := by
    intro opposite
    obtain ⟨root, root_nonneg, root_le_one, root_zero⟩ :=
      edge_root_of_opposite opposite
    refine ⟨Function.update right index root, fun other => ?_, ?_⟩
    · by_cases same : other = index
      · rw [same, Function.update_self]
        exact ⟨root_nonneg, root_le_one⟩
      · rw [Function.update_of_ne same]
        exact unit_of_endpoint _ (right_vertex other)
    · have affine := det_edge_affine lower upper right index root
      have at_zero : Matrix.det (BaumannRegularity.familyMatrix lower upper
            (Function.update right index 0)) = Matrix.det
            (BaumannRegularity.vertexMatrix lower upper
              (Function.update right index 0)) := by
        rw [family_eq_vertex lower upper _ vertex_zero]
      have at_one : Matrix.det (BaumannRegularity.familyMatrix lower upper
            (Function.update right index 1)) = Matrix.det
            (BaumannRegularity.vertexMatrix lower upper
              (Function.update right index 1)) := by
        rw [family_eq_vertex lower upper _ vertex_one]
      rw [affine, at_zero, at_one, root_zero]
  rcases eq_or_ne (Matrix.det (BaumannRegularity.vertexMatrix lower upper
      (Function.update right index 0))) 0 with zero_zero | zero_ne
  · left
    exact ⟨Function.update right index 0, cube_zero _ rfl, by
      have at_zero : Matrix.det (BaumannRegularity.familyMatrix lower upper
            (Function.update right index 0)) = Matrix.det
            (BaumannRegularity.vertexMatrix lower upper
              (Function.update right index 0)) := by
        rw [family_eq_vertex lower upper _ vertex_zero]
      rw [at_zero, zero_zero]⟩
  rcases eq_or_ne (Matrix.det (BaumannRegularity.vertexMatrix lower upper
      (Function.update right index 1))) 0 with one_zero | one_ne
  · left
    exact ⟨Function.update right index 1, cube_one _ rfl, by
      have at_one : Matrix.det (BaumannRegularity.familyMatrix lower upper
            (Function.update right index 1)) = Matrix.det
            (BaumannRegularity.vertexMatrix lower upper
              (Function.update right index 1)) := by
        rw [family_eq_vertex lower upper _ vertex_one]
      rw [at_one, one_zero]⟩
  rcases lt_or_gt_of_ne zero_ne with zero_negative | zero_positive <;>
    rcases lt_or_gt_of_ne one_ne with one_negative | one_positive
  · right
    rcases target_vertex with hzero | hone
    · rw [hzero]
      exact zero_negative
    · rw [hone]
      exact one_negative
  · have opposite : Matrix.det (BaumannRegularity.vertexMatrix lower upper
          (Function.update right index 0)) * Matrix.det
          (BaumannRegularity.vertexMatrix lower upper
            (Function.update right index 1)) < 0 := by
      nlinarith
    exact Or.inl (root_case opposite)
  · have opposite : Matrix.det (BaumannRegularity.vertexMatrix lower upper
          (Function.update right index 0)) * Matrix.det
          (BaumannRegularity.vertexMatrix lower upper
            (Function.update right index 1)) < 0 := by
      nlinarith
    exact Or.inl (root_case opposite)
  · exfalso
    have right_negative : Matrix.det (BaumannRegularity.vertexMatrix
        lower upper right) > 0 := by
      have same : Matrix.det (BaumannRegularity.vertexMatrix lower upper
            (Function.update right index (right index))) =
          Matrix.det (BaumannRegularity.vertexMatrix lower upper right) := by
        rw [Function.update_eq_self]
      rcases right_vertex index with hzero | hone
      · rw [hzero] at same
        rw [← same]
        exact zero_positive
      · rw [hone] at same
        rw [← same]
        exact one_positive
    linarith

/-- Opposite vertex signs yield a singular member. -/
theorem exists_singular_of_opposite_signs {n : Nat} (lower upper : Matrix n)
    (positive negative : Fin n × Fin n → ℚ)
    (positive_vertex : ∀ index, positive index = 0 ∨ positive index = 1)
    (negative_vertex : ∀ index, negative index = 0 ∨ negative index = 1)
    (positive_sign : 0 < Matrix.det
      (BaumannRegularity.vertexMatrix lower upper positive))
    (negative_sign : Matrix.det
      (BaumannRegularity.vertexMatrix lower upper negative) < 0) :
    ∃ parameter : Fin n × Fin n → ℚ,
      (∀ index, 0 ≤ parameter index ∧ parameter index ≤ 1) ∧
      Matrix.det (BaumannRegularity.familyMatrix lower upper parameter) = 0 := by
  suffices main : ∀ (steps : Nat) (left right : Fin n × Fin n → ℚ),
      (∀ index, left index = 0 ∨ left index = 1) →
      (∀ index, right index = 0 ∨ right index = 1) →
      (differences left right).card ≤ steps →
      0 < Matrix.det (BaumannRegularity.vertexMatrix lower upper left) →
      Matrix.det (BaumannRegularity.vertexMatrix lower upper right) < 0 →
      ∃ parameter : Fin n × Fin n → ℚ,
        (∀ index, 0 ≤ parameter index ∧ parameter index ≤ 1) ∧
        Matrix.det (BaumannRegularity.familyMatrix lower upper parameter) = 0 by
    exact main _ positive negative positive_vertex negative_vertex
      (le_refl _) positive_sign negative_sign
  intro steps
  induction steps with
  | zero =>
      intro left right left_vertex right_vertex count left_sign right_sign
      have equal : left = right := by
        funext index
        by_contra different
        have member : index ∈ differences left right :=
          (mem_differences).mpr different
        have nonempty : 0 < (differences left right).card :=
          Finset.card_pos.mpr ⟨index, member⟩
        omega
      rw [equal] at left_sign
      exact absurd left_sign (not_lt.mpr (le_of_lt right_sign))
  | succ steps induction =>
      intro left right left_vertex right_vertex count left_sign right_sign
      obtain ⟨index, different⟩ : ∃ index, left index ≠ right index := by
        by_contra none
        have equal : left = right := by
          funext index
          by_contra diff
          exact none ⟨index, diff⟩
        rw [equal] at left_sign
        exact absurd left_sign (not_lt.mpr (le_of_lt right_sign))
      rcases edge_zero_or_middle_negative lower upper right right_vertex index
          (left index) (left_vertex index) right_sign with zero_found | middle_negative
      · exact zero_found
      · apply induction left (Function.update right index (left index))
          left_vertex _ _ left_sign middle_negative
        · intro other
          by_cases same : other = index
          · rw [same, Function.update_self]
            exact left_vertex index
          · rw [Function.update_of_ne same]
            exact right_vertex other
        · have subset : differences left
                (Function.update right index (left index)) ⊆
              (differences left right).erase index := by
            intro other member
            have other_diff := (mem_differences).mp member
            have other_ne : other ≠ index := by
              intro same
              apply other_diff
              rw [same, Function.update_self]
            refine Finset.mem_erase.mpr ⟨other_ne, ?_⟩
            apply (mem_differences).mpr
            have middle_at : Function.update right index (left index)
                other = right other :=
              Function.update_of_ne other_ne _ _
            intro same
            exact other_diff (by rw [middle_at]; exact same)
          have bounded := Finset.card_le_card subset
          rw [Finset.card_erase_of_mem ((mem_differences).mpr different)]
            at bounded
          omega

end

end BaumannNecessity

end IntvalpyKernel
