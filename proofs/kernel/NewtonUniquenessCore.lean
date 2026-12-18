import kernel.KrawczykUniquenessCore
import kernel.StrongHMatrixCore

/-!
Book §8.2, theorem 8.2.1: the multidimensional interval Newton method.

If the interval Newton operator `N(X, x~)` for a differentiable `F` satisfies
`N(X, x~) ⊆ X`, then the equation `F(x) = 0` has exactly one solution in the
box `X`.  The book proves this with the mean value theorem, Brouwer's fixed
point theorem and the nonsingularity of the slope matrix `S`.

This file machine-checks the rational algebraic core:

* `member_regular_of_bounded_solutions`: if the solution set of the
  interval linear system `S z = b` is confined to a box, then every member
  of `S` that has a solution is nonsingular.  This is the book's step
  "existence of the interval Newton operator implies that `S` is
  nonsingular", in contrapositive form: a singular member with a solution
  has a nonzero kernel vector, so its affine solution line escapes any
  bounded box.
* `newton_zero_unique`: if every member of the slope matrix is regular and
  two points of the box are connected by a slope member `S'` with
  `S' (x - y) = 0` (the mean value statement for two zeros of `F`), then the
  points coincide.
* `newton_zero_unique_of_confined_enclosure`: combines both with the
  right-hand side `0`.

Differentiability of `F`, the mean value theorem, existence of a zero
(Brouwer fixed point), the interval Newton operator itself, binary64 and
compiled execution are not claimed.
-/

namespace IntvalpyKernel

namespace NewtonUniqueness

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalNormCore (mag)
open _root_.IntvalpyKernel.AeCharacterization (VectorMember)
open _root_.IntvalpyKernel.MMatrix (IMatrix Member)
open _root_.IntvalpyKernel.NeumannRegularity

set_option maxHeartbeats 1000000

/-- A square rational matrix without a two-sided inverse has a nonzero
kernel vector. -/
lemma exists_kernel_vector_of_singular {n : Nat} (matrix : Matrix (n + 1))
    (singular : ¬ ∃ inverse : Matrix (n + 1),
      matMul matrix inverse = one ∧ matMul inverse matrix = one) :
    ∃ vector : Vector (n + 1), vector ≠ 0 ∧ matVec matrix vector = 0 := by
  have not_injective : ¬ Function.Injective (Inverse.toLin matrix) := by
    intro injective
    exact singular (StrongHMatrix.injective_regular matrix injective)
  have separated : ∃ left right,
      Inverse.toLin matrix left = Inverse.toLin matrix right ∧
      left ≠ right := by
    by_contra absent
    apply not_injective
    intro left right equal
    by_contra different
    exact absent ⟨left, right, equal, different⟩
  obtain ⟨left, right, equal, different⟩ := separated
  refine ⟨left - right, ?_, ?_⟩
  · intro vanished
    exact different (sub_eq_zero.mp vanished)
  · have applied : Inverse.toLin matrix (left - right) = 0 := by
      rw [map_sub, equal, sub_self]
    simpa using applied

/-- Book theorem 8.2.1, nonsingularity step: if the solution sets of all
members of an interval linear system `S z = b` are confined to a box, then
every member that has a solution is nonsingular. -/
theorem member_regular_of_bounded_solutions {n : Nat}
    (matrix : IMatrix (n + 1)) (rhs : Vector (n + 1))
    (bounds : Fin (n + 1) → Interval)
    (bounds_proper : ∀ index, (bounds index).IsProper)
    (confined : ∀ point, Member matrix point → ∀ solution,
      matVec point solution = rhs →
      ∀ index, (bounds index).lower ≤ solution index ∧
        solution index ≤ (bounds index).upper) :
    ∀ point, Member matrix point →
      (∃ solution, matVec point solution = rhs) →
      ∃ inverse : Matrix (n + 1),
        matMul point inverse = one ∧ matMul inverse point = one := by
  intro point member solvable
  by_contra singular
  obtain ⟨kernel, kernel_nonzero, kernel_image⟩ :=
    exists_kernel_vector_of_singular point singular
  obtain ⟨solution, solution_image⟩ := solvable
  have kernel_entry : ∃ index, kernel index ≠ 0 := by
    by_contra absent
    apply kernel_nonzero
    funext index
    by_contra different
    exact absent ⟨index, different⟩
  obtain ⟨index, index_nonzero⟩ := kernel_entry
  have index_abs : 0 < |kernel index| := abs_pos.mpr index_nonzero
  have magnitude_nonneg : 0 ≤ mag (bounds index) :=
    _root_.IntvalpyKernel.IntervalNormCore.mag_nonneg _
  let step := (mag (bounds index) + |solution index| + 1) / |kernel index|
  have step_pos : 0 < step :=
    div_pos (by have := abs_nonneg (solution index); linarith) index_abs
  have shifted : ∀ offset, matVec point (fun coordinate =>
      solution coordinate + offset * kernel coordinate) = rhs := by
    intro offset
    funext coordinate
    show (∑ other, point coordinate other *
      (solution other + offset * kernel other)) = rhs coordinate
    rw [show (∑ other, point coordinate other *
          (solution other + offset * kernel other))
        = (∑ other, point coordinate other * solution other) +
          offset * ∑ other, point coordinate other * kernel other from by
          rw [Finset.mul_sum, ← Finset.sum_add_distrib]
          apply Finset.sum_congr rfl
          intro other _
          ring]
    rw [show (∑ other, point coordinate other * solution other) =
        rhs coordinate from congrFun solution_image coordinate,
      show (∑ other, point coordinate other * kernel other) = 0
        from congrFun kernel_image coordinate]
    ring
  have contained := confined point member
    (fun coordinate => solution coordinate + step * kernel coordinate)
    (shifted step) index
  have magnitude := _root_.IntvalpyKernel.BranchAndBoundBounds.abs_le_mag
    (bounds_proper index) contained.1 contained.2
  have product : step * |kernel index| =
      mag (bounds index) + |solution index| + 1 := by
    show ((mag (bounds index) + |solution index| + 1) / |kernel index|) *
      |kernel index| = _
    rw [div_mul_cancel₀ _ (ne_of_gt index_abs)]
  have reverse : step * |kernel index| ≤
      |solution index + step * kernel index| + |solution index| := by
    have triangle := abs_add_le (solution index + step * kernel index)
      (-(solution index))
    rw [show solution index + step * kernel index + -(solution index) =
        step * kernel index from by ring, abs_mul, abs_of_pos step_pos,
      abs_neg] at triangle
    exact triangle
  linarith

/-- Book theorem 8.2.1, uniqueness part: if every member of the slope matrix
is regular and any two points of the box are connected by a slope member
annihilating their difference, then the points coincide. -/
theorem newton_zero_unique {n : Nat}
    (matrix : IMatrix (n + 1)) (box : Fin (n + 1) → Interval)
    (regular : ∀ point, Member matrix point →
      ∃ inverse : Matrix (n + 1),
        matMul point inverse = one ∧ matMul inverse point = one)
    (slope : ∀ x y, VectorMember box x → VectorMember box y →
      ∃ point, Member matrix point ∧
        ∀ index, matVec point (fun other => x other - y other) index = 0)
    {x y : Vector (n + 1)}
    (hx : VectorMember box x) (hy : VectorMember box y) :
    x = y := by
  obtain ⟨point, member, kernel⟩ := slope x y hx hy
  obtain ⟨inverse, _, left⟩ := regular point member
  have difference : (fun other => x other - y other) = 0 := by
    calc
      (fun other => x other - y other)
          = matVec one (fun other => x other - y other) :=
              (Inverse.matVec_one _).symm
      _ = matVec (matMul inverse point)
            (fun other => x other - y other) := by
              rw [left]
      _ = matVec inverse
            (matVec point (fun other => x other - y other)) :=
              Inverse.matVec_matMul _ _ _
      _ = matVec inverse 0 := by
              rw [show matVec point (fun other => x other - y other) = 0
                from funext kernel]
      _ = 0 := by
              funext index
              simp [matVec]
  funext index
  have := congrFun difference index
  simp only [Pi.zero_apply] at this
  linarith

/-- Book theorem 8.2.1, rational core: if the solutions of `S z = 0` for all
members of the slope matrix are confined to a box, then points of the box
connected by slope members coincide. -/
theorem newton_zero_unique_of_confined_enclosure {n : Nat}
    (matrix : IMatrix (n + 1)) (box bounds : Fin (n + 1) → Interval)
    (bounds_proper : ∀ index, (bounds index).IsProper)
    (confined : ∀ point, Member matrix point → ∀ solution,
      matVec point solution = 0 →
      ∀ index, (bounds index).lower ≤ solution index ∧
        solution index ≤ (bounds index).upper)
    (slope : ∀ x y, VectorMember box x → VectorMember box y →
      ∃ point, Member matrix point ∧
        ∀ index, matVec point (fun other => x other - y other) index = 0)
    {x y : Vector (n + 1)}
    (hx : VectorMember box x) (hy : VectorMember box y) :
    x = y :=
  newton_zero_unique matrix box
    (fun point member =>
      member_regular_of_bounded_solutions matrix 0 bounds bounds_proper
        confined point member
        ⟨0, by funext index; simp [matVec]⟩)
    slope hx hy

end NewtonUniqueness

end IntvalpyKernel
