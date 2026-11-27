import Mathlib

/-!
Phase 3 (ADR Stage 6) algebraic cores of solver theorem contracts.

These are machine-checked statements about finite rational data only. They prove
the algebraic core that the Python checkers recompute; they do not prove the
analytic Collatz--Wielandt or Krawczyk fixed-point theorems, and they say nothing
about floating-point evaluation or compiled Cython code.
-/

namespace IntvalpyKernel

namespace SolverContractCore

set_option maxHeartbeats 800000

def nonnegMatrix {n : Nat} (C : Fin n → Fin n → ℚ) : Prop :=
  ∀ i j, 0 ≤ C i j

def positiveVector {n : Nat} (v : Fin n → ℚ) : Prop :=
  ∀ i, 0 < v i

def boundedBy {n : Nat} (v x : Fin n → ℚ) : Prop :=
  ∀ i, -v i ≤ x i ∧ x i ≤ v i

def applyMatrix {n : Nat} (C : Fin n → Fin n → ℚ)
    (x : Fin n → ℚ) (i : Fin n) : ℚ :=
  ∑ j : Fin n, C i j * x j

/-- A Collatz vector bound gives a weighted sup-norm contraction core. -/
theorem preconditioning_weighted_core {n : Nat} (C : Fin n → Fin n → ℚ)
    (v : Fin n → ℚ) (r : ℚ) (hC : nonnegMatrix C) (hv : positiveVector v)
    (hr : 0 ≤ r)
    (hbound : ∀ i : Fin n, ∑ j : Fin n, C i j * v j ≤ r * v i)
    {x : Fin n → ℚ} (hx : boundedBy v x) :
    boundedBy (fun i => r * v i) (applyMatrix C x) := by
  intro i
  constructor
  · change -(r * v i) ≤ ∑ j : Fin n, C i j * x j
    have hlowerSum :
        (∑ j : Fin n, C i j * (-v j)) ≤ ∑ j : Fin n, C i j * x j := by
      apply Finset.sum_le_sum
      intro j hj
      exact mul_le_mul_of_nonneg_left (hx j).1 (hC i j)
    have hneg : -(r * v i) ≤ -(∑ j : Fin n, C i j * v j) := by
      exact neg_le_neg (hbound i)
    have hsum :
        -(∑ j : Fin n, C i j * v j) = ∑ j : Fin n, C i j * (-v j) := by
      simp [mul_neg, Finset.sum_neg_distrib]
    have hlimitNonneg : 0 ≤ r * v i := mul_nonneg hr (le_of_lt (hv i))
    nlinarith [hneg, hsum, hlowerSum, hlimitNonneg]
  · have hupperSum :
        (∑ j : Fin n, C i j * x j) ≤ ∑ j : Fin n, C i j * v j := by
      apply Finset.sum_le_sum
      intro j hj
      exact mul_le_mul_of_nonneg_left (hx j).2 (hC i j)
    exact le_trans hupperSum (hbound i)

structure Box (n : Nat) where
  lower : Fin n → ℚ
  upper : Fin n → ℚ
  ordered : ∀ i, lower i ≤ upper i

def included {n : Nat} (inner outer : Box n) : Prop :=
  ∀ i, outer.lower i ≤ inner.lower i ∧ inner.upper i ≤ outer.upper i

def applyBox {n : Nat} (C : Fin n → Fin n → ℚ)
    (hC : nonnegMatrix C) (X : Box n) : Box n where
  lower i := ∑ j : Fin n, C i j * X.lower j
  upper i := ∑ j : Fin n, C i j * X.upper j
  ordered i := by
    apply Finset.sum_le_sum
    intro j hj
    exact mul_le_mul_of_nonneg_left (X.ordered j) (hC i j)

/-- A nonnegative linear interval map is inclusion-isotone. -/
theorem applyBox_inclusion_isotone {n : Nat} (C : Fin n → Fin n → ℚ)
    (hC : nonnegMatrix C) {X Y : Box n} (hXY : included X Y) :
    included (applyBox C hC X) (applyBox C hC Y) := by
  intro i
  constructor
  · change (∑ j : Fin n, C i j * Y.lower j) ≤ ∑ j : Fin n, C i j * X.lower j
    apply Finset.sum_le_sum
    intro j hj
    exact mul_le_mul_of_nonneg_left (hXY j).1 (hC i j)
  · change (∑ j : Fin n, C i j * X.upper j) ≤ ∑ j : Fin n, C i j * Y.upper j
    apply Finset.sum_le_sum
    intro j hj
    exact mul_le_mul_of_nonneg_left (hXY j).2 (hC i j)

/-- If a monotone enclosure maps a box into itself, its next iterate refines it. -/
theorem krawczyk_iteration_core {n : Nat} (C : Fin n → Fin n → ℚ)
    (hC : nonnegMatrix C) {X : Box n}
    (hincl : included (applyBox C hC X) X) :
    included (applyBox C hC (applyBox C hC X)) (applyBox C hC X) := by
  exact applyBox_inclusion_isotone C hC hincl

end SolverContractCore
end IntvalpyKernel
