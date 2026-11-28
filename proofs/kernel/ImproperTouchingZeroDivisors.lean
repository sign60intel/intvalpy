import kernel.Basic

/-!
Stage 2 slice: an improper zero-divisor witness class whose improper factor
touches zero. One factor is improper touching zero, meaning `[a, 0]` with
`a > 0` or `[0, b]` with `b < 0`; the other factor is proper and contains zero
without being the exact zero interval. The product is then exactly `zeroInterval`
and both factors are nonzero. The two orders are covered. This is one witness
class, not a full classification of zero divisors, and it makes no claim about
floating-point or compiled arithmetic.
-/

namespace IntvalpyKernel

namespace Interval

set_option maxHeartbeats 800000

/-- An improper interval with exactly one endpoint at zero. -/
def improperTouchingZero (interval : Interval) : Prop :=
  (0 < interval.lower ∧ interval.upper = 0) ∨
  (interval.lower = 0 ∧ interval.upper < 0)

/-- A proper interval containing zero which is not the exact zero interval. -/
def properContainsZero (interval : Interval) : Prop :=
  interval.lower ≤ interval.upper ∧ interval.lower ≤ 0 ∧
    0 ≤ interval.upper ∧ interval ≠ zeroInterval

private lemma touching_zero_nonzero (interval : Interval)
    (h : improperTouchingZero interval) : interval ≠ zeroInterval := by
  intro hz
  rcases interval with ⟨a, b⟩
  simp [improperTouchingZero] at h
  rcases h with ⟨ha, hb⟩ | ⟨ha, hb⟩
  · have ha0 : a = 0 := by
      have := congrArg (fun i : Interval => i.lower) hz
      simpa [zeroInterval] using this
    linarith
  · have hb0 : b = 0 := by
      have := congrArg (fun i : Interval => i.upper) hz
      simpa [zeroInterval] using this
    linarith

/-- An improper factor touching zero multiplied by a proper zero-containing
factor gives the exact zero interval; both factors are nonzero. -/
theorem improper_touching_zero_zero_divisor (left right : Interval)
    (h : (improperTouchingZero left ∧ properContainsZero right) ∨
      (properContainsZero left ∧ improperTouchingZero right)) :
    krMul left right = zeroInterval ∧
      left ≠ zeroInterval ∧ right ≠ zeroInterval := by
  rcases left with ⟨a, b⟩
  rcases right with ⟨c, d⟩
  simp [improperTouchingZero, properContainsZero] at h
  rcases h with hleft | hright
  · rcases hleft with ⟨htouch, hproper⟩
    rcases hproper with ⟨hcd, hc, hd, hright_nonzero⟩
    have hleft_nonzero : (⟨a, b⟩ : Interval) ≠ zeroInterval :=
      touching_zero_nonzero ⟨a, b⟩ htouch
    refine ⟨?_, hleft_nonzero, hright_nonzero⟩
    rcases htouch with ⟨ha, hb⟩ | ⟨ha, hb⟩
    · subst b
      ext <;> simp [krMul, zeroInterval, posPart, negPart, le_of_lt ha, hc, hd]
    · subst a
      ext <;> simp [krMul, zeroInterval, posPart, negPart, le_of_lt hb, hc, hd]
  · rcases hright with ⟨hproper, htouch⟩
    rcases hproper with ⟨hab, ha, hb, hleft_nonzero⟩
    have hright_nonzero : (⟨c, d⟩ : Interval) ≠ zeroInterval :=
      touching_zero_nonzero ⟨c, d⟩ htouch
    refine ⟨?_, hleft_nonzero, hright_nonzero⟩
    rcases htouch with ⟨hc, hd⟩ | ⟨hc, hd⟩
    · subst d
      ext <;> simp [krMul, zeroInterval, posPart, negPart, ha, hb, le_of_lt hc]
    · subst c
      ext <;> simp [krMul, zeroInterval, posPart, negPart, ha, hb, le_of_lt hd]

end Interval

end IntvalpyKernel
