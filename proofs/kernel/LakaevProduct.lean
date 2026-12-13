import kernel.Basic

/-!
Book §1.7: proposition 1.7.1, Lakaev's global formulas for Kaucher multiplication.

For `a = [a̲, ā]` and `b = [b̲, b̄]` in `KR`, with `x⁺ = max x 0` and
`x⁻ = max (-x) 0`, proposition 1.7.1 states

  a · b = [ max{a̲⁺b̲⁺, ā⁻b̄⁻} − max{ā⁺b̲⁻, a̲⁻b̄⁺},
            max{ā⁺b̄⁺, a̲⁻b̲⁻} − max{a̲⁺b̄⁻, ā⁻b̲⁺} ].

If one of `a`, `b` is proper, the first maximum of each endpoint can be
expanded:

  a · b = [ a̲⁺b̲⁺ + ā⁻b̄⁻ − max{ā⁺b̲⁻, a̲⁻b̄⁺},
            max{ā⁺b̄⁺, a̲⁻b̲⁻} − a̲⁺b̄⁻ − ā⁻b̲⁺ ]                     (1.70),

and if exactly one of `a`, `b` is proper (the other improper), all maxima can
be expanded:

  a · b = [ a̲⁺b̲⁺ + ā⁻b̄⁻ − ā⁺b̲⁻ − a̲⁻b̄⁺,
            ā⁺b̄⁺ + a̲⁻b̲⁻ − a̲⁺b̄⁻ − ā⁻b̲⁺ ]                      (1.71).

This file machine-checks those three identities for every finite rational
endpoint pair, with `krMul` as the endpoint formula of the Python trusted base.
It does not claim the Kaucher division formulas, binary64 arithmetic or
compiled execution.
-/

namespace IntvalpyKernel

namespace LakaevProduct

open _root_.IntvalpyKernel.Interval

set_option maxHeartbeats 800000

/-- The kernel endpoint formula's positive part is the standard notation
`x⁺`. -/
lemma interval_posPart_eq (value : ℚ) : Interval.posPart value = value⁺ := by
  unfold Interval.posPart
  rcases le_total 0 value with h | h
  · rw [max_eq_left h, posPart_eq_self.mpr h]
  · rw [max_eq_right h, posPart_eq_zero.mpr h]

/-- The kernel endpoint formula's negative part is the standard notation
`x⁻`. -/
lemma interval_negPart_eq (value : ℚ) : Interval.negPart value = value⁻ := by
  have bridge : Interval.negPart value = Interval.posPart (-value) := by
    unfold Interval.negPart Interval.posPart
    rcases le_total 0 value with h | h
    · rw [max_eq_left h, max_eq_right (neg_nonpos.mpr h)]
      ring
    · rw [max_eq_right h, max_eq_left (neg_nonneg.mpr h)]
      ring
  rw [bridge, interval_posPart_eq]
  rfl

lemma posPart_mul_negPart (value : ℚ) : value⁺ * value⁻ = 0 := by
  have disjoint : value⁺ ⊓ value⁻ = 0 := posPart_inf_negPart_eq_zero value
  rcases le_total value⁺ value⁻ with h | h
  · have zero : value⁺ = 0 := by
      rw [inf_eq_left.mpr h] at disjoint
      exact disjoint
    rw [zero, zero_mul]
  · have zero : value⁻ = 0 := by
      rw [inf_eq_right.mpr h] at disjoint
      exact disjoint
    rw [zero, mul_zero]

/-- The positive part of a smaller endpoint times the negative part of a
larger one vanishes. -/
lemma posPart_mul_negPart_of_le {x y : ℚ} (h : x ≤ y) : x⁺ * y⁻ = 0 := by
  have upper : x⁺ * y⁻ ≤ 0 := by
    calc
      x⁺ * y⁻ ≤ y⁺ * y⁻ :=
        mul_le_mul_of_nonneg_right (posPart_mono h) (negPart_nonneg y)
      _ = 0 := posPart_mul_negPart y
  have lower : 0 ≤ x⁺ * y⁻ := mul_nonneg (posPart_nonneg x) (negPart_nonneg y)
  linarith

/-- The negative part of a larger endpoint times the positive part of a
smaller one vanishes. -/
lemma negPart_mul_posPart_of_le {x y : ℚ} (h : x ≤ y) : y⁻ * x⁺ = 0 := by
  have upper : y⁻ * x⁺ ≤ 0 := by
    calc
      y⁻ * x⁺ ≤ x⁻ * x⁺ :=
        mul_le_mul_of_nonneg_right (negPart_anti h) (posPart_nonneg x)
      _ = x⁺ * x⁻ := by rw [mul_comm]
      _ = 0 := posPart_mul_negPart x
  have lower : 0 ≤ y⁻ * x⁺ := mul_nonneg (negPart_nonneg y) (posPart_nonneg x)
  linarith

/-- If two nonnegative rationals have zero product, their maximum is their
sum. -/
lemma max_eq_add_of_mul_eq_zero {x y : ℚ} (hx : 0 ≤ x) (hy : 0 ≤ y)
    (h : x * y = 0) : max x y = x + y := by
  rcases mul_eq_zero.mp h with zero | zero
  · rw [zero, max_eq_right hy, zero_add]
  · rw [zero, max_eq_left hx, add_zero]

/-- The general Lakaev formula: the first display of proposition 1.7.1. -/
def lakaevMul (left right : Interval) : Interval where
  lower :=
    max (left.lower⁺ * right.lower⁺) (left.upper⁻ * right.upper⁻)
      - max (left.upper⁺ * right.lower⁻) (left.lower⁻ * right.upper⁺)
  upper :=
    max (left.upper⁺ * right.upper⁺) (left.lower⁻ * right.lower⁻)
      - max (left.lower⁺ * right.upper⁻) (left.upper⁻ * right.lower⁺)

/-- Formula (1.70): the form valid when one factor is proper. -/
def lakaevMulOneProper (left right : Interval) : Interval where
  lower :=
    left.lower⁺ * right.lower⁺ + left.upper⁻ * right.upper⁻
      - max (left.upper⁺ * right.lower⁻) (left.lower⁻ * right.upper⁺)
  upper :=
    max (left.upper⁺ * right.upper⁺) (left.lower⁻ * right.lower⁻)
      - left.lower⁺ * right.upper⁻
      - left.upper⁻ * right.lower⁺

/-- Formula (1.71): the form valid when one factor is proper and the other is
improper. -/
def lakaevMulMixed (left right : Interval) : Interval where
  lower :=
    left.lower⁺ * right.lower⁺ + left.upper⁻ * right.upper⁻
      - left.upper⁺ * right.lower⁻
      - left.lower⁻ * right.upper⁺
  upper :=
    left.upper⁺ * right.upper⁺ + left.lower⁻ * right.lower⁻
      - left.lower⁺ * right.upper⁻
      - left.upper⁻ * right.lower⁺

/-- The general Lakaev formula is the endpoint formula of the trusted base. -/
theorem krMul_eq_lakaev (left right : Interval) :
    krMul left right = lakaevMul left right := by
  apply Interval.ext <;>
    simp only [krMul, lakaevMul, interval_posPart_eq, interval_negPart_eq]

/-- Proposition 1.7.1, formula (1.70): when one factor is proper. -/
theorem krMul_eq_lakaev_of_proper {left right : Interval}
    (proper : left.IsProper ∨ right.IsProper) :
    krMul left right = lakaevMulOneProper left right := by
  have lowerProduct :
      (left.lower⁺ * right.lower⁺) * (left.upper⁻ * right.upper⁻) = 0 := by
    rcases proper with h | h
    · have zero := posPart_mul_negPart_of_le h
      calc
        (left.lower⁺ * right.lower⁺) * (left.upper⁻ * right.upper⁻)
            = (left.lower⁺ * left.upper⁻) *
                (right.lower⁺ * right.upper⁻) := by ring
        _ = 0 := by rw [zero]; ring
    · have zero := posPart_mul_negPart_of_le h
      calc
        (left.lower⁺ * right.lower⁺) * (left.upper⁻ * right.upper⁻)
            = (right.lower⁺ * right.upper⁻) *
                (left.lower⁺ * left.upper⁻) := by ring
        _ = 0 := by rw [zero]; ring
  have upperProduct :
      (left.lower⁺ * right.upper⁻) * (left.upper⁻ * right.lower⁺) = 0 := by
    rcases proper with h | h
    · have zero := posPart_mul_negPart_of_le h
      calc
        (left.lower⁺ * right.upper⁻) * (left.upper⁻ * right.lower⁺)
            = (left.lower⁺ * left.upper⁻) *
                (right.upper⁻ * right.lower⁺) := by ring
        _ = 0 := by rw [zero]; ring
    · have zero := negPart_mul_posPart_of_le h
      calc
        (left.lower⁺ * right.upper⁻) * (left.upper⁻ * right.lower⁺)
            = (right.upper⁻ * right.lower⁺) *
                (left.lower⁺ * left.upper⁻) := by ring
        _ = 0 := by rw [zero]; ring
  have lowerExpand :
      max (left.lower⁺ * right.lower⁺) (left.upper⁻ * right.upper⁻)
        = left.lower⁺ * right.lower⁺ + left.upper⁻ * right.upper⁻ :=
    max_eq_add_of_mul_eq_zero
      (mul_nonneg (posPart_nonneg _) (posPart_nonneg _))
      (mul_nonneg (negPart_nonneg _) (negPart_nonneg _))
      lowerProduct
  have upperExpand :
      max (left.lower⁺ * right.upper⁻) (left.upper⁻ * right.lower⁺)
        = left.lower⁺ * right.upper⁻ + left.upper⁻ * right.lower⁺ :=
    max_eq_add_of_mul_eq_zero
      (mul_nonneg (posPart_nonneg _) (negPart_nonneg _))
      (mul_nonneg (negPart_nonneg _) (posPart_nonneg _))
      upperProduct
  apply Interval.ext
  · simp only [krMul, lakaevMulOneProper, interval_posPart_eq, interval_negPart_eq]
    rw [lowerExpand]
  · simp only [krMul, lakaevMulOneProper, interval_posPart_eq, interval_negPart_eq]
    rw [upperExpand]
    ring

/-- Proposition 1.7.1, formula (1.71): when exactly one factor is proper. -/
theorem krMul_eq_lakaev_of_mixed {left right : Interval}
    (mixed : (left.IsProper ∧ ¬ right.IsProper) ∨
      (¬ left.IsProper ∧ right.IsProper)) :
    krMul left right = lakaevMulMixed left right := by
  have lowerFirst :
      (left.lower⁺ * right.lower⁺) * (left.upper⁻ * right.upper⁻) = 0 := by
    rcases mixed with ⟨h, _⟩ | ⟨_, h⟩
    · have zero := posPart_mul_negPart_of_le h
      calc
        (left.lower⁺ * right.lower⁺) * (left.upper⁻ * right.upper⁻)
            = (left.lower⁺ * left.upper⁻) *
                (right.lower⁺ * right.upper⁻) := by ring
        _ = 0 := by rw [zero]; ring
    · have zero := posPart_mul_negPart_of_le h
      calc
        (left.lower⁺ * right.lower⁺) * (left.upper⁻ * right.upper⁻)
            = (right.lower⁺ * right.upper⁻) *
                (left.lower⁺ * left.upper⁻) := by ring
        _ = 0 := by rw [zero]; ring
  have lowerSecond :
      (left.upper⁺ * right.lower⁻) * (left.lower⁻ * right.upper⁺) = 0 := by
    rcases mixed with ⟨_, h⟩ | ⟨h, _⟩
    · have improper : right.upper ≤ right.lower := le_of_lt (lt_of_not_ge h)
      have zero := posPart_mul_negPart_of_le improper
      calc
        (left.upper⁺ * right.lower⁻) * (left.lower⁻ * right.upper⁺)
            = (left.upper⁺ * left.lower⁻) *
                (right.upper⁺ * right.lower⁻) := by ring
        _ = 0 := by rw [zero]; ring
    · have improper : left.upper ≤ left.lower := le_of_lt (lt_of_not_ge h)
      have zero := posPart_mul_negPart_of_le improper
      calc
        (left.upper⁺ * right.lower⁻) * (left.lower⁻ * right.upper⁺)
            = (left.upper⁺ * left.lower⁻) *
                (right.upper⁺ * right.lower⁻) := by ring
        _ = 0 := by rw [zero]; ring
  have upperFirst :
      (left.upper⁺ * right.upper⁺) * (left.lower⁻ * right.lower⁻) = 0 := by
    rcases mixed with ⟨_, h⟩ | ⟨h, _⟩
    · have improper : right.upper ≤ right.lower := le_of_lt (lt_of_not_ge h)
      have zero := posPart_mul_negPart_of_le improper
      calc
        (left.upper⁺ * right.upper⁺) * (left.lower⁻ * right.lower⁻)
            = (left.upper⁺ * left.lower⁻) *
                (right.upper⁺ * right.lower⁻) := by ring
        _ = 0 := by rw [zero]; ring
    · have improper : left.upper ≤ left.lower := le_of_lt (lt_of_not_ge h)
      have zero := posPart_mul_negPart_of_le improper
      calc
        (left.upper⁺ * right.upper⁺) * (left.lower⁻ * right.lower⁻)
            = (left.upper⁺ * left.lower⁻) *
                (right.upper⁺ * right.lower⁻) := by ring
        _ = 0 := by rw [zero]; ring
  have upperSecond :
      (left.lower⁺ * right.upper⁻) * (left.upper⁻ * right.lower⁺) = 0 := by
    rcases mixed with ⟨h, _⟩ | ⟨_, h⟩
    · have zero := posPart_mul_negPart_of_le h
      calc
        (left.lower⁺ * right.upper⁻) * (left.upper⁻ * right.lower⁺)
            = (left.lower⁺ * left.upper⁻) *
                (right.upper⁻ * right.lower⁺) := by ring
        _ = 0 := by rw [zero]; ring
    · have zero := negPart_mul_posPart_of_le h
      calc
        (left.lower⁺ * right.upper⁻) * (left.upper⁻ * right.lower⁺)
            = (right.upper⁻ * right.lower⁺) *
                (left.lower⁺ * left.upper⁻) := by ring
        _ = 0 := by rw [zero]; ring
  have lowerFirstExpand :
      max (left.lower⁺ * right.lower⁺) (left.upper⁻ * right.upper⁻)
        = left.lower⁺ * right.lower⁺ + left.upper⁻ * right.upper⁻ :=
    max_eq_add_of_mul_eq_zero
      (mul_nonneg (posPart_nonneg _) (posPart_nonneg _))
      (mul_nonneg (negPart_nonneg _) (negPart_nonneg _))
      lowerFirst
  have lowerSecondExpand :
      max (left.upper⁺ * right.lower⁻) (left.lower⁻ * right.upper⁺)
        = left.upper⁺ * right.lower⁻ + left.lower⁻ * right.upper⁺ :=
    max_eq_add_of_mul_eq_zero
      (mul_nonneg (posPart_nonneg _) (negPart_nonneg _))
      (mul_nonneg (negPart_nonneg _) (posPart_nonneg _))
      lowerSecond
  have upperFirstExpand :
      max (left.upper⁺ * right.upper⁺) (left.lower⁻ * right.lower⁻)
        = left.upper⁺ * right.upper⁺ + left.lower⁻ * right.lower⁻ :=
    max_eq_add_of_mul_eq_zero
      (mul_nonneg (posPart_nonneg _) (posPart_nonneg _))
      (mul_nonneg (negPart_nonneg _) (negPart_nonneg _))
      upperFirst
  have upperSecondExpand :
      max (left.lower⁺ * right.upper⁻) (left.upper⁻ * right.lower⁺)
        = left.lower⁺ * right.upper⁻ + left.upper⁻ * right.lower⁺ :=
    max_eq_add_of_mul_eq_zero
      (mul_nonneg (posPart_nonneg _) (negPart_nonneg _))
      (mul_nonneg (negPart_nonneg _) (posPart_nonneg _))
      upperSecond
  apply Interval.ext
  · simp only [krMul, lakaevMulMixed, interval_posPart_eq, interval_negPart_eq]
    rw [lowerFirstExpand, lowerSecondExpand]
    ring
  · simp only [krMul, lakaevMulMixed, interval_posPart_eq, interval_negPart_eq]
    rw [upperFirstExpand, upperSecondExpand]
    ring

/-- Proposition 1.7.1 collected: the general formula, (1.70) and (1.71). -/
theorem lakaev_multiplication (left right : Interval) :
    krMul left right = lakaevMul left right ∧
      (left.IsProper ∨ right.IsProper →
        krMul left right = lakaevMulOneProper left right) ∧
      (((left.IsProper ∧ ¬ right.IsProper) ∨
        (¬ left.IsProper ∧ right.IsProper)) →
        krMul left right = lakaevMulMixed left right) :=
  ⟨krMul_eq_lakaev left right,
    fun proper => krMul_eq_lakaev_of_proper proper,
    fun mixed => krMul_eq_lakaev_of_mixed mixed⟩

end LakaevProduct

end IntvalpyKernel
