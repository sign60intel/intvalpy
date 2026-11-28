import kernel.Basic

/-!
Stage 2 slice: an improper crossing zero-divisor witness multiplied by a proper
factor that touches zero. One factor is crossing improper (`lower > 0 > upper`)
and the other is proper touching zero (`[0, b]` with `b > 0`, or `[a, 0]` with
`a < 0`). Their exact rational Kaucher product is `zeroInterval` in both
operand orders and both factors are nonzero. This is one witness class, not a
full classification of zero divisors.
-/

namespace IntvalpyKernel

namespace Interval

set_option maxHeartbeats 800000

/-- An improper interval strictly crossing zero. -/
def crossingImproper (interval : Interval) : Prop :=
  0 < interval.lower ∧ interval.upper < 0

/-- A proper interval with exactly one endpoint at zero. -/
def properTouchingZero (interval : Interval) : Prop :=
  (interval.lower = 0 ∧ 0 < interval.upper) ∨
    (interval.lower < 0 ∧ interval.upper = 0)

private lemma crossing_improper_nonzero (interval : Interval)
    (h : crossingImproper interval) : interval ≠ zeroInterval := by
  intro hz
  have hlower := congrArg (fun i : Interval => i.lower) hz
  have hupper := congrArg (fun i : Interval => i.upper) hz
  simp [zeroInterval] at hlower hupper
  linarith [h.1, h.2]

private lemma proper_touching_zero_nonzero (interval : Interval)
    (h : properTouchingZero interval) : interval ≠ zeroInterval := by
  intro hz
  rcases interval with ⟨a, b⟩
  simp [properTouchingZero] at h
  rcases h with ⟨ha, hb⟩ | ⟨ha, hb⟩
  · have hb0 : b = 0 := by
      have := congrArg (fun i : Interval => i.upper) hz
      simpa [zeroInterval] using this
    linarith
  · have ha0 : a = 0 := by
      have := congrArg (fun i : Interval => i.lower) hz
      simpa [zeroInterval] using this
    linarith

/-- A crossing improper factor plus a proper touching-zero factor is a
nontrivial zero-divisor pair, in either order. -/
theorem improper_crossing_touching_zero_divisor (left right : Interval)
    (h : (crossingImproper left ∧ properTouchingZero right) ∨
      (properTouchingZero left ∧ crossingImproper right)) :
    krMul left right = zeroInterval ∧
      left ≠ zeroInterval ∧ right ≠ zeroInterval := by
  rcases left with ⟨a, b⟩
  rcases right with ⟨c, d⟩
  simp [crossingImproper, properTouchingZero] at h
  rcases h with hleft | hright
  · rcases hleft with ⟨hcross, htouch⟩
    have hleft_nonzero : (⟨a, b⟩ : Interval) ≠ zeroInterval :=
      crossing_improper_nonzero ⟨a, b⟩ hcross
    have hright_nonzero : (⟨c, d⟩ : Interval) ≠ zeroInterval :=
      proper_touching_zero_nonzero ⟨c, d⟩ htouch
    refine ⟨?_, hleft_nonzero, hright_nonzero⟩
    rcases htouch with ⟨hc, hd⟩ | ⟨hc, hd⟩
    · subst c
      have ha_max : max a 0 = a := max_eq_left (le_of_lt hcross.1)
      have hb_max : max b 0 = 0 := max_eq_right (le_of_lt hcross.2)
      have hd_max : max d 0 = d := max_eq_left (le_of_lt hd)
      ext <;> simp [krMul, zeroInterval, posPart, negPart, ha_max, hb_max,
        hd_max]
    · subst d
      have ha_max : max a 0 = a := max_eq_left (le_of_lt hcross.1)
      have hb_max : max b 0 = 0 := max_eq_right (le_of_lt hcross.2)
      have hc_max : max c 0 = 0 := max_eq_right (le_of_lt hc)
      ext <;> simp [krMul, zeroInterval, posPart, negPart, ha_max, hb_max,
        hc_max]
  · rcases hright with ⟨htouch, hcross⟩
    have hleft_nonzero : (⟨a, b⟩ : Interval) ≠ zeroInterval :=
      proper_touching_zero_nonzero ⟨a, b⟩ htouch
    have hright_nonzero : (⟨c, d⟩ : Interval) ≠ zeroInterval :=
      crossing_improper_nonzero ⟨c, d⟩ hcross
    refine ⟨?_, hleft_nonzero, hright_nonzero⟩
    rcases htouch with ⟨ha, hb⟩ | ⟨ha, hb⟩
    · subst a
      have hb_max : max b 0 = b := max_eq_left (le_of_lt hb)
      have hc_max : max c 0 = c := max_eq_left (le_of_lt hcross.1)
      have hd_max : max d 0 = 0 := max_eq_right (le_of_lt hcross.2)
      ext <;> simp [krMul, zeroInterval, posPart, negPart, hb_max, hc_max,
        hd_max]
    · subst b
      have ha_max : max a 0 = 0 := max_eq_right (le_of_lt ha)
      have hc_max : max c 0 = c := max_eq_left (le_of_lt hcross.1)
      have hd_max : max d 0 = 0 := max_eq_right (le_of_lt hcross.2)
      ext <;> simp [krMul, zeroInterval, posPart, negPart, ha_max, hc_max,
        hd_max]

end Interval

end IntvalpyKernel
