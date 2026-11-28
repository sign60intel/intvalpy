import kernel.Basic
import kernel.InclusionMonotonicity

/-!
Stage 2 slice: rational division by a denominator interval that is strictly
separated from zero. The statement is machine-checked for finite rational
endpoint pairs only; it does not cover IEEE-754 rounding, division by an
interval containing zero, or the compiled Cython kernel.
-/

namespace IntvalpyKernel

namespace Interval

/-- The reciprocal of a proper interval avoiding zero is proper. -/
lemma reciprocal_proper_of_avoidZero
    (interval : Interval)
    (proper : IsProper interval)
    (zero_free : avoidsZero interval) :
    IsProper (reciprocal interval) := by
  rcases interval with ⟨lower, upper⟩
  simp [IsProper, reciprocal, avoidsZero] at proper zero_free ⊢
  rcases zero_free with ⟨lower_pos, upper_pos⟩ | ⟨lower_neg, upper_neg⟩
  · simpa [one_div] using one_div_le_one_div_of_le lower_pos proper
  · have upper_neg_pos : 0 < -upper := by linarith
    have lower_neg_pos : 0 < -lower := by linarith
    have neg_upper_le_neg_lower : -upper ≤ -lower := by linarith
    have reciprocal_bound :
        1 / (-lower) ≤ 1 / (-upper) :=
      one_div_le_one_div_of_le upper_neg_pos neg_upper_le_neg_lower
    have : 1 / upper ≤ 1 / lower := by
      field_simp at reciprocal_bound ⊢
      linarith
    simpa [one_div] using this

/-- Reciprocal is inclusion-isotone for proper intervals avoiding zero. If the
inner denominator is contained in the outer denominator, the reciprocal of the
inner denominator is contained in the reciprocal of the outer denominator. -/
lemma included_reciprocal_of_avoidZero
    {inner outer : Interval}
    (inclusion : Included inner outer)
    (inner_zero_free : avoidsZero inner)
    (outer_zero_free : avoidsZero outer) :
    Included (reciprocal inner) (reciprocal outer) := by
  rcases inner with ⟨inner_lower, inner_upper⟩
  rcases outer with ⟨outer_lower, outer_upper⟩
  simp [Included, reciprocal, avoidsZero] at inclusion inner_zero_free outer_zero_free ⊢
  rcases inner_zero_free with
    ⟨inner_lower_pos, inner_upper_pos⟩ | ⟨inner_lower_neg, inner_upper_neg⟩
  · rcases outer_zero_free with
      ⟨outer_lower_pos, outer_upper_pos⟩ | ⟨outer_lower_neg, outer_upper_neg⟩
    · constructor
      · simpa [one_div] using
          one_div_le_one_div_of_le inner_upper_pos inclusion.2
      · simpa [one_div] using
          one_div_le_one_div_of_le outer_lower_pos inclusion.1
    · linarith
  · rcases outer_zero_free with
      ⟨outer_lower_pos, outer_upper_pos⟩ | ⟨outer_lower_neg, outer_upper_neg⟩
    · linarith
    · constructor
      · have outer_upper_neg_pos : 0 < -outer_upper := by linarith
        have neg_upper_le_neg_inner_upper : -outer_upper ≤ -inner_upper := by linarith
        have reciprocal_bound :
            1 / (-inner_upper) ≤ 1 / (-outer_upper) :=
          one_div_le_one_div_of_le outer_upper_neg_pos
            neg_upper_le_neg_inner_upper
        have : 1 / outer_upper ≤ 1 / inner_upper := by
          field_simp at reciprocal_bound ⊢
          linarith
        simpa [one_div] using this
      · have inner_lower_neg_pos : 0 < -inner_lower := by linarith
        have neg_inner_lower_le_neg_outer_lower : -inner_lower ≤ -outer_lower := by linarith
        have reciprocal_bound :
            1 / (-outer_lower) ≤ 1 / (-inner_lower) :=
          one_div_le_one_div_of_le inner_lower_neg_pos
            neg_inner_lower_le_neg_outer_lower
        have : 1 / inner_lower ≤ 1 / outer_lower := by
          field_simp at reciprocal_bound ⊢
          linarith
        simpa [one_div] using this

/-- Inclusion isotonicity for Kaucher division by zero-free proper denominators.
The proof uses reciprocal inclusion isotonicity followed by the already proved
Kaucher multiplication isotonicity. -/
theorem included_krDiv_zero_free
    {inner_left outer_left inner_right outer_right : Interval}
    (inner_left_proper : IsProper inner_left)
    (outer_left_proper : IsProper outer_left)
    (inner_right_proper : IsProper inner_right)
    (outer_right_proper : IsProper outer_right)
    (inner_right_zero_free : avoidsZero inner_right)
    (outer_right_zero_free : avoidsZero outer_right)
    (left_inclusion : Included inner_left outer_left)
    (right_inclusion : Included inner_right outer_right) :
    Included (krDiv inner_left inner_right) (krDiv outer_left outer_right) := by
  have inner_reciprocal_proper : IsProper (reciprocal inner_right) :=
    reciprocal_proper_of_avoidZero inner_right inner_right_proper inner_right_zero_free
  have outer_reciprocal_proper : IsProper (reciprocal outer_right) :=
    reciprocal_proper_of_avoidZero outer_right outer_right_proper outer_right_zero_free
  have reciprocal_inclusion :
      Included (reciprocal inner_right) (reciprocal outer_right) :=
    included_reciprocal_of_avoidZero right_inclusion
      inner_right_zero_free outer_right_zero_free
  simpa [krDiv] using
    included_krMul inner_left_proper inner_reciprocal_proper
      outer_left_proper outer_reciprocal_proper
      left_inclusion reciprocal_inclusion

end Interval

end IntvalpyKernel
