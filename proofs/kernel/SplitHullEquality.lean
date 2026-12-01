import kernel.KernelMathlib
import kernel.SubdivisionHullCore

/-!
Post-Stage 6 algebraic core: hull of a one-step rational box split.

The machine-checked statement says that splitting a finite rational box at one
coordinate between its endpoints produces two subboxes whose componentwise
hull is exactly the original box. This is a rational endpoint identity only.
No claim is made about solution sets, DAG evaluations, optimal widths,
convergence, division, powers, transcendental functions, compiled arithmetic,
IEEE-754, Cython, libm, fenv or binary64 conformance.
-/

namespace IntvalpyKernel

namespace SplitHullEquality

open _root_.IntvalpyKernel.SubdivisionHullCore

set_option maxHeartbeats 800000

abbrev Box (n : Nat) := Fin n → ℚ × ℚ

/-- Componentwise hull of the two boxes produced by one split. -/
def splitHull {n : Nat} (box : Box n) (coordinate : Fin n) (cut : ℚ) : Box n :=
  fun index =>
    let halves := splitBox box coordinate cut
    (min (halves.1 index).1 (halves.2 index).1,
      max (halves.1 index).2 (halves.2 index).2)

/-- For a split inside the selected coordinate, the componentwise hull of the
two halves is the parent box. -/
theorem split_hull_equality {n : Nat} (box : Box n)
    (_box_proper : ∀ index, (box index).1 ≤ (box index).2)
    (coordinate : Fin n) (cut : ℚ)
    (cut_lower : (box coordinate).1 ≤ cut)
    (cut_upper : cut ≤ (box coordinate).2) :
    splitHull box coordinate cut = box := by
  funext index
  by_cases hindex : index = coordinate
  · subst index
    ext <;>
      simp [splitHull, splitBox, min_eq_left cut_lower, max_eq_right cut_upper]
  · ext <;> simp [splitHull, splitBox, hindex]

end SplitHullEquality

end IntvalpyKernel
