import kernel.Basic

/-!
Stage 2 theorem: Kaucher duality commutes with the exact rational endpoint
formula for multiplication. This is a machine-checked statement about the
finite rational model only; it says nothing about compiled or rounded code.
-/

namespace IntvalpyKernel

namespace Interval

/-- Duality commutes with multiplication for every rational endpoint pair,
proper or improper, because it swaps the two endpoint formulas. -/
theorem dual_mul (left right : Interval) :
    dual (krMul left right) = krMul (dual left) (dual right) := by
  rcases left with ⟨left_lower, left_upper⟩
  rcases right with ⟨right_lower, right_upper⟩
  ext <;> rfl

end Interval

end IntvalpyKernel
