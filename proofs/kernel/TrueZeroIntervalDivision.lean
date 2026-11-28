import kernel.Basic

/-!
WP-2 step 2, algebraic slice: total rational Kaucher division by the exact
interval `[0,0]`. The rational endpoint model uses the total convention
`1 / 0 = 0`, so `reciprocal [0,0] = [0,0]`. Therefore dividing any finite
rational interval by `[0,0]`, and dividing `[0,0]` by any finite rational
interval, both give `[0,0]`.

This is a statement about the unguarded algebraic operation `krDiv` only. It
does not change the WP-1 guarded zero-free division boundary, the WP-2 NaI and
`none` policies, decorated interval results, IEEE flavors, binary64 or compiled
conformance.
-/

namespace IntvalpyKernel

namespace Interval

/-- Total algebraic division laws for the exact zero interval. -/
theorem true_zero_interval_division_laws (operand : Interval) :
    krDiv operand zeroInterval = zeroInterval ∧
    krDiv zeroInterval operand = zeroInterval := by
  constructor
  · rcases operand with ⟨lower, upper⟩
    ext <;> simp [krDiv, reciprocal, krMul, zeroInterval, posPart, negPart]
  · rcases operand with ⟨lower, upper⟩
    ext <;> simp [krDiv, reciprocal, krMul, zeroInterval, posPart, negPart]

end Interval

end IntvalpyKernel
