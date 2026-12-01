import kernel.KernelMathlib
import kernel.MultiBoxHullEnclosure
import kernel.BoxLatticeLaws

/-!
Post-Stage 6 algebraic core: the two-member family hull as a binary join.

The machine-checked statement identifies the componentwise hull of a two-member
finite family of rational boxes with the endpointwise join of the two boxes.
It is a rational endpoint identity only. No claim is made about solution sets,
optimal or sharp enclosures, point-value enclosure, DAG evaluation, division,
powers, transcendental functions, compiled arithmetic, IEEE-754, Cython, libm,
fenv or binary64 conformance.
-/

namespace IntvalpyKernel

namespace FamilyHullJoinOfTwo

open _root_.IntvalpyKernel.MultiBoxHullEnclosure
open _root_.IntvalpyKernel.BoxLatticeLaws
open _root_.IntvalpyKernel.Interval

set_option maxHeartbeats 800000

abbrev Box (n : Nat) := Fin n → Interval

/-- The two-member family used by the binary hull identity. -/
def pairBoxes {n : Nat} (left right : Box n) : Fin 2 → Box n :=
  fun index => if index = 0 then left else right

/-- The hull of two boxes is their endpointwise join. -/
theorem family_hull_join_of_two {n : Nat} (left right : Box n) :
    familyHull (pairBoxes left right) = joinBox left right := by
  funext index
  ext
  · dsimp [familyHull, pairBoxes, joinBox, join]
    apply le_antisymm
    · by_cases h : (left index).lower ≤ (right index).lower
      · rw [min_eq_left h]
        exact Finset.min'_le _ _ (Finset.mem_image.mpr
          ⟨0, Finset.mem_univ _, by simp⟩)
      · have h' : (right index).lower ≤ (left index).lower := le_of_not_ge h
        rw [min_eq_right h']
        exact Finset.min'_le _ _ (Finset.mem_image.mpr
          ⟨1, Finset.mem_univ _, by simp⟩)
    · apply Finset.le_min'
      intro value hvalue
      rcases Finset.mem_image.mp hvalue with ⟨member, _, rfl⟩
      fin_cases member <;> simp
  · dsimp [familyHull, pairBoxes, joinBox, join]
    apply le_antisymm
    · apply Finset.max'_le
      intro value hvalue
      rcases Finset.mem_image.mp hvalue with ⟨member, _, rfl⟩
      fin_cases member <;> simp
    · by_cases h : (left index).upper ≤ (right index).upper
      · rw [max_eq_right h]
        exact Finset.le_max' _ _ (Finset.mem_image.mpr
          ⟨1, Finset.mem_univ _, by simp⟩)
      · have h' : (right index).upper ≤ (left index).upper := le_of_not_ge h
        rw [max_eq_left h']
        exact Finset.le_max' _ _ (Finset.mem_image.mpr
          ⟨0, Finset.mem_univ _, by simp⟩)

end FamilyHullJoinOfTwo

end IntvalpyKernel
