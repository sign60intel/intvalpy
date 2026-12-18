import kernel.NewtonUniquenessCore

/-!
Book §8.4, theorem 8.4.1: the Hansen-Sengupta operator
`H(X, x~) = x~ + GS(Lambda S, -Lambda F(x~), X - x~)`, where `GS` is the
interval Gauss-Seidel procedure.

This file machine-checks the rational core:

* `solution_mem_hansen_sengupta` (property (i)): if the enclosure `E`
  contains every solution of every member of the interval linear system
  `S' z = b`, where `b = -F(x~)`, and `x` is a zero of `F` with slope member
  `S'` satisfying `S' (x - x~) = b`, then `x - x~` lies in `E`, i.e.
  `x` lies in the Hansen-Sengupta image `x~ + E`.
* `no_zero_of_disjoint_hansen_sengupta` (property (ii)): if the box `X`
  is disjoint from `x~ + E`, then `X` contains no such zero.
* `all_members_regular_of_confined_kernel` (part of property (iii)): if
  every solution of `S' z = 0` for every member is confined to a box,
  then every member is regular; this is the strong-nonsingularity core
  that 8.4.1 obtains from 8.2.1.

The interval Gauss-Seidel procedure itself, its Kahan division, the
existence of a solution (Brouwer fixed point) and the uniqueness half of
(iii) (already covered by `kernel.newton_zero_uniqueness.v1` through
theorem 8.2.1) are not claimed here.  The statement is over finite rational
matrices only.
-/

namespace IntvalpyKernel

namespace HansenSengupta

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.AeCharacterization (VectorMember)
open _root_.IntvalpyKernel.MMatrix (IMatrix Member)
open _root_.IntvalpyKernel.NeumannRegularity
open _root_.IntvalpyKernel.NewtonUniqueness

set_option maxHeartbeats 1000000

/-- Book theorem 8.4.1 (i): a zero of `F` with a slope member `S'` lies in the
Hansen-Sengupta image, provided the enclosure contains every solution of
every member of `S' z = b`. -/
theorem solution_mem_hansen_sengupta {n : Nat}
    (matrix : IMatrix (n + 1)) (rhs : Vector (n + 1))
    (enclosure : Fin (n + 1) → Interval)
    (contains : ∀ point, Member matrix point → ∀ solution,
      matVec point solution = rhs →
      ∀ index, (enclosure index).lower ≤ solution index ∧
        solution index ≤ (enclosure index).upper)
    (center : Vector (n + 1))
    (point : Matrix (n + 1)) (member : Member matrix point)
    {x : Vector (n + 1)}
    (mean_value : matVec point (fun index => x index - center index) = rhs) :
    ∀ index, (enclosure index).lower ≤ x index - center index ∧
      x index - center index ≤ (enclosure index).upper :=
  fun index =>
    contains point member (fun coordinate => x coordinate - center coordinate)
      mean_value index

/-- Book theorem 8.4.1 (ii): if the Hansen-Sengupta image is disjoint from
the box, the box contains no zero with a slope member. -/
theorem no_zero_of_disjoint_hansen_sengupta {n : Nat}
    (matrix : IMatrix (n + 1)) (rhs : Vector (n + 1))
    (enclosure : Fin (n + 1) → Interval) (center : Vector (n + 1))
    (box : Fin (n + 1) → Interval)
    (contains : ∀ point, Member matrix point → ∀ solution,
      matVec point solution = rhs →
      ∀ index, (enclosure index).lower ≤ solution index ∧
        solution index ≤ (enclosure index).upper)
    (disjoint : ∀ x, (∀ index,
        (enclosure index).lower ≤ x index - center index ∧
        x index - center index ≤ (enclosure index).upper) →
      ¬ VectorMember box x)
    (point : Matrix (n + 1)) (member : Member matrix point)
    {x : Vector (n + 1)}
    (mean_value : matVec point (fun index => x index - center index) = rhs)
    (hx : VectorMember box x) :
    False :=
  disjoint x
    (solution_mem_hansen_sengupta matrix rhs enclosure contains center point
      member mean_value)
    hx

/-- Book theorem 8.4.1 (iii), strong-nonsingularity core in the homogeneous
case: if every solution of `S' z = 0` for every member of the slope matrix is
confined to a box, then every member is regular. -/
theorem all_members_regular_of_confined_kernel {n : Nat}
    (matrix : IMatrix (n + 1)) (bounds : Fin (n + 1) → Interval)
    (bounds_proper : ∀ index, (bounds index).IsProper)
    (confined : ∀ point, Member matrix point → ∀ solution,
      matVec point solution = 0 →
      ∀ index, (bounds index).lower ≤ solution index ∧
        solution index ≤ (bounds index).upper) :
    ∀ point, Member matrix point →
      ∃ inverse : Matrix (n + 1),
        matMul point inverse = one ∧ matMul inverse point = one := by
  intro point member
  exact member_regular_of_bounded_solutions matrix 0 bounds bounds_proper
    confined point member ⟨0, by funext index; simp [matVec]⟩

end HansenSengupta

end IntvalpyKernel
