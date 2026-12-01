import kernel.KernelMathlib
import kernel.Stage5Reference

/-!
Unconditional endpoint order for the Stage 5 extracted integer mirror.

`kernel/Stage5Reference.lean` proves that an in-range exact value lies between
the mirrored downward and upward endpoints after scaling. This module proves
the weaker but unconditional statement that the two mirrored endpoints are
ordered for every positive format and denominator, including the saturated
out-of-range case.

Scope and non-claims:
  * this is a theorem about the integer mirror only; no generated C, compiled
    binary, `cc` flags, `.so`, Cython, LLVM, real `double`, `fenv`, libm or
    hardware arithmetic is claimed;
  * the format must have a positive quantum denominator and step count, and the
    denominator must be positive; `num` may be any integer, including values
    outside the symmetric range;
  * no new executable entry point is exported by this module.
-/

namespace IntvalpyKernel

namespace Stage5EndpointOrder

open Stage5Mirror
open Stage5Reference

/-- The integer clamp is monotone in the clamped value. -/
lemma clampScaled_mono (steps : Nat) {a b : Int} (h : a ≤ b) :
    clampScaled steps a ≤ clampScaled steps b := by
  unfold clampScaled
  exact max_le_max le_rfl (min_le_min le_rfl h)

/-- Integer floor never exceeds integer ceiling for the scaled rational. -/
lemma floor_scaled_le_ceil_scaled (unitDen : Nat) (hunit : 0 < unitDen)
    (den : Nat) (hden : 0 < den) (num : Int) :
    floorScaled num unitDen den ≤ ceilScaled num unitDen den := by
  have hfloor := floor_scaled_refines unitDen hunit den hden num
  have hceil := ceil_scaled_refines unitDen hunit den hden num
  have hscaled :
      ((floorScaled num unitDen den : Int) : ℚ) ≤
        ((ceilScaled num unitDen den : Int) : ℚ) := by
    rw [hfloor, hceil]
    exact_mod_cast Int.floor_le_ceil
      (((num : ℚ) / (den : ℚ)) / ((1 : ℚ) / (unitDen : ℚ)))
  exact_mod_cast hscaled

/-- The mirrored downward endpoint never exceeds the mirrored upward endpoint,
including when both endpoints are saturated. -/
theorem stage5_extracted_endpoints_ordered
    (unitDen : Nat) (hunit : 0 < unitDen)
    (steps : Nat) (hsteps : 0 < steps)
    (den : Nat) (hden : 0 < den) (num : Int) :
    roundDownScaled unitDen steps num den ≤
      roundUpScaled unitDen steps num den := by
  have _ := hsteps
  unfold roundDownScaled roundUpScaled
  exact clampScaled_mono steps
    (floor_scaled_le_ceil_scaled unitDen hunit den hden num)

end Stage5EndpointOrder
end IntvalpyKernel
