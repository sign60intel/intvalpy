import kernel.KernelMathlib
import kernel.OutwardRounding
import kernel.Stage5Mirror

/-!
Stage 5 reference kernel slice.

This module proves that the integer mirror defined in `kernel.Stage5Mirror`
agrees with `roundDown`/`roundUp` from `kernel.OutwardRounding`. The two
exported `Int64` entry points are defined in that core-only module so that its
generated C has no Mathlib initializer dependency; their equality with the
proved mirror is established below.

Scope and non-claims:
  * the mirror uses unbounded `Int` arithmetic; the exported wrappers convert
    signed `Int64` bit patterns to `Int` before doing any arithmetic, so no
    fixed-width overflow is present inside the proved computation;
  * callers must supply positive quantum, step count and denominator bit
    patterns; rounding of out-of-range values still saturates, but the outward
    enclosure theorem is only stated for in-range values;
  * this is not compiled IEEE-754, not a verified C/Cython kernel, and not a
    machine-checked implementation of the whole intvalpy library.
-/

namespace IntvalpyKernel

namespace Stage5Reference

open Stage5Mirror

lemma clampScaled_lower (steps : Nat) (value : Int) :
    -(steps : Int) ≤ clampScaled steps value := by
  unfold clampScaled
  exact le_max_left _ _

lemma clampScaled_upper (steps : Nat) (value : Int) :
    clampScaled steps value ≤ (steps : Int) := by
  unfold clampScaled
  exact max_le (by omega) (min_le_left _ _)

/-- The rational rounding format mirrored by this slice. -/
def referenceFormat (unitDen : Nat) (hunit : 0 < unitDen) (steps : Nat)
    (hsteps : 0 < steps) : RoundingFormat :=
  { unit := (1 : ℚ) / unitDen
    steps := steps
    unit_positive := by positivity
    steps_positive := hsteps }

theorem floor_scaled_refines (unitDen : Nat) (hunit : 0 < unitDen)
    (den : Nat) (hden : 0 < den) (num : Int) :
    floorScaled num unitDen den =
      ⌊((num : ℚ) / (den : ℚ)) / ((1 : ℚ) / (unitDen : ℚ))⌋ := by
  have hunitQ : ((unitDen : ℚ) ≠ 0) := by exact_mod_cast (ne_of_gt hunit)
  have hdenQ : ((den : ℚ) ≠ 0) := by exact_mod_cast (ne_of_gt hden)
  have hscaled :
      ((num : ℚ) / (den : ℚ)) / ((1 : ℚ) / (unitDen : ℚ)) =
        ((num * (unitDen : Int) : Int) : ℚ) / (den : ℚ) := by
    field_simp [hunitQ, hdenQ]
    norm_cast
  unfold floorScaled
  rw [hscaled, Rat.floor_intCast_div_natCast]

theorem ceil_scaled_refines (unitDen : Nat) (hunit : 0 < unitDen)
    (den : Nat) (hden : 0 < den) (num : Int) :
    ceilScaled num unitDen den =
      ⌈((num : ℚ) / (den : ℚ)) / ((1 : ℚ) / (unitDen : ℚ))⌉ := by
  have hunitQ : ((unitDen : ℚ) ≠ 0) := by exact_mod_cast (ne_of_gt hunit)
  have hdenQ : ((den : ℚ) ≠ 0) := by exact_mod_cast (ne_of_gt hden)
  have hscaled :
      ((num : ℚ) / (den : ℚ)) / ((1 : ℚ) / (unitDen : ℚ)) =
        ((num * (unitDen : Int) : Int) : ℚ) / (den : ℚ) := by
    field_simp [hunitQ, hdenQ]
    norm_cast
  rw [hscaled]
  unfold ceilScaled
  change -((-(num * (unitDen : Int))) / (den : Int)) =
    -⌊-(((num * (unitDen : Int) : Int) : ℚ) / (den : ℚ))⌋
  rw [show -(((num * (unitDen : Int) : Int) : ℚ) / (den : ℚ)) =
      ((-(num * (unitDen : Int)) : Int) : ℚ) / (den : ℚ) by
        norm_num
        ring]
  rw [Rat.floor_intCast_div_natCast]

theorem clamp_scaled_matches_spec (unitDen : Nat) (hunit : 0 < unitDen)
    (steps : Nat) (hsteps : 0 < steps) (q : Int) :
    ((clampScaled steps q : Int) : ℚ) / (unitDen : ℚ) =
      RoundingFormat.clamp (referenceFormat unitDen hunit steps hsteps)
        ((q : ℚ) / (unitDen : ℚ)) := by
  unfold clampScaled RoundingFormat.clamp
  change ((max (-(steps : Int)) (min (steps : Int) q) : Int) : ℚ) / (unitDen : ℚ) =
    max (-((steps : ℚ) * ((1 : ℚ) / (unitDen : ℚ))))
      (min ((steps : ℚ) * ((1 : ℚ) / (unitDen : ℚ))) ((q : ℚ) / (unitDen : ℚ)))
  have hdenQ : (0 : ℚ) < (unitDen : ℚ) := by exact_mod_cast hunit
  rw [show -((steps : ℚ) * ((1 : ℚ) / (unitDen : ℚ))) =
      (-(steps : ℚ)) / (unitDen : ℚ) by ring]
  rw [show (steps : ℚ) * ((1 : ℚ) / (unitDen : ℚ)) =
      (steps : ℚ) / (unitDen : ℚ) by ring]
  rw [min_div_div_right (le_of_lt hdenQ)]
  rw [max_div_div_right (le_of_lt hdenQ)]
  norm_num

theorem round_down_scaled_refines (unitDen : Nat) (hunit : 0 < unitDen)
    (steps : Nat) (hsteps : 0 < steps) (den : Nat) (hden : 0 < den) (num : Int) :
    ((roundDownScaled unitDen steps num den : Int) : ℚ) / (unitDen : ℚ) =
      RoundingFormat.roundDown (referenceFormat unitDen hunit steps hsteps)
        ((num : ℚ) / (den : ℚ)) := by
  unfold roundDownScaled RoundingFormat.roundDown
  rw [clamp_scaled_matches_spec unitDen hunit steps hsteps
    (floorScaled num unitDen den)]
  rw [floor_scaled_refines unitDen hunit den hden num]
  simp only [referenceFormat]
  congr 1
  ring

theorem round_up_scaled_refines (unitDen : Nat) (hunit : 0 < unitDen)
    (steps : Nat) (hsteps : 0 < steps) (den : Nat) (hden : 0 < den) (num : Int) :
    ((roundUpScaled unitDen steps num den : Int) : ℚ) / (unitDen : ℚ) =
      RoundingFormat.roundUp (referenceFormat unitDen hunit steps hsteps)
        ((num : ℚ) / (den : ℚ)) := by
  unfold roundUpScaled RoundingFormat.roundUp
  rw [clamp_scaled_matches_spec unitDen hunit steps hsteps
    (ceilScaled num unitDen den)]
  rw [ceil_scaled_refines unitDen hunit den hden num]
  simp only [referenceFormat]
  congr 1
  ring

/-- The mirrored downward endpoint stays below an in-range exact value. -/
theorem round_down_scaled_le_value (unitDen : Nat) (hunit : 0 < unitDen)
    (steps : Nat) (hsteps : 0 < steps) (den : Nat) (hden : 0 < den) (num : Int)
    (in_range : RoundingFormat.inRange (referenceFormat unitDen hunit steps hsteps)
      ((num : ℚ) / (den : ℚ))) :
    ((roundDownScaled unitDen steps num den : Int) : ℚ) / (unitDen : ℚ) ≤
      (num : ℚ) / (den : ℚ) := by
  rw [round_down_scaled_refines unitDen hunit steps hsteps den hden num]
  exact RoundingFormat.roundDown_le _ in_range

/-- An in-range exact value stays below the mirrored upward endpoint. -/
theorem value_le_round_up_scaled (unitDen : Nat) (hunit : 0 < unitDen)
    (steps : Nat) (hsteps : 0 < steps) (den : Nat) (hden : 0 < den) (num : Int)
    (in_range : RoundingFormat.inRange (referenceFormat unitDen hunit steps hsteps)
      ((num : ℚ) / (den : ℚ))) :
    (num : ℚ) / (den : ℚ) ≤
      ((roundUpScaled unitDen steps num den : Int) : ℚ) / (unitDen : ℚ) := by
  rw [round_up_scaled_refines unitDen hunit steps hsteps den hden num]
  exact RoundingFormat.le_roundUp _ in_range

/-- The exported downward endpoint is exactly the proved integer mirror. -/
theorem exported_round_down_scaled_toInt (unitDen steps num den : Int64)
    (_hunit : 0 < unitDen.toInt) (hsteps : 0 < steps.toInt)
    (_hden : 0 < den.toInt) :
    (exportedRoundDownScaled unitDen steps num den).toInt =
      roundDownScaled unitDen.toInt.toNat steps.toInt.toNat num.toInt
        den.toInt.toNat := by
  unfold exportedRoundDownScaled
  rw [Int64.toInt_ofInt_of_le]
  · have lower : -(steps.toInt.toNat : Int) ≤ roundDownScaled unitDen.toInt.toNat
        steps.toInt.toNat num.toInt den.toInt.toNat := by
      simpa [roundDownScaled] using clampScaled_lower steps.toInt.toNat
        (floorScaled num.toInt unitDen.toInt.toNat den.toInt.toNat)
    have step_bound : (steps.toInt.toNat : Int) < 2 ^ 63 := by
      rw [Int.toNat_of_nonneg (le_of_lt hsteps)]
      exact steps.toInt_lt
    omega
  · have upper : roundDownScaled unitDen.toInt.toNat steps.toInt.toNat num.toInt
        den.toInt.toNat ≤ (steps.toInt.toNat : Int) := by
      simpa [roundDownScaled] using clampScaled_upper steps.toInt.toNat
        (floorScaled num.toInt unitDen.toInt.toNat den.toInt.toNat)
    have step_bound : (steps.toInt.toNat : Int) < 2 ^ 63 := by
      rw [Int.toNat_of_nonneg (le_of_lt hsteps)]
      exact steps.toInt_lt
    omega

/-- The exported upward endpoint is exactly the proved integer mirror. -/
theorem exported_round_up_scaled_toInt (unitDen steps num den : Int64)
    (_hunit : 0 < unitDen.toInt) (hsteps : 0 < steps.toInt)
    (_hden : 0 < den.toInt) :
    (exportedRoundUpScaled unitDen steps num den).toInt =
      roundUpScaled unitDen.toInt.toNat steps.toInt.toNat num.toInt
        den.toInt.toNat := by
  unfold exportedRoundUpScaled
  rw [Int64.toInt_ofInt_of_le]
  · have lower : -(steps.toInt.toNat : Int) ≤ roundUpScaled unitDen.toInt.toNat
        steps.toInt.toNat num.toInt den.toInt.toNat := by
      simpa [roundUpScaled] using clampScaled_lower steps.toInt.toNat
        (ceilScaled num.toInt unitDen.toInt.toNat den.toInt.toNat)
    have step_bound : (steps.toInt.toNat : Int) < 2 ^ 63 := by
      rw [Int.toNat_of_nonneg (le_of_lt hsteps)]
      exact steps.toInt_lt
    omega
  · have upper : roundUpScaled unitDen.toInt.toNat steps.toInt.toNat num.toInt
        den.toInt.toNat ≤ (steps.toInt.toNat : Int) := by
      simpa [roundUpScaled] using clampScaled_upper steps.toInt.toNat
        (ceilScaled num.toInt unitDen.toInt.toNat den.toInt.toNat)
    have step_bound : (steps.toInt.toNat : Int) < 2 ^ 63 := by
      rw [Int.toNat_of_nonneg (le_of_lt hsteps)]
      exact steps.toInt_lt
    omega

end Stage5Reference
end IntvalpyKernel
