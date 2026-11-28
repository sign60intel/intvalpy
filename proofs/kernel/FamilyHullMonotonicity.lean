import Mathlib
import kernel.MultiBoxHullEnclosure

/-!
Post-Stage 6 algebraic core: monotonicity of the componentwise hull of a finite
family of rational boxes.

The machine-checked statement says that replacing every member of a nonempty
finite family by a larger box cannot shrink the componentwise hull. The Python
checker recomputes both hulls from the member boxes and verifies the endpoint
inclusion. No claim is made about solution sets, optimality, division, powers,
transcendental functions, compiled arithmetic, IEEE-754, Cython, libm, fenv or
binary64 conformance.
-/

namespace IntvalpyKernel

namespace FamilyHullMonotonicity

open _root_.IntvalpyKernel.MultiBoxHullEnclosure

set_option maxHeartbeats 800000

/-- The minimum of image values is monotone when every image value decreases. -/
theorem min_image_mono {α β : Type} [Fintype α] [DecidableEq α] [Nonempty α]
    [LinearOrder β] [DecidableEq β]
    (f g : α → β) (h : ∀ index, g index ≤ f index) :
    (Finset.univ.image g).min' (Finset.image_nonempty.mpr Finset.univ_nonempty) ≤
      (Finset.univ.image f).min' (Finset.image_nonempty.mpr Finset.univ_nonempty) := by
  let gValues : Finset β := Finset.univ.image g
  let fValues : Finset β := Finset.univ.image f
  have hgValues : gValues.Nonempty := Finset.image_nonempty.mpr Finset.univ_nonempty
  have hfValues : fValues.Nonempty := Finset.image_nonempty.mpr Finset.univ_nonempty
  have hmember : fValues.min' hfValues ∈ fValues := Finset.min'_mem fValues hfValues
  rcases Finset.mem_image.mp hmember with ⟨index, index_mem, hindex⟩
  have hmin_g_le : gValues.min' hgValues ≤ g index :=
    Finset.min'_le gValues (g index)
      (Finset.mem_image.mpr ⟨index, index_mem, rfl⟩)
  rw [← hindex]
  exact le_trans hmin_g_le (h index)

/-- The maximum of image values is monotone when every image value increases. -/
theorem max_image_mono {α β : Type} [Fintype α] [DecidableEq α] [Nonempty α]
    [LinearOrder β] [DecidableEq β]
    (f g : α → β) (h : ∀ index, f index ≤ g index) :
    (Finset.univ.image f).max' (Finset.image_nonempty.mpr Finset.univ_nonempty) ≤
      (Finset.univ.image g).max' (Finset.image_nonempty.mpr Finset.univ_nonempty) := by
  let fValues : Finset β := Finset.univ.image f
  let gValues : Finset β := Finset.univ.image g
  have hfValues : fValues.Nonempty := Finset.image_nonempty.mpr Finset.univ_nonempty
  have hgValues : gValues.Nonempty := Finset.image_nonempty.mpr Finset.univ_nonempty
  have hmember : fValues.max' hfValues ∈ fValues := Finset.max'_mem fValues hfValues
  rcases Finset.mem_image.mp hmember with ⟨index, index_mem, hindex⟩
  have hle_max_g : g index ≤ gValues.max' hgValues :=
    Finset.le_max' gValues (g index)
      (Finset.mem_image.mpr ⟨index, index_mem, rfl⟩)
  rw [← hindex]
  exact le_trans (h index) hle_max_g

/-- Componentwise hull monotonicity under memberwise box inclusion. -/
theorem family_hull_monotonicity {n m : Nat} [Nonempty (Fin m)]
    {inner outer : Fin m → Box n}
    (member_inclusion : ∀ member, boxIncluded (inner member) (outer member)) :
    boxIncluded (familyHull inner) (familyHull outer) := by
  intro coordinate
  constructor
  · simpa [familyHull] using
      min_image_mono
        (fun member : Fin m => (inner member coordinate).lower)
        (fun member : Fin m => (outer member coordinate).lower)
        (fun member => (member_inclusion member coordinate).1)
  · simpa [familyHull] using
      max_image_mono
        (fun member : Fin m => (inner member coordinate).upper)
        (fun member : Fin m => (outer member coordinate).upper)
        (fun member => (member_inclusion member coordinate).2)

end FamilyHullMonotonicity

end IntvalpyKernel
