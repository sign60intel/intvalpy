import kernel.Basic

/-!
Stage 2 slice: an explicit improper Kaucher zero-divisor witness. A crossing
improper interval multiplied by a crossing proper interval, in either order,
has the exact zero product while both factors are nonzero. This is a witness
class, not a full classification of all improper zero divisors.
-/

namespace IntvalpyKernel

namespace Interval

/-- A crossing improper factor and a crossing proper factor form a nontrivial
zero-divisor pair. The symmetric orientation is also covered. -/
theorem improper_crossing_zero_divisor
    (left right : Interval)
    (hypothesis :
      (0 < left.lower ∧ left.upper < 0 ∧ right.lower < 0 ∧ 0 < right.upper) ∨
      (left.lower < 0 ∧ 0 < left.upper ∧ 0 < right.lower ∧ right.upper < 0)) :
    krMul left right = zeroInterval ∧ left ≠ zeroInterval ∧ right ≠ zeroInterval := by
  rcases left with ⟨left_lower, left_upper⟩
  rcases right with ⟨right_lower, right_upper⟩
  simp only at hypothesis
  rcases hypothesis with
    ⟨left_lower_pos, left_upper_neg, right_lower_neg, right_upper_pos⟩ |
    ⟨left_lower_neg, left_upper_pos, right_lower_pos, right_upper_neg⟩
  · have left_lower_nonneg : 0 ≤ left_lower := le_of_lt left_lower_pos
    have left_upper_nonpos : left_upper ≤ 0 := le_of_lt left_upper_neg
    have right_lower_nonpos : right_lower ≤ 0 := le_of_lt right_lower_neg
    have right_upper_nonneg : 0 ≤ right_upper := le_of_lt right_upper_pos
    constructor
    · ext <;> simp [krMul, posPart, negPart, zeroInterval,
        left_lower_nonneg, left_upper_nonpos,
        right_lower_nonpos, right_upper_nonneg]
    · constructor
      · intro equality
        have endpoint := congrArg lower equality
        simp [zeroInterval] at endpoint
        linarith
      · intro equality
        have endpoint := congrArg lower equality
        simp [zeroInterval] at endpoint
        linarith
  · have left_lower_nonpos : left_lower ≤ 0 := le_of_lt left_lower_neg
    have left_upper_nonneg : 0 ≤ left_upper := le_of_lt left_upper_pos
    have right_lower_nonneg : 0 ≤ right_lower := le_of_lt right_lower_pos
    have right_upper_nonpos : right_upper ≤ 0 := le_of_lt right_upper_neg
    constructor
    · ext <;> simp [krMul, posPart, negPart, zeroInterval,
        left_lower_nonpos, left_upper_nonneg,
        right_lower_nonneg, right_upper_nonpos]
    · constructor
      · intro equality
        have endpoint := congrArg lower equality
        simp [zeroInterval] at endpoint
        linarith
      · intro equality
        have endpoint := congrArg lower equality
        simp [zeroInterval] at endpoint
        linarith

end Interval

end IntvalpyKernel
