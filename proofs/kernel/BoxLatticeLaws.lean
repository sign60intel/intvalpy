import kernel.KernelMathlib
import kernel.Basic
import kernel.LatticeLaws

/-!
Post-Stage 6 algebraic core: lattice meet and join laws for rational boxes.

The machine-checked statements are endpointwise over finite boxes of rational
endpoint pairs. They prove that endpointwise `meet` is the greatest lower bound
and endpointwise `join` is the least upper bound of two boxes under the Kaucher
inclusion order. The Python checker recomputes all endpointwise bounds and the
four inclusion relations from proof inputs. No claim is made about solution
sets, optimality, division, powers, transcendental functions, compiled
arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.
-/

namespace IntvalpyKernel

namespace BoxLatticeLaws

open _root_.IntvalpyKernel.Interval

set_option maxHeartbeats 800000

abbrev Box (n : Nat) := Fin n → Interval

/-- Endpointwise Kaucher inclusion of rational boxes. -/
def BoxIncluded {n : Nat} (inner outer : Box n) : Prop :=
  ∀ index, Included (inner index) (outer index)

/-- Endpointwise meet of two rational boxes. -/
def meetBox {n : Nat} (left right : Box n) : Box n :=
  fun index => meet (left index) (right index)

/-- Endpointwise join of two rational boxes. -/
def joinBox {n : Nat} (left right : Box n) : Box n :=
  fun index => join (left index) (right index)

/-- Endpointwise meet is the greatest lower bound and endpointwise join is the
least upper bound of two rational boxes under Kaucher inclusion. -/
theorem box_lattice_laws {n : Nat} (left right lower upper : Box n) :
    BoxIncluded (meetBox left right) left ∧
    BoxIncluded (meetBox left right) right ∧
    (BoxIncluded lower left →
      BoxIncluded lower right → BoxIncluded lower (meetBox left right)) ∧
    BoxIncluded left (joinBox left right) ∧
    BoxIncluded right (joinBox left right) ∧
    (BoxIncluded left upper →
      BoxIncluded right upper → BoxIncluded (joinBox left right) upper) := by
  constructor
  · intro index
    exact meet_below_left (left index) (right index)
  constructor
  · intro index
    exact meet_below_right (left index) (right index)
  constructor
  · intro lower_below_left lower_below_right index
    dsimp [BoxIncluded, meetBox] at lower_below_left lower_below_right ⊢
    constructor
    · exact max_le (lower_below_left index).1 (lower_below_right index).1
    · exact le_min (lower_below_left index).2 (lower_below_right index).2
  constructor
  · intro index
    exact left_below_join (left index) (right index)
  constructor
  · intro index
    exact right_below_join (left index) (right index)
  · intro left_below_upper right_below_upper index
    dsimp [BoxIncluded, joinBox] at left_below_upper right_below_upper ⊢
    constructor
    · exact le_min (left_below_upper index).1 (right_below_upper index).1
    · exact max_le (left_below_upper index).2 (right_below_upper index).2

end BoxLatticeLaws

end IntvalpyKernel
