import kernel.Basic

/-!
WP-2 step 2, classification slice: an unrestricted iff for exact zero products
in the finite rational Kaucher endpoint model. The statement covers proper,
improper, crossing, touching and zero-interval operands; it is not a separate
witness class and does not alter the existing zero-divisor witness theorems.

The characterization is given by the exact `posPart`/`negPart`/`max` endpoint
equations used by the Python trusted base. No sign taxonomy, floating point,
decorations, IEEE flavors or compiled conformance is claimed.
-/

namespace IntvalpyKernel

namespace Interval

/-- Full finite-rational Kaucher zero-divisor characterization: the exact zero
product holds if and only if both endpoint equations hold. -/
theorem kaucher_zero_divisor_iff (left right : Interval) :
    krMul left right = zeroInterval ↔
      max (posPart left.lower * posPart right.lower)
          (negPart left.upper * negPart right.upper) =
        max (posPart left.upper * negPart right.lower)
            (negPart left.lower * posPart right.upper) ∧
      max (posPart left.upper * posPart right.upper)
          (negPart left.lower * negPart right.lower) =
        max (posPart left.lower * negPart right.upper)
            (negPart left.upper * posPart right.lower) := by
  rcases left with ⟨left_lower, left_upper⟩
  rcases right with ⟨right_lower, right_upper⟩
  simp [krMul, zeroInterval, sub_eq_zero]

end Interval

end IntvalpyKernel
