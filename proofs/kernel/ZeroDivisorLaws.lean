import kernel.Basic
import kernel.KRMultiplication

/-!
Stage 2 theorem: on proper finite rational intervals, a zero product forces at
least one factor to be the exact zero interval. Improper zero divisors and
compiled floating-point arithmetic are explicitly outside this statement.
-/

namespace IntvalpyKernel

namespace Interval

/-- Every corner product lies between the classical lower and upper endpoint. -/
private lemma corner_products_bounded (left right : Interval) :
    standardLower left right ≤ left.lower * right.lower ∧
    left.lower * right.lower ≤ standardUpper left right ∧
    standardLower left right ≤ left.lower * right.upper ∧
    left.lower * right.upper ≤ standardUpper left right ∧
    standardLower left right ≤ left.upper * right.lower ∧
    left.upper * right.lower ≤ standardUpper left right ∧
    standardLower left right ≤ left.upper * right.upper ∧
    left.upper * right.upper ≤ standardUpper left right := by
  rcases left with ⟨left_lower, left_upper⟩
  rcases right with ⟨right_lower, right_upper⟩
  dsimp [standardLower, standardUpper]
  repeat' constructor
  · exact le_trans (min_le_left _ _) (min_le_left _ _)
  · exact le_trans (le_max_left _ _) (le_max_left _ _)
  · exact le_trans (min_le_left _ _) (min_le_right _ _)
  · exact le_trans (le_max_right _ _) (le_max_left _ _)
  · exact le_trans (min_le_right _ _) (min_le_left _ _)
  · exact le_trans (le_max_left _ _) (le_max_right _ _)
  · exact le_trans (min_le_right _ _) (min_le_right _ _)
  · exact le_trans (le_max_right _ _) (le_max_right _ _)

/-- A zero product of proper intervals has a zero factor. -/
theorem zero_product_implies_zero_factor
    {left right : Interval}
    (left_proper : IsProper left) (right_proper : IsProper right)
    (product_zero : krMul left right = zeroInterval) :
    left = zeroInterval ∨ right = zeroInterval := by
  rcases left with ⟨left_lower, left_upper⟩
  rcases right with ⟨right_lower, right_upper⟩
  change left_lower ≤ left_upper at left_proper
  change right_lower ≤ right_upper at right_proper
  have lower_zero :
      standardLower ({ lower := left_lower, upper := left_upper } : Interval)
        ({ lower := right_lower, upper := right_upper } : Interval) = 0 := by
    have endpoint := congrArg Interval.lower product_zero
    rw [krMul_lower_eq_standardLower
      (show IsProper ({ lower := left_lower, upper := left_upper } : Interval)
        from left_proper)
      (show IsProper ({ lower := right_lower, upper := right_upper } : Interval)
        from right_proper)] at endpoint
    simpa [zeroInterval] using endpoint
  have upper_zero :
      standardUpper ({ lower := left_lower, upper := left_upper } : Interval)
        ({ lower := right_lower, upper := right_upper } : Interval) = 0 := by
    have endpoint := congrArg Interval.upper product_zero
    rw [krMul_upper_eq_standardUpper
      (show IsProper ({ lower := left_lower, upper := left_upper } : Interval)
        from left_proper)
      (show IsProper ({ lower := right_lower, upper := right_upper } : Interval)
        from right_proper)] at endpoint
    simpa [zeroInterval] using endpoint
  have bounds := corner_products_bounded
    ({ lower := left_lower, upper := left_upper } : Interval)
    ({ lower := right_lower, upper := right_upper } : Interval)
  rcases bounds with
    ⟨lower_ll, upper_ll, lower_lu, upper_lu,
      lower_ul, upper_ul, lower_uu, upper_uu⟩
  have lower_left_lower : left_lower * right_lower = 0 := by
    rw [lower_zero] at lower_ll
    rw [upper_zero] at upper_ll
    exact le_antisymm upper_ll lower_ll
  have lower_left_upper : left_lower * right_upper = 0 := by
    rw [lower_zero] at lower_lu
    rw [upper_zero] at upper_lu
    exact le_antisymm upper_lu lower_lu
  have upper_left_lower : left_upper * right_lower = 0 := by
    rw [lower_zero] at lower_ul
    rw [upper_zero] at upper_ul
    exact le_antisymm upper_ul lower_ul
  have upper_left_upper : left_upper * right_upper = 0 := by
    rw [lower_zero] at lower_uu
    rw [upper_zero] at upper_uu
    exact le_antisymm upper_uu lower_uu
  by_cases right_zero : right_lower = 0 ∧ right_upper = 0
  · right
    ext <;> simp [zeroInterval, right_zero]
  · left
    have left_lower_zero : left_lower = 0 := by
      by_cases right_lower_zero : right_lower = 0
      · have right_upper_ne_zero : right_upper ≠ 0 := by
          intro right_upper_zero
          exact right_zero ⟨right_lower_zero, right_upper_zero⟩
        exact (mul_eq_zero.mp lower_left_upper).resolve_right right_upper_ne_zero
      · exact (mul_eq_zero.mp lower_left_lower).resolve_right right_lower_zero
    have left_upper_zero : left_upper = 0 := by
      by_cases right_lower_zero : right_lower = 0
      · have right_upper_ne_zero : right_upper ≠ 0 := by
          intro right_upper_zero
          exact right_zero ⟨right_lower_zero, right_upper_zero⟩
        exact (mul_eq_zero.mp upper_left_upper).resolve_right right_upper_ne_zero
      · exact (mul_eq_zero.mp upper_left_lower).resolve_right right_lower_zero
    ext <;> simp [zeroInterval, left_lower_zero, left_upper_zero]

end Interval

end IntvalpyKernel
