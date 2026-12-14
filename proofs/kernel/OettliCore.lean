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

/-- Sign of a rational number, equal to `1` at zero. -/
def residualSign (value : ℚ) : ℚ := if 0 ≤ value then 1 else -1

lemma abs_residualSign (value : ℚ) : |residualSign value| = 1 := by
  unfold residualSign
  by_cases h : 0 ≤ value
  · rw [if_pos h]; norm_num
  · rw [if_neg h]; norm_num

lemma residualSign_mul_self (value : ℚ) : residualSign value * value = |value| := by
  unfold residualSign
  by_cases h : 0 ≤ value
  · rw [if_pos h, one_mul, abs_of_nonneg h]
  · rw [if_neg h, neg_one_mul, abs_of_neg (lt_of_not_ge h)]

/-- One row of the Oettli converse: a residual bounded by `T + delta` can be
split as `T * t + e` with `|t| ≤ 1` and `|e| ≤ delta`. -/
lemma row_decomposition {T r delta : ℚ}
    (hT : 0 ≤ T) (hdelta : 0 ≤ delta) (hres : |r| ≤ T + delta) :
    ∃ (e t : ℚ), |e| ≤ delta ∧ |t| ≤ 1 ∧ T * t + e = r := by
  by_cases hsmall : |r| ≤ delta
  · exact ⟨r, 0, hsmall, by norm_num, by ring⟩
  · have hlarge : delta < |r| := lt_of_not_ge hsmall
    rcases lt_abs.mp hlarge with hpos | hneg
    · -- delta < r
      have hposT : 0 < T := by
        have h1 : r ≤ |r| := le_abs_self r
        linarith
      refine ⟨delta, (r - delta) / T, by rw [abs_of_nonneg hdelta], ?_, ?_⟩
      · rw [abs_div, abs_of_pos hposT, div_le_one hposT, abs_le]
        constructor
        · linarith [hT, hdelta]
        · linarith [le_abs_self r, hres]
      · field_simp
        ring
    · -- r < -delta
      have hposT : 0 < T := by
        have h1 : -r ≤ |r| := neg_le_abs r
        linarith
      refine ⟨-delta, (r + delta) / T, by rw [abs_neg, abs_of_nonneg hdelta], ?_, ?_⟩
      · rw [abs_div, abs_of_pos hposT, div_le_one hposT, abs_le]
        constructor
        · linarith [neg_le_abs r, hres]
        · linarith [hT, hdelta]
      · field_simp
        ring

/-- Converse of the Oettli united residual: an inequality witness yields an
in-radius perturbed system that the point solves. -/
theorem oettli_united_residual_sufficient {n : Nat}
    (C R : Fin n → Fin n → ℚ) (b delta x : Fin n → ℚ)
    (hR : ∀ i j, 0 ≤ R i j) (hdelta : ∀ i, 0 ≤ delta i)
    (hres : ∀ i, oettliUnitedResidual C R b delta x i) :
    ∃ (A : Fin n → Fin n → ℚ) (bp : Fin n → ℚ),
      perturbationBound C A R ∧ rightHandSideBound b bp delta ∧
        solvesPerturbedSystem A bp x := by
  have hT : ∀ i, 0 ≤ ∑ j, R i j * |x j| :=
    fun i => Finset.sum_nonneg (fun j _ => mul_nonneg (hR i j) (abs_nonneg _))
  have hrow : ∀ i, ∃ (e t : ℚ), |e| ≤ delta i ∧ |t| ≤ 1 ∧
      (∑ j, R i j * |x j|) * t + e =
        (∑ j, C i j * x j - b i) := by
    intro i
    apply row_decomposition (hT i) (hdelta i)
    simpa [oettliUnitedResidual, abs_sub_comm] using hres i
  choose e t he ht hsum using hrow
  refine ⟨(fun i j => C i j - R i j * residualSign (x j) * t i),
    (fun i => b i + e i), ?_, ?_, ?_⟩
  · intro i j
    have hRij := hR i j
    have hsign : |residualSign (x j)| = 1 := abs_residualSign _
    calc |C i j - R i j * residualSign (x j) * t i - C i j|
        = |-(R i j * residualSign (x j) * t i)| := by ring_nf
      _ = R i j * |residualSign (x j)| * |t i| := by
          rw [abs_neg, abs_mul, abs_mul, abs_of_nonneg hRij]
      _ = R i j * 1 * |t i| := by rw [hsign]
      _ ≤ R i j * 1 * 1 := by
          apply mul_le_mul_of_nonneg_left (ht i) (mul_nonneg hRij (by norm_num))
      _ = R i j := by ring
  · intro i
    simpa using he i
  · intro i
    have hsum' : ∑ j, R i j * residualSign (x j) * x j = ∑ j, R i j * |x j| := by
      apply Finset.sum_congr rfl
      intro j _
      rw [mul_assoc, residualSign_mul_self]
    calc ∑ j, (C i j - R i j * residualSign (x j) * t i) * x j
        = ∑ j, C i j * x j - ∑ j, R i j * residualSign (x j) * t i * x j := by
          rw [← Finset.sum_sub_distrib]
          apply Finset.sum_congr rfl
          intro j _
          ring
      _ = ∑ j, C i j * x j - t i * ∑ j, R i j * residualSign (x j) * x j := by
          rw [Finset.mul_sum]
          apply congrArg (fun v => ∑ j, C i j * x j - v)
          apply Finset.sum_congr rfl
          intro j _
          ring
      _ = ∑ j, C i j * x j - t i * ∑ j, R i j * |x j| := by rw [hsum']
      _ = b i + e i := by
          have := hsum i
          linarith


end OettliCore
end IntvalpyKernel
