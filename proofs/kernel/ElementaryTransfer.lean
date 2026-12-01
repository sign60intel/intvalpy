import kernel.KernelMathlib
import kernel.OutwardRounding

/-!
Stage 4 theorem: transfer explicit rational function bounds through the Stage 3
directed rounding model.

Mathlib proves the sign-reduction identities for `sin` and `cos` here. Remainder
bounds for `exp`, `log`, `sin` and `cos`, and the dyadic reduction equality for
`log`, remain explicit hypotheses rather than machine-checked analytic proofs.
This narrows the external bound hypothesis without claiming libm conformance.
-/

namespace IntvalpyKernel

namespace Elementary

open RoundingFormat

/-- Any real value with explicit rational bounds is enclosed after directed
rounding, provided both rational bounds lie in the finite format range. -/
theorem rational_bound_outward (format : RoundingFormat) (exact : ℝ)
    (lower upper : ℚ)
    (lower_in_range : inRange format lower)
    (upper_in_range : inRange format upper)
    (bounds : (lower : ℝ) ≤ exact ∧ exact ≤ (upper : ℝ)) :
    ((roundDown format lower : ℚ) : ℝ) ≤ exact ∧
      exact ≤ ((roundUp format upper : ℚ) : ℝ) := by
  constructor
  · have rounded_le : roundDown format lower ≤ lower :=
      roundDown_le format lower_in_range
    have casted : ((roundDown format lower : ℚ) : ℝ) ≤ (lower : ℝ) := by
      exact_mod_cast rounded_le
    exact casted.trans bounds.1
  · have upper_le_rounded : upper ≤ roundUp format upper :=
      le_roundUp format upper_in_range
    have casted : (upper : ℝ) ≤ ((roundUp format upper : ℚ) : ℝ) := by
      exact_mod_cast upper_le_rounded
    exact bounds.2.trans casted

/-- Conditional outward enclosure for `exp` from explicit rational series
bounds. -/
theorem exp_bound_outward (format : RoundingFormat) (argument : ℚ)
    (lower upper : ℚ)
    (lower_in_range : inRange format lower)
    (upper_in_range : inRange format upper)
    (bounds : (lower : ℝ) ≤ Real.exp (argument : ℝ) ∧
      Real.exp (argument : ℝ) ≤ (upper : ℝ)) :
    ((roundDown format lower : ℚ) : ℝ) ≤ Real.exp (argument : ℝ) ∧
      Real.exp (argument : ℝ) ≤ ((roundUp format upper : ℚ) : ℝ) :=
  rational_bound_outward format (Real.exp (argument : ℝ)) lower upper
    lower_in_range upper_in_range bounds

/-- Conditional outward enclosure for `log` from explicit rational bounds. -/
theorem log_bound_outward (format : RoundingFormat) (argument : ℚ)
    (lower upper : ℚ)
    (lower_in_range : inRange format lower)
    (upper_in_range : inRange format upper)
    (bounds : (lower : ℝ) ≤ Real.log (argument : ℝ) ∧
      Real.log (argument : ℝ) ≤ (upper : ℝ)) :
    ((roundDown format lower : ℚ) : ℝ) ≤ Real.log (argument : ℝ) ∧
      Real.log (argument : ℝ) ≤ ((roundUp format upper : ℚ) : ℝ) :=
  rational_bound_outward format (Real.log (argument : ℝ)) lower upper
    lower_in_range upper_in_range bounds

/-- Outward enclosure for `sin` at a nonnegative argument using explicit
rational bounds for the magnitude. -/
theorem sin_nonnegative_bound_outward (format : RoundingFormat) (argument : ℚ)
    (lower upper : ℚ)
    (lower_in_range : inRange format lower)
    (upper_in_range : inRange format upper)
    (bounds : (lower : ℝ) ≤ Real.sin (argument : ℝ) ∧
      Real.sin (argument : ℝ) ≤ (upper : ℝ)) :
    ((roundDown format lower : ℚ) : ℝ) ≤ Real.sin (argument : ℝ) ∧
      Real.sin (argument : ℝ) ≤ ((roundUp format upper : ℚ) : ℝ) :=
  rational_bound_outward format (Real.sin (argument : ℝ)) lower upper
    lower_in_range upper_in_range bounds

/-- Sign reduction for negative `sin` arguments: the magnitude bounds are
flipped by the Mathlib identity `sin (-x) = -sin x`. -/
theorem sin_negative_magnitude_outward (format : RoundingFormat) (argument : ℚ)
    (lower upper : ℚ)
    (magnitude_bounds : (lower : ℝ) ≤ Real.sin ((-argument : ℚ) : ℝ) ∧
      Real.sin ((-argument : ℚ) : ℝ) ≤ (upper : ℝ))
    (lower_in_range : inRange format (-upper))
    (upper_in_range : inRange format (-lower)) :
    ((roundDown format (-upper) : ℚ) : ℝ) ≤ Real.sin (argument : ℝ) ∧
      Real.sin (argument : ℝ) ≤ ((roundUp format (-lower) : ℚ) : ℝ) := by
  have cast_negated_argument : ((-argument : ℚ) : ℝ) = -(argument : ℝ) := by
    norm_num
  have sine_negated : Real.sin ((-argument : ℚ) : ℝ) = -Real.sin (argument : ℝ) := by
    rw [cast_negated_argument, Real.sin_neg]
  have sine_identity : Real.sin (argument : ℝ) =
      -Real.sin ((-argument : ℚ) : ℝ) := by
    rw [sine_negated]
    ring
  have cast_negated_lower : ((-lower : ℚ) : ℝ) = -(lower : ℝ) := by norm_num
  have cast_negated_upper : ((-upper : ℚ) : ℝ) = -(upper : ℝ) := by norm_num
  have bounds : ((-upper : ℚ) : ℝ) ≤ Real.sin (argument : ℝ) ∧
      Real.sin (argument : ℝ) ≤ ((-lower : ℚ) : ℝ) := by
    constructor
    · rw [cast_negated_upper, sine_identity]
      linarith [magnitude_bounds.2]
    · rw [cast_negated_lower, sine_identity]
      linarith [magnitude_bounds.1]
  exact rational_bound_outward format (Real.sin (argument : ℝ)) (-upper) (-lower)
    lower_in_range upper_in_range bounds

/-- Even-function reduction for `cos`: Mathlib proves `cos (-x) = cos x`. -/
theorem cos_even_magnitude_outward (format : RoundingFormat) (argument : ℚ)
    (lower upper : ℚ)
    (magnitude_bounds : (lower : ℝ) ≤ Real.cos ((-argument : ℚ) : ℝ) ∧
      Real.cos ((-argument : ℚ) : ℝ) ≤ (upper : ℝ))
    (lower_in_range : inRange format lower)
    (upper_in_range : inRange format upper) :
    ((roundDown format lower : ℚ) : ℝ) ≤ Real.cos (argument : ℝ) ∧
      Real.cos (argument : ℝ) ≤ ((roundUp format upper : ℚ) : ℝ) := by
  have cast_negated_argument : ((-argument : ℚ) : ℝ) = -(argument : ℝ) := by
    norm_num
  have cosine_identity : Real.cos (argument : ℝ) =
      Real.cos ((-argument : ℚ) : ℝ) := by
    rw [cast_negated_argument, Real.cos_neg]
  have bounds : (lower : ℝ) ≤ Real.cos (argument : ℝ) ∧
      Real.cos (argument : ℝ) ≤ (upper : ℝ) := by
    rw [cosine_identity]
    exact magnitude_bounds
  exact rational_bound_outward format (Real.cos (argument : ℝ)) lower upper
    lower_in_range upper_in_range bounds

/-- Affine reduction used by dyadic `log`: an explicit equality plus component
rational enclosures is transported to a single outward enclosure. -/
theorem shifted_bound_outward (format : RoundingFormat) (exact shift reduced : ℝ)
    (shift_lower shift_upper reduced_lower reduced_upper : ℚ)
    (reduction : exact = shift + reduced)
    (shift_bounds : (shift_lower : ℝ) ≤ shift ∧ shift ≤ (shift_upper : ℝ))
    (reduced_bounds : (reduced_lower : ℝ) ≤ reduced ∧
      reduced ≤ (reduced_upper : ℝ))
    (lower_in_range : inRange format (shift_lower + reduced_lower))
    (upper_in_range : inRange format (shift_upper + reduced_upper)) :
    ((roundDown format (shift_lower + reduced_lower) : ℚ) : ℝ) ≤ exact ∧
      exact ≤ ((roundUp format (shift_upper + reduced_upper) : ℚ) : ℝ) := by
  have lower_bound : ((shift_lower + reduced_lower : ℚ) : ℝ) ≤ exact := by
    rw [reduction]
    norm_num
    linarith [shift_bounds.1, reduced_bounds.1]
  have upper_bound : exact ≤ ((shift_upper + reduced_upper : ℚ) : ℝ) := by
    rw [reduction]
    norm_num
    linarith [shift_bounds.2, reduced_bounds.2]
  exact rational_bound_outward format exact (shift_lower + reduced_lower)
    (shift_upper + reduced_upper) lower_in_range upper_in_range
    ⟨lower_bound, upper_bound⟩

end Elementary
end IntvalpyKernel
