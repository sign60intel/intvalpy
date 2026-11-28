import kernel.Basic

/-!
Stage 2 slice: complementary zero-divisor case. If both rational endpoint pairs
avoid zero, their exact Kaucher product cannot be the exact zero interval. No
properness assumption is needed; positive and negative improper endpoint orders
are covered. This is not a full classification of zero divisors, and it makes
no claim about floating-point or compiled arithmetic.
-/

namespace IntvalpyKernel

namespace Interval

/-- The product of two zero-free rational endpoint pairs is nonzero. -/
theorem zero_free_product_nonzero (left right : Interval)
    (left_zero_free : avoidsZero left)
    (right_zero_free : avoidsZero right) :
    krMul left right ≠ zeroInterval := by
  rcases left with ⟨a, b⟩
  rcases right with ⟨c, d⟩
  simp [avoidsZero] at left_zero_free right_zero_free
  intro product_zero
  have lower_zero := congrArg lower product_zero
  simp [krMul, zeroInterval] at lower_zero
  rcases left_zero_free with ⟨ha, hb⟩ | ⟨ha, hb⟩
  · rcases right_zero_free with ⟨hc, hd⟩ | ⟨hc, hd⟩
    · have hpos : 0 < a * c := mul_pos ha hc
      simp [posPart, negPart, le_of_lt ha, le_of_lt hb, le_of_lt hc,
        le_of_lt hd] at lower_zero
      linarith
    · have hneg : b * c < 0 := mul_neg_of_pos_of_neg hb hc
      simp [posPart, negPart, le_of_lt ha, le_of_lt hb, le_of_lt hc,
        le_of_lt hd] at lower_zero
      linarith
  · rcases right_zero_free with ⟨hc, hd⟩ | ⟨hc, hd⟩
    · have hneg : a * d < 0 := mul_neg_of_neg_of_pos ha hd
      simp [posPart, negPart, le_of_lt ha, le_of_lt hb, le_of_lt hc,
        le_of_lt hd] at lower_zero
      linarith
    · have hpos : 0 < b * d := mul_pos_of_neg_of_neg hb hd
      simp [posPart, negPart, le_of_lt ha, le_of_lt hb, le_of_lt hc,
        le_of_lt hd] at lower_zero
      linarith

end Interval

end IntvalpyKernel
