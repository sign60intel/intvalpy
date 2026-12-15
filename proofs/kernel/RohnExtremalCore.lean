import kernel.OettliCore
import kernel.Basic

/-!
Chapter 9 in-boundary core of Rohn's extremal-solution theorem (9.3.1).

The book defines the extremal solutions of the Oettli-Prager inequality as
the points turning it into an equality, and derives them from the sign
systems

`(mid A - Sgn(y) (rad A) Sgn(x)) x = mid b + Sgn(y) rad b`.   (9.7)

This file machine-checks the algebraic part: a solution of (9.7) with a sign
matrix `Sgn(y)` of entries `±1` and an orthant-consistent `Sgn(x) x = |x|`
turns the Oettli inequality into an equality, and therefore belongs to the
united solution set. The uniqueness of the solution for each sign matrix and
the equality of the convex hulls are not claimed.
-/

namespace IntvalpyKernel

namespace RohnExtremalCore

open BigOperators
open _root_.IntvalpyKernel.Interval

set_option maxHeartbeats 800000

/-- A vector whose entries are signs `±1`. -/
def IsSignVector {n : Nat} (vector : Fin n → ℚ) : Prop :=
  ∀ index, vector index = 1 ∨ vector index = -1

/-- The algebraic core of theorem 9.3.1: a sign-consistent solution of the
Rohn system (9.7) is an extremal solution of the Oettli-Prager inequality. -/
theorem extremal_equality {n : Nat} (C R : Fin n → Fin n → ℚ)
    (rhsCenter rhsRadius : Fin n → ℚ) (signY signX point : Fin n → ℚ)
    (hsignY : IsSignVector signY)
    (horthant : ∀ j, signX j * point j = |point j|)
    (hradius : ∀ i j, 0 ≤ R i j) (hrhs : ∀ i, 0 ≤ rhsRadius i)
    (hequation : ∀ i,
      (∑ j, (C i j - signY i * R i j * signX j) * point j) =
        rhsCenter i + signY i * rhsRadius i) :
    ∀ i, |(∑ j, C i j * point j) - rhsCenter i| =
      (∑ j, R i j * |point j|) + rhsRadius i := by
  intro i
  have hsplit :
      (∑ j, (C i j - signY i * R i j * signX j) * point j) =
        (∑ j, C i j * point j) -
          signY i * (∑ j, R i j * |point j|) := by
    have hterm : ∀ j,
        (C i j - signY i * R i j * signX j) * point j =
          C i j * point j - signY i * (R i j * |point j|) := by
      intro j
      rw [sub_mul, ← horthant j]
      ring
    calc ∑ j, (C i j - signY i * R i j * signX j) * point j
        = ∑ j, (C i j * point j - signY i * (R i j * |point j|)) := by
          apply Finset.sum_congr rfl
          intro j _
          exact hterm j
      _ = (∑ j, C i j * point j) -
            ∑ j, signY i * (R i j * |point j|) :=
          Finset.sum_sub_distrib (s := Finset.univ)
            (f := fun j => C i j * point j)
            (g := fun j => signY i * (R i j * |point j|))
      _ = (∑ j, C i j * point j) -
            signY i * (∑ j, R i j * |point j|) := by
          rw [Finset.mul_sum]
  have hrow := hequation i
  rw [hsplit] at hrow
  have hdifference :
      (∑ j, C i j * point j) - rhsCenter i =
        signY i * ((∑ j, R i j * |point j|) + rhsRadius i) := by
    rw [mul_add]
    linarith
  rw [hdifference, abs_mul]
  have hsign : |signY i| = 1 := by
    rcases hsignY i with h | h <;> rw [h] <;> norm_num
  rw [hsign, one_mul]
  exact abs_of_nonneg (by
    apply add_nonneg
    · exact Finset.sum_nonneg (fun j _ =>
        mul_nonneg (hradius i j) (abs_nonneg _))
    · exact hrhs i)

/-- The extremal solution belongs to the united solution set: there is a
perturbed system within the radius bounds that it solves. -/
theorem extremal_member {n : Nat} (C R : Fin n → Fin n → ℚ)
    (rhsCenter rhsRadius : Fin n → ℚ) (signY signX point : Fin n → ℚ)
    (hsignY : IsSignVector signY)
    (horthant : ∀ j, signX j * point j = |point j|)
    (hradius : ∀ i j, 0 ≤ R i j) (hrhs : ∀ i, 0 ≤ rhsRadius i)
    (hequation : ∀ i,
      (∑ j, (C i j - signY i * R i j * signX j) * point j) =
        rhsCenter i + signY i * rhsRadius i) :
    ∃ (A : Fin n → Fin n → ℚ) (bp : Fin n → ℚ),
      OettliCore.perturbationBound C A R ∧
        OettliCore.rightHandSideBound rhsCenter bp rhsRadius ∧
        OettliCore.solvesPerturbedSystem A bp point := by
  have hequality := extremal_equality C R rhsCenter rhsRadius signY signX
    point hsignY horthant hradius hrhs hequation
  exact OettliCore.oettli_united_residual_sufficient C R rhsCenter rhsRadius
    point hradius hrhs (fun i => by
      show |(∑ j, C i j * point j) - rhsCenter i| ≤
        (∑ j, R i j * |point j|) + rhsRadius i
      rw [hequality i])

end RohnExtremalCore

end IntvalpyKernel
