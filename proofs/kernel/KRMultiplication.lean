import kernel.Basic

/-!
Stage 1 theorem: the exact Kaucher endpoint formula agrees with the classical
minimum/maximum of the four corner products on proper finite intervals.

This is a machine-checked statement about rational endpoints only. It says
nothing about floating-point evaluation or compiled Cython code.
-/

namespace IntvalpyKernel

set_option maxHeartbeats 800000

namespace Interval

/-- Reduce finite `min`/`max` expressions when local linear/nonlinear facts
determine the ordering. This keeps the sign-case proofs short without adding
any axiom. -/
macro "minmax_norm" : tactic => `(tactic|
  repeat (first
    | rw [min_eq_left (by nlinarith)]
    | rw [min_eq_right (by nlinarith)]
    | rw [max_eq_left (by nlinarith)]
    | rw [max_eq_right (by nlinarith)]))

/-- The lower endpoint from `_kaucher_mul` equals the minimum corner product. -/
theorem krMul_lower_eq_standardLower
    {left right : Interval}
    (left_proper : IsProper left) (right_proper : IsProper right) :
    (krMul left right).lower = standardLower left right := by
  rcases left with ⟨left_lower, left_upper⟩
  rcases right with ⟨right_lower, right_upper⟩
  simp only [IsProper] at left_proper right_proper
  by_cases left_lower_nonneg : 0 ≤ left_lower <;>
    by_cases left_upper_nonneg : 0 ≤ left_upper <;>
    by_cases right_lower_nonneg : 0 ≤ right_lower <;>
    by_cases right_upper_nonneg : 0 ≤ right_upper
  all_goals
    try have left_lower_negative : left_lower < 0 := lt_of_not_ge left_lower_nonneg
    try have left_upper_negative : left_upper < 0 := lt_of_not_ge left_upper_nonneg
    try have right_lower_negative : right_lower < 0 := lt_of_not_ge right_lower_nonneg
    try have right_upper_negative : right_upper < 0 := lt_of_not_ge right_upper_nonneg
    try have ll_rl_le_ll_ru : left_lower * right_lower ≤ left_lower * right_upper :=
      mul_le_mul_of_nonneg_left right_proper left_lower_nonneg
    try have ll_ru_le_ll_rl : left_lower * right_upper ≤ left_lower * right_lower :=
      mul_le_mul_of_nonpos_left right_proper (le_of_lt left_lower_negative)
    try have lu_rl_le_lu_ru : left_upper * right_lower ≤ left_upper * right_upper :=
      mul_le_mul_of_nonneg_left right_proper left_upper_nonneg
    try have lu_ru_le_lu_rl : left_upper * right_upper ≤ left_upper * right_lower :=
      mul_le_mul_of_nonpos_left right_proper (le_of_lt left_upper_negative)
    try have ll_rl_le_lu_rl : left_lower * right_lower ≤ left_upper * right_lower :=
      mul_le_mul_of_nonneg_right left_proper right_lower_nonneg
    try have lu_rl_le_ll_rl : left_upper * right_lower ≤ left_lower * right_lower :=
      mul_le_mul_of_nonpos_right left_proper (le_of_lt right_lower_negative)
    try have ll_ru_le_lu_ru : left_lower * right_upper ≤ left_upper * right_upper :=
      mul_le_mul_of_nonneg_right left_proper right_upper_nonneg
    try have lu_ru_le_ll_ru : left_upper * right_upper ≤ left_lower * right_upper :=
      mul_le_mul_of_nonpos_right left_proper (le_of_lt right_upper_negative)
    simp [krMul, standardLower, posPart_eq_ite, negPart_eq_ite,
      left_lower_nonneg, left_upper_nonneg,
      right_lower_nonneg, right_upper_nonneg]
    simp only [min_def, max_def]
    split_ifs <;> ring_nf <;> nlinarith [left_proper, right_proper]

/-- The upper endpoint from `_kaucher_mul` equals the maximum corner product. -/
theorem krMul_upper_eq_standardUpper
    {left right : Interval}
    (left_proper : IsProper left) (right_proper : IsProper right) :
    (krMul left right).upper = standardUpper left right := by
  rcases left with ⟨left_lower, left_upper⟩
  rcases right with ⟨right_lower, right_upper⟩
  simp only [IsProper] at left_proper right_proper
  by_cases left_lower_nonneg : 0 ≤ left_lower <;>
    by_cases left_upper_nonneg : 0 ≤ left_upper <;>
    by_cases right_lower_nonneg : 0 ≤ right_lower <;>
    by_cases right_upper_nonneg : 0 ≤ right_upper
  all_goals
    try have left_lower_negative : left_lower < 0 := lt_of_not_ge left_lower_nonneg
    try have left_upper_negative : left_upper < 0 := lt_of_not_ge left_upper_nonneg
    try have right_lower_negative : right_lower < 0 := lt_of_not_ge right_lower_nonneg
    try have right_upper_negative : right_upper < 0 := lt_of_not_ge right_upper_nonneg
    try have ll_rl_le_ll_ru : left_lower * right_lower ≤ left_lower * right_upper :=
      mul_le_mul_of_nonneg_left right_proper left_lower_nonneg
    try have ll_ru_le_ll_rl : left_lower * right_upper ≤ left_lower * right_lower :=
      mul_le_mul_of_nonpos_left right_proper (le_of_lt left_lower_negative)
    try have lu_rl_le_lu_ru : left_upper * right_lower ≤ left_upper * right_upper :=
      mul_le_mul_of_nonneg_left right_proper left_upper_nonneg
    try have lu_ru_le_lu_rl : left_upper * right_upper ≤ left_upper * right_lower :=
      mul_le_mul_of_nonpos_left right_proper (le_of_lt left_upper_negative)
    try have ll_rl_le_lu_rl : left_lower * right_lower ≤ left_upper * right_lower :=
      mul_le_mul_of_nonneg_right left_proper right_lower_nonneg
    try have lu_rl_le_ll_rl : left_upper * right_lower ≤ left_lower * right_lower :=
      mul_le_mul_of_nonpos_right left_proper (le_of_lt right_lower_negative)
    try have ll_ru_le_lu_ru : left_lower * right_upper ≤ left_upper * right_upper :=
      mul_le_mul_of_nonneg_right left_proper right_upper_nonneg
    try have lu_ru_le_ll_ru : left_upper * right_upper ≤ left_lower * right_upper :=
      mul_le_mul_of_nonpos_right left_proper (le_of_lt right_upper_negative)
    simp [krMul, standardUpper, posPart_eq_ite, negPart_eq_ite,
      left_lower_nonneg, left_upper_nonneg,
      right_lower_nonneg, right_upper_nonneg]
    simp only [min_def, max_def]
    split_ifs <;> ring_nf <;> nlinarith [left_proper, right_proper]

end Interval

end IntvalpyKernel
