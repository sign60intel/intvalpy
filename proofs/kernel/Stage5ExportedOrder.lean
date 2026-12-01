import kernel.KernelMathlib
import kernel.Stage5Reference
import kernel.Stage5EndpointOrder

/-!
Exported-entry-point order for the Stage 5 extracted integer mirror.

`kernel/Stage5Reference.lean` proves that each exported `Int64` entry point is
exactly the proved integer mirror when the format bit patterns are positive,
and `kernel/Stage5EndpointOrder.lean` proves that the two mirror endpoints are
ordered for every positive format and denominator. This module composes those
two facts for the entry points that are actually exported to C.

Scope and non-claims:
  * this is a theorem about the Lean functions whose C code is emitted from
    `kernel/Stage5Mirror.lean`; no compiler, generated C, compiled or loaded
    binary, `cc` flags, `.so`, Cython, LLVM, real `double`, hardware `fenv`,
    libm or IEEE-754 conformance is claimed;
  * callers must supply positive quantum, step count and denominator bit
    patterns; the numerator may be any `Int64` bit pattern;
  * no new executable entry point is exported by this module.
-/

namespace IntvalpyKernel

open Stage5Mirror
open Stage5Reference
open Stage5EndpointOrder

/-- The exported downward endpoint never exceeds the exported upward endpoint
for positive format bit patterns, including saturated out-of-range values. -/
theorem stage5_exported_endpoints_ordered
    (unitDen steps num den : Int64)
    (hunit : 0 < unitDen.toInt) (hsteps : 0 < steps.toInt)
    (hden : 0 < den.toInt) :
    exportedRoundDownScaled unitDen steps num den ≤
      exportedRoundUpScaled unitDen steps num den := by
  rw [Int64.le_iff_toInt_le]
  rw [exported_round_down_scaled_toInt unitDen steps num den
    hunit hsteps hden]
  rw [exported_round_up_scaled_toInt unitDen steps num den
    hunit hsteps hden]
  have hu : 0 < unitDen.toInt.toNat := by
    have hnonneg : 0 ≤ unitDen.toInt := le_of_lt hunit
    omega
  have hs : 0 < steps.toInt.toNat := by
    have hnonneg : 0 ≤ steps.toInt := le_of_lt hsteps
    omega
  have hd : 0 < den.toInt.toNat := by
    have hnonneg : 0 ≤ den.toInt := le_of_lt hden
    omega
  exact stage5_extracted_endpoints_ordered unitDen.toInt.toNat hu
    steps.toInt.toNat hs den.toInt.toNat hd num.toInt

end IntvalpyKernel
