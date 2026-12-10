import kernel.KernelMathlib
import kernel.Stage5Reference

/-!
WP-5 strict C5 slice: pinned native conformance of the extracted integer kernel.

The Stage 5 reference layer proves that the exported `Int64` entry points agree
with the proved integer mirror. This slice composes those two equalities into
one statement that the Python checker binds to a live native attestation of
the pinned shared library, so the strict claim is about the actually loaded
and executed extracted kernel on the pinned Linux x86_64 toolchain.

This is not a theorem about compiler correctness, real `double` arithmetic,
IEEE-754 rounding modes, hardware `fenv`, libm, Cython, LLVM, overflow or
NaN/Infinity. Those remain non-claims.
-/

namespace IntvalpyKernel

namespace Stage5Reference

/-- Both exported `Int64` endpoints are exactly the proved integer mirror. -/
theorem stage5_pinned_native_endpoints_match_mirror
    (unitDen steps num den : Int64)
    (hunit : 0 < unitDen.toInt) (hsteps : 0 < steps.toInt)
    (hden : 0 < den.toInt) :
    (Stage5Mirror.exportedRoundDownScaled unitDen steps num den).toInt =
        Stage5Mirror.roundDownScaled unitDen.toInt.toNat steps.toInt.toNat num.toInt
          den.toInt.toNat ∧
      (Stage5Mirror.exportedRoundUpScaled unitDen steps num den).toInt =
        Stage5Mirror.roundUpScaled unitDen.toInt.toNat steps.toInt.toNat num.toInt
          den.toInt.toNat :=
  ⟨exported_round_down_scaled_toInt unitDen steps num den hunit hsteps hden,
    exported_round_up_scaled_toInt unitDen steps num den hunit hsteps hden⟩

end Stage5Reference

end IntvalpyKernel
