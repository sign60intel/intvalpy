import kernel.KernelMathlib

/-!
Stage 6 algebraic core for orthant-cell infeasibility via Fourier--Motzkin
elimination.

The machine-checked statements are over finite rational vectors. They prove
that one sign-correct elimination step preserves every satisfying point and
that a zero row with a negative bound is unsatisfiable. Together they rule out
a common solution of the two source inequalities when the derived row is an
explicit contradiction. This is not a complete orthant enumeration, does not
verify multi-step traces or subdivision hull guarantees, and says nothing
about floating-point or compiled Cython execution.
-/

namespace IntvalpyKernel

namespace OrthantEliminationCore

set_option maxHeartbeats 800000

def dotProduct {n : Nat} (a x : Fin n → ℚ) : ℚ :=
  ∑ j : Fin n, a j * x j

def linearInequality {n : Nat} (a : Fin n → ℚ) (b : ℚ)
    (x : Fin n → ℚ) : Prop :=
  dotProduct a x ≤ b

def eliminatedCoefficients {n : Nat}
    (upper lower : Fin n → ℚ) (pivot : Fin n) : Fin n → ℚ :=
  fun j => upper j / upper pivot + lower j / (-lower pivot)

def eliminatedBound {n : Nat}
    (upper lower : Fin n → ℚ) (upperBound lowerBound : ℚ)
    (pivot : Fin n) : ℚ :=
  upperBound / upper pivot + lowerBound / (-lower pivot)

/-- Eliminating a pivot between an upper and a lower inequality preserves
all points satisfying both source inequalities. -/
theorem fourier_motzkin_elimination_step_sound {n : Nat}
    (upper lower : Fin n → ℚ) (upperBound lowerBound : ℚ)
    (pivot : Fin n)
    (hupperPositive : 0 < upper pivot)
    (hlowerNegative : lower pivot < 0)
    {x : Fin n → ℚ}
    (hxupper : linearInequality upper upperBound x)
    (hxlower : linearInequality lower lowerBound x) :
    linearInequality (eliminatedCoefficients upper lower pivot)
      (eliminatedBound upper lower upperBound lowerBound pivot) x := by
  have hlowerPositive : 0 < -lower pivot := neg_pos.mpr hlowerNegative
  have hdivUpper :
      dotProduct upper x / upper pivot ≤ upperBound / upper pivot :=
    div_le_div_of_nonneg_right hxupper (le_of_lt hupperPositive)
  have hdivLower :
      dotProduct lower x / (-lower pivot) ≤ lowerBound / (-lower pivot) :=
    div_le_div_of_nonneg_right hxlower (le_of_lt hlowerPositive)
  have hdot :
      dotProduct (eliminatedCoefficients upper lower pivot) x =
        dotProduct upper x / upper pivot +
          dotProduct lower x / (-lower pivot) := by
    unfold dotProduct eliminatedCoefficients
    calc
      (∑ j : Fin n,
          (upper j / upper pivot + lower j / (-lower pivot)) * x j)
          = (∑ j : Fin n, (upper j / upper pivot) * x j) +
            (∑ j : Fin n, (lower j / (-lower pivot)) * x j) := by
              simp [add_mul, Finset.sum_add_distrib]
      _ = (∑ j : Fin n, upper j * x j) / upper pivot +
          (∑ j : Fin n, lower j * x j) / (-lower pivot) := by
            congr 1
            · rw [Finset.sum_div]
              apply Finset.sum_congr rfl
              intro j hj
              ring
            · rw [Finset.sum_div]
              apply Finset.sum_congr rfl
              intro j hj
              ring
  unfold linearInequality
  rw [hdot]
  exact add_le_add hdivUpper hdivLower

/-- A zero row with a negative bound has no satisfying rational point. -/
theorem zero_row_negative_bound_is_unsatisfiable {n : Nat}
    (coefficients : Fin n → ℚ) (bound : ℚ) (x : Fin n → ℚ)
    (hzero : ∀ j : Fin n, coefficients j = 0) (hbound : bound < 0) :
    ¬ linearInequality coefficients bound x := by
  intro hsatisfied
  unfold linearInequality dotProduct at hsatisfied
  have hdot : (∑ j : Fin n, coefficients j * x j) = 0 := by
    apply Finset.sum_eq_zero
    intro j hj
    simp [hzero j]
  rw [hdot] at hsatisfied
  linarith

/-- One sign-correct elimination step ending in an explicit zero-row
contradiction excludes any common point of the two source inequalities. -/
theorem fourier_motzkin_one_step_contradiction_excludes_point {n : Nat}
    (upper lower : Fin n → ℚ) (upperBound lowerBound : ℚ)
    (pivot : Fin n)
    (hupperPositive : 0 < upper pivot)
    (hlowerNegative : lower pivot < 0)
    (hzero : ∀ j : Fin n,
      eliminatedCoefficients upper lower pivot j = 0)
    (hbound : eliminatedBound upper lower upperBound lowerBound pivot < 0)
    (x : Fin n → ℚ) :
    ¬ (linearInequality upper upperBound x ∧
       linearInequality lower lowerBound x) := by
  intro hx
  exact zero_row_negative_bound_is_unsatisfiable
    (eliminatedCoefficients upper lower pivot)
    (eliminatedBound upper lower upperBound lowerBound pivot) x hzero hbound
    (fourier_motzkin_elimination_step_sound upper lower upperBound lowerBound
      pivot hupperPositive hlowerNegative hx.1 hx.2)

end OrthantEliminationCore
end IntvalpyKernel
