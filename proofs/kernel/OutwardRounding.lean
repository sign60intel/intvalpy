import kernel.KernelMathlib

/-!
Bounded directed rounding for rational endpoints (ADR Stage 3).

This is an explicit finite quantisation model, not the compiled IEEE-754
floating-point kernel. A format fixes a positive quantum and a finite number of
steps; exact values outside the resulting symmetric range are saturated. The
outward enclosure theorem below is conditional on the exact value being inside
that range, so overflow is not silently claimed to be outward.
-/

namespace IntvalpyKernel

/-- A bounded uniform dyadic rounding format with an explicit range policy. -/
structure RoundingFormat where
  unit : ℚ
  steps : ℕ
  unit_positive : 0 < unit
  steps_positive : 0 < steps

namespace RoundingFormat

/-- Largest finite magnitude of the format. -/
def limit (format : RoundingFormat) : ℚ :=
  (format.steps : ℚ) * format.unit

lemma limit_positive (format : RoundingFormat) : 0 < limit format := by
  unfold limit
  exact mul_pos (by exact_mod_cast format.steps_positive) format.unit_positive

lemma neg_limit_le_limit (format : RoundingFormat) : -limit format ≤ limit format := by
  have non_negative : 0 ≤ limit format := le_of_lt (limit_positive format)
  linarith

/-- Exact value belongs to the finite range covered by the outward theorem. -/
def inRange (format : RoundingFormat) (value : ℚ) : Prop :=
  -limit format ≤ value ∧ value ≤ limit format

/-- Saturating clamp used by both directed roundings. -/
def clamp (format : RoundingFormat) (value : ℚ) : ℚ :=
  max (-limit format) (min (limit format) value)

lemma neg_limit_le_clamp (format : RoundingFormat) (value : ℚ) :
    -limit format ≤ clamp format value := by
  unfold clamp
  exact le_max_left _ _

lemma clamp_le_limit (format : RoundingFormat) (value : ℚ) :
    clamp format value ≤ limit format := by
  unfold clamp
  exact max_le (neg_limit_le_limit format) (min_le_left _ _)

lemma clamp_le_of_le (format : RoundingFormat) {value rounded : ℚ}
    (rounded_le_value : rounded ≤ value)
    (lower_le_value : -limit format ≤ value) :
    clamp format rounded ≤ value := by
  unfold clamp
  exact max_le lower_le_value
    (le_trans (min_le_right (limit format) rounded) rounded_le_value)

lemma le_clamp_of_le (format : RoundingFormat) {value rounded : ℚ}
    (value_le_rounded : value ≤ rounded)
    (value_le_upper : value ≤ limit format) :
    value ≤ clamp format rounded := by
  unfold clamp
  exact le_trans (le_min value_le_upper value_le_rounded) (le_max_right _ _)

/-- Round toward minus infinity on the fixed quantum, then saturate. -/
def roundDown (format : RoundingFormat) (value : ℚ) : ℚ :=
  clamp format (((⌊value / format.unit⌋ : ℤ) : ℚ) * format.unit)

/-- Round toward plus infinity on the fixed quantum, then saturate. -/
def roundUp (format : RoundingFormat) (value : ℚ) : ℚ :=
  clamp format (((⌈value / format.unit⌉ : ℤ) : ℚ) * format.unit)

lemma floor_scaled_le (format : RoundingFormat) (value : ℚ) :
    ((⌊value / format.unit⌋ : ℤ) : ℚ) * format.unit ≤ value := by
  have floor_le : ((⌊value / format.unit⌋ : ℤ) : ℚ) ≤ value / format.unit :=
    Int.floor_le (value / format.unit)
  exact (le_div_iff₀ format.unit_positive).mp floor_le

lemma value_le_ceil_scaled (format : RoundingFormat) (value : ℚ) :
    value ≤ ((⌈value / format.unit⌉ : ℤ) : ℚ) * format.unit := by
  have le_ceil : value / format.unit ≤ ((⌈value / format.unit⌉ : ℤ) : ℚ) :=
    Int.le_ceil (value / format.unit)
  exact (div_le_iff₀ format.unit_positive).mp le_ceil

lemma roundDown_le (format : RoundingFormat) {value : ℚ}
    (in_range : inRange format value) :
    roundDown format value ≤ value := by
  exact clamp_le_of_le format (floor_scaled_le format value) in_range.1

lemma le_roundUp (format : RoundingFormat) {value : ℚ}
    (in_range : inRange format value) :
    value ≤ roundUp format value := by
  exact le_clamp_of_le format (value_le_ceil_scaled format value) in_range.2

/-- Directed endpoints enclose an exact in-range rational value. -/
theorem outward_bounds (format : RoundingFormat) {value : ℚ}
    (in_range : inRange format value) :
    roundDown format value ≤ value ∧ value ≤ roundUp format value :=
  ⟨roundDown_le format in_range, le_roundUp format in_range⟩

end RoundingFormat
end IntvalpyKernel
