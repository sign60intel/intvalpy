import kernel.KernelMathlib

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

/-- Iterated application of a nonnegative linear interval map. -/
def applyBoxPow {n : Nat} (C : Fin n → Fin n → ℚ)
    (hC : nonnegMatrix C) (X : Box n) : ℕ → Box n
  | 0 => X
  | k + 1 => applyBox C hC (applyBoxPow C hC X k)

/-- A self-mapping enclosure iterates to a nested chain of boxes.

This is the multi-step form of `krawczyk_iteration_core`: it does not prove
fixed-point existence, convergence rates, true Jacobian enclosure or compiled
execution. It proves only that every consecutive pair of rational iterates
is nested, which the Python checker recomputes exactly. -/
theorem krawczyk_iteration_nsteps {n : Nat} (C : Fin n → Fin n → ℚ)
    (hC : nonnegMatrix C) {X : Box n}
    (hincl : included (applyBox C hC X) X) (k : ℕ) :
    included (applyBoxPow C hC X (k + 1)) (applyBoxPow C hC X k) := by
  induction k with
  | zero =>
    simpa only [applyBoxPow] using hincl
  | succ k ih =>
    show included (applyBox C hC (applyBoxPow C hC X (k + 1)))
      (applyBox C hC (applyBoxPow C hC X k))
    exact applyBox_inclusion_isotone C hC ih

/-- An affine map with a nonnegative matrix sends boxes to boxes. -/
def applyAffine {n : Nat} (M : Fin n → Fin n → ℚ)
    (hM : nonnegMatrix M) (t : Fin n → ℚ) (X : Box n) : Box n where
  lower i := t i + ∑ j : Fin n, M i j * X.lower j
  upper i := t i + ∑ j : Fin n, M i j * X.upper j
  ordered i := by
    apply add_le_add_right
    apply Finset.sum_le_sum
    intro j _
    exact mul_le_mul_of_nonneg_left (X.ordered j) (hM i j)

/-- Affine maps with nonnegative matrices are inclusion-isotone. -/
theorem applyAffine_inclusion_isotone {n : Nat} (M : Fin n → Fin n → ℚ)
    (hM : nonnegMatrix M) (t : Fin n → ℚ) {X Y : Box n}
    (hXY : included X Y) :
    included (applyAffine M hM t X) (applyAffine M hM t Y) := by
  intro i
  constructor
  · change (t i + ∑ j : Fin n, M i j * Y.lower j)
      ≤ t i + ∑ j : Fin n, M i j * X.lower j
    apply add_le_add_right
    apply Finset.sum_le_sum
    intro j _
    exact mul_le_mul_of_nonneg_left (hXY j).1 (hM i j)
  · change (t i + ∑ j : Fin n, M i j * X.upper j)
      ≤ t i + ∑ j : Fin n, M i j * Y.upper j
    apply add_le_add_right
    apply Finset.sum_le_sum
    intro j _
    exact mul_le_mul_of_nonneg_left (hXY j).2 (hM i j)

/-- Iterated application of an affine map. -/
def applyAffinePow {n : Nat} (M : Fin n → Fin n → ℚ)
    (hM : nonnegMatrix M) (t : Fin n → ℚ) (X : Box n) : ℕ → Box n
  | 0 => X
  | k + 1 => applyAffine M hM t (applyAffinePow M hM t X k)

/-- A self-mapping affine enclosure iterates to a nested chain of boxes.

This covers operators of Krawczyk shape `t + M·X` with a nonnegative rational
matrix, which the linear `applyBox` cores do not: substituting an affine
operator into the linear lemma would be unsound. It proves only stepwise
nesting from a verified self-inclusion; fixed-point existence, convergence
rates, true Jacobian enclosure and compiled execution remain excluded. -/
theorem affine_iteration_nsteps {n : Nat} (M : Fin n → Fin n → ℚ)
    (hM : nonnegMatrix M) (t : Fin n → ℚ) {X : Box n}
    (hincl : included (applyAffine M hM t X) X) (k : ℕ) :
    included (applyAffinePow M hM t X (k + 1)) (applyAffinePow M hM t X k) := by
  induction k with
  | zero =>
    simpa only [applyAffinePow] using hincl
  | succ k ih =>
    show included (applyAffine M hM t (applyAffinePow M hM t X (k + 1)))
      (applyAffine M hM t (applyAffinePow M hM t X k))
    exact applyAffine_inclusion_isotone M hM t ih

/-- Iterated application of a nonnegative matrix. -/
def applyMatrixPow {n : Nat} (C : Fin n → Fin n → ℚ)
    (x : Fin n → ℚ) : ℕ → Fin n → ℚ
  | 0 => x
  | k + 1 => applyMatrix C (applyMatrixPow C x k)

/-- A Collatz vector bound iterates to a k-step contraction bound.

This is the multi-step form of `preconditioning_weighted_core`: it does not
prove the Collatz--Wielandt spectral theorem, Gelfand's formula, preconditioner
applicability or solution-set preservation. It proves only that the rational
k-th iterate stays inside the `r ^ k`-scaled box, which the Python checker
recomputes exactly. -/
theorem preconditioning_weighted_iterate {n : Nat} (C : Fin n → Fin n → ℚ)
    (v : Fin n → ℚ) (r : ℚ) (hC : nonnegMatrix C) (hv : positiveVector v)
    (hr : 0 < r)
    (hbound : ∀ i : Fin n, ∑ j : Fin n, C i j * v j ≤ r * v i)
    {x : Fin n → ℚ} (hx : boundedBy v x) (k : ℕ) :
    boundedBy (fun i => (r ^ k) * v i) (applyMatrixPow C x k) := by
  induction k with
  | zero =>
    simp only [applyMatrixPow, pow_zero, one_mul]
    exact hx
  | succ k ih =>
    show boundedBy (fun i => (r ^ (k + 1)) * v i)
      (applyMatrix C (applyMatrixPow C x k))
    have hrk : 0 ≤ r ^ k := le_of_lt (pow_pos hr k)
    have hv' : positiveVector (fun i => (r ^ k) * v i) := by
      intro i
      exact mul_pos (pow_pos hr k) (hv i)
    have hbound' : ∀ i : Fin n,
        ∑ j : Fin n, C i j * ((r ^ k) * v j) ≤ r * ((r ^ k) * v i) := by
      intro i
      have h := hbound i
      have hmul : (∑ j : Fin n, C i j * ((r ^ k) * v j))
          = (r ^ k) * (∑ j : Fin n, C i j * v j) := by
        rw [Finset.mul_sum]
        apply Finset.sum_congr rfl
        intro j _
        ring
      rw [hmul]
      have hle : (r ^ k) * (∑ j : Fin n, C i j * v j)
          ≤ (r ^ k) * (r * v i) :=
        mul_le_mul_of_nonneg_left h hrk
      have hrw : (r ^ k) * (r * v i) = r * ((r ^ k) * v i) := by
        ring
      exact hrw ▸ hle
    have hstep := preconditioning_weighted_core C (fun i => (r ^ k) * v i) r
      hC hv' (le_of_lt hr) hbound' ih
    have hpow : ∀ i : Fin n, r * ((r ^ k) * v i) = (r ^ (k + 1)) * v i := by
      intro i
      rw [pow_succ]
      ring
    intro i
    have h := hstep i
    beta_reduce at h
    rw [hpow i] at h
    exact h

end SolverContractCore
end IntvalpyKernel
