/-!
Core-only computable mirror exported to C by Stage 5.

This module intentionally imports no Mathlib and no other proof modules. Its
generated C therefore depends only on the standard Lean runtime initializers,
which allows the shared library to be loaded with ordinary `dlopen` semantics.
The refinement proofs relating these definitions to the Stage 3 rounding
specification live in `kernel/Stage5Reference.lean`.
-/

namespace IntvalpyKernel

namespace Stage5Mirror

/-- Floor of `num / den` scaled by the quantum denominator `unitDen`. -/
def floorScaled (num : Int) (unitDen : Nat) (den : Nat) : Int :=
  num * (unitDen : Int) / (den : Int)

/-- Ceiling of `num / den` scaled by the quantum denominator `unitDen`. -/
def ceilScaled (num : Int) (unitDen : Nat) (den : Nat) : Int :=
  -((-(num * (unitDen : Int))) / (den : Int))

/-- Symmetric integer clamp over `[-steps, steps]`. -/
def clampScaled (steps : Nat) (value : Int) : Int :=
  max (-(steps : Int)) (min (steps : Int) value)

/-- Integer mirror of `roundDown`, in units of the quantum `1 / unitDen`. -/
def roundDownScaled (unitDen : Nat) (steps : Nat) (num : Int) (den : Nat) : Int :=
  clampScaled steps (floorScaled num unitDen den)

/-- Integer mirror of `roundUp`, in units of the quantum `1 / unitDen`. -/
def roundUpScaled (unitDen : Nat) (steps : Nat) (num : Int) (den : Nat) : Int :=
  clampScaled steps (ceilScaled num unitDen den)

/-- Exportable downward endpoint. Positive input bit patterns are a caller duty. -/
@[export stage5a_round_down_scaled_i64]
def exportedRoundDownScaled (unitDen steps num den : Int64) : Int64 :=
  Int64.ofInt (roundDownScaled unitDen.toInt.toNat steps.toInt.toNat num.toInt
    den.toInt.toNat)

/-- Exportable upward endpoint. Positive input bit patterns are a caller duty. -/
@[export stage5a_round_up_scaled_i64]
def exportedRoundUpScaled (unitDen steps num den : Int64) : Int64 :=
  Int64.ofInt (roundUpScaled unitDen.toInt.toNat steps.toInt.toNat num.toInt
    den.toInt.toNat)

end Stage5Mirror
end IntvalpyKernel
