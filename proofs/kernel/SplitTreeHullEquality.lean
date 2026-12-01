import kernel.KernelMathlib
import kernel.SubdivisionHullCore
import kernel.SplitHullEquality

/-!
Post-Stage 6 algebraic core: hull of an arbitrary finite binary split tree.

The machine-checked statement says that a finite binary tree of rational box
splits that is valid at every node has leaf hull exactly equal to the root box.
Each node splits its parent box between the endpoints of one coordinate, and the
two children are validated against the two halves. The proof inducts over the
tree and uses the one-step split hull equality at every node. This is a rational
endpoint identity only. No claim is made about solution sets, point-value or DAG
enclosure, optimal or sharp widths, convergence, division, powers, transcendental
functions, compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64
conformance.
-/

namespace IntvalpyKernel

namespace SplitTreeHullEquality

open _root_.IntvalpyKernel.SubdivisionHullCore
open _root_.IntvalpyKernel.SplitHullEquality

set_option maxHeartbeats 800000

abbrev Box (n : Nat) := Fin n → ℚ × ℚ

/-- A finite binary tree of rational box splits. Leaves carry no split data. -/
inductive SplitTree (n : Nat) where
  | leaf (box : Box n) : SplitTree n
  | node (coordinate : Fin n) (cut : ℚ) (left right : SplitTree n) : SplitTree n

/-- Endpointwise hull of two rational boxes. -/
def boxHull {n : Nat} (left right : Box n) : Box n :=
  fun index =>
    (min (left index).1 (right index).1,
      max (left index).2 (right index).2)

/-- The componentwise hull of all leaves of a split tree. -/
def treeHull {n : Nat} : SplitTree n → Box n
  | SplitTree.leaf box => box
  | SplitTree.node _ _ left right => boxHull (treeHull left) (treeHull right)

/-- A tree is valid relative to a parent box when each leaf equals its expected
box and each node cuts inside the selected coordinate of its expected parent. -/
def validSplitTree {n : Nat} : Box n → SplitTree n → Prop
  | parent, SplitTree.leaf box => box = parent
  | parent, SplitTree.node coordinate cut left right =>
      (parent coordinate).1 ≤ cut ∧ cut ≤ (parent coordinate).2 ∧
        validSplitTree (splitBox parent coordinate cut).1 left ∧
        validSplitTree (splitBox parent coordinate cut).2 right

/-- Every valid finite split tree has leaf hull equal to its root box. -/
theorem split_tree_hull_equality {n : Nat} (box : Box n)
    (box_proper : ∀ index, (box index).1 ≤ (box index).2)
    (tree : SplitTree n) (valid : validSplitTree box tree) :
    treeHull tree = box := by
  induction tree generalizing box with
  | leaf leafBox =>
      exact valid
  | node coordinate cut left right ihl ihr =>
      dsimp [validSplitTree] at valid
      rcases valid with ⟨cut_lower, cut_upper, valid_left, valid_right⟩
      have halves_ordered :=
        split_boxes_ordered box coordinate cut box_proper cut_lower cut_upper
      dsimp [treeHull]
      rw [ihl (splitBox box coordinate cut).1 halves_ordered.1 valid_left,
        ihr (splitBox box coordinate cut).2 halves_ordered.2 valid_right]
      change splitHull box coordinate cut = box
      exact split_hull_equality box box_proper coordinate cut cut_lower cut_upper

end SplitTreeHullEquality

end IntvalpyKernel
