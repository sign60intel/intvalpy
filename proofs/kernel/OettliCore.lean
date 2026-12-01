import kernel.KernelMathlib

/-!
Stage 6 algebraic core of the Oettli united-membership criterion.

The theorem is a machine-checked necessity statement over finite rational data:
any actual perturbation of the coefficient matrix and right-hand side inside the
declared radii satisfies the row residual inequality that the Python checker
recomputes. It does not prove the converse Oettli equivalence, does not construct
a perturbed system from an inequality, and says nothing about floating-point or
compiled Cython execution.
-/

namespace IntvalpyKernel

namespace OettliCore

set_option maxHeartbeats 800000

def perturbationBound {n : Nat}
    (C A : Fin n → Fin n → ℚ) (R : Fin n → Fin n → ℚ) : Prop :=
  ∀ i j, |A i j - C i j| ≤ R i j

def rightHandSideBound {n : Nat} (b bp : Fin n → ℚ) (delta : Fin n → ℚ) : Prop :=
  ∀ i, |bp i - b i| ≤ delta i

def solvesPerturbedSystem {n : Nat}
    (A : Fin n → Fin n → ℚ) (bp : Fin n → ℚ) (x : Fin n → ℚ) : Prop :=
  ∀ i : Fin n, ∑ j : Fin n, A i j * x j = bp i

def oettliUnitedResidual {n : Nat}
    (C R : Fin n → Fin n → ℚ) (b delta : Fin n → ℚ)
    (x : Fin n → ℚ) (i : Fin n) : Prop :=
  |∑ j : Fin n, C i j * x j - b i| ≤ ∑ j : Fin n, R i j * |x j| + delta i

/-- Any in-radius perturbed system that the point solves forces the Oettli
united residual inequality for every row. -/
theorem oettli_united_residual_necessary {n : Nat}
    (C R A : Fin n → Fin n → ℚ) (b bp delta x : Fin n → ℚ)
    (hA : perturbationBound C A R) (hbp : rightHandSideBound b bp delta)
    (hsolve : solvesPerturbedSystem A bp x) :
    ∀ i : Fin n, oettliUnitedResidual C R b delta x i := by
  intro i
  have hdecompose :
      (∑ j : Fin n, C i j * x j - b i) =
        (∑ j : Fin n, (C i j - A i j) * x j) + (bp i - b i) := by
    rw [← hsolve i]
    simp only [sub_mul, Finset.sum_sub_distrib]
    ring
  have hSumAbs :
      |∑ j : Fin n, (C i j - A i j) * x j| ≤ ∑ j : Fin n, R i j * |x j| := by
    calc
      |∑ j : Fin n, (C i j - A i j) * x j|
          ≤ ∑ j : Fin n, |(C i j - A i j) * x j| := by
              exact Finset.abs_sum_le_sum_abs _ _
      _ = ∑ j : Fin n, |C i j - A i j| * |x j| := by
              simp [abs_mul]
      _ ≤ ∑ j : Fin n, R i j * |x j| := by
              apply Finset.sum_le_sum
              intro j hj
              exact mul_le_mul_of_nonneg_right (by simpa [abs_sub_comm] using hA i j) (abs_nonneg (x j))
  change |∑ j : Fin n, C i j * x j - b i| ≤ ∑ j : Fin n, R i j * |x j| + delta i
  calc
    |∑ j : Fin n, C i j * x j - b i|
        = |(∑ j : Fin n, (C i j - A i j) * x j) + (bp i - b i)| := by
            rw [hdecompose]
    _ ≤ |∑ j : Fin n, (C i j - A i j) * x j| + |bp i - b i| := abs_add_le _ _
    _ ≤ ∑ j : Fin n, R i j * |x j| + delta i := add_le_add hSumAbs (hbp i)

/-- One batch entry: the perturbed system a candidate point solves. -/
structure OettliWitnessPoint (n : Nat) where
  pertMatrix : Fin n → Fin n → ℚ
  pertRhs : Fin n → ℚ
  point : Fin n → ℚ

/-- Every candidate point that solves its in-radius perturbed system forces
the Oettli united residual inequality for every row.

This is the batch form of `oettli_united_residual_necessary`, shaped like
`bridge_case_rational_enclosure_batch_core`: one record per candidate point,
one conclusion per record per row. It proves necessity only; the converse
Oettli equivalence, perturbed-system construction, LP-solver verification,
nonzero tolerances and compiled execution remain excluded. -/
theorem oettli_united_residual_batch {n : Nat}
    (C R : Fin n → Fin n → ℚ) (b delta : Fin n → ℚ)
    (candidates : List (OettliWitnessPoint n))
    (hall : ∀ w ∈ candidates, perturbationBound C w.pertMatrix R ∧
      rightHandSideBound b w.pertRhs delta ∧
      solvesPerturbedSystem w.pertMatrix w.pertRhs w.point) :
    ∀ w ∈ candidates, ∀ i : Fin n,
      oettliUnitedResidual C R b delta w.point i := by
  intro w hw i
  obtain ⟨hA, hbp, hsolve⟩ := hall w hw
  exact oettli_united_residual_necessary
    C R w.pertMatrix b w.pertRhs delta w.point hA hbp hsolve i

end OettliCore
end IntvalpyKernel
