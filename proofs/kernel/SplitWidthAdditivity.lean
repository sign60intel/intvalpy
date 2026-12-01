import kernel.KernelMathlib
import kernel.SubdivisionHullCore

/-!
Post-Stage 6 algebraic core: endpoint width additivity of one rational split.

The machine-checked statement says that splitting a finite rational box at one
coordinate between its endpoints partitions the endpoint width of the selected
coordinate: the width of the lower half plus the width of the upper half equals
the width of the parent. This is a rational endpoint identity only. No claim is
made about solution-set widths, optimal or sharp widths, convergence, point
enclosure, DAG evaluation, division, powers, transcendental functions,
compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.
-/

namespace IntvalpyKernel

namespace SplitWidthAdditivity

open _root_.IntvalpyKernel.SubdivisionHullCore

set_option maxHeartbeats 800000

abbrev Box (n : Nat) := Fin n → ℚ × ℚ

/-- Endpoint width of one coordinate of a rational box. -/
def widthAt {n : Nat} (box : Box n) (coordinate : Fin n) : ℚ :=
  (box coordinate).2 - (box coordinate).1

/-- A cut inside the selected coordinate partitions the endpoint width. -/
theorem split_width_additivity {n : Nat} (box : Box n)
    (_box_proper : ∀ index, (box index).1 ≤ (box index).2)
    (coordinate : Fin n) (cut : ℚ)
    (_cut_lower : (box coordinate).1 ≤ cut)
    (_cut_upper : cut ≤ (box coordinate).2) :
    widthAt (splitBox box coordinate cut).1 coordinate +
      widthAt (splitBox box coordinate cut).2 coordinate =
        widthAt box coordinate := by
  simp [widthAt, splitBox]

end SplitWidthAdditivity

end IntvalpyKernel
