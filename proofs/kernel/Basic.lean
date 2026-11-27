import Mathlib

/-!
Finite rational endpoints used by the Stage 1 formal kernel slice.

This file fixes only the representation and the exact endpoint formula used by
the Python trusted base. It does not claim that compiled kernel code or IEEE
rounding is formally verified.
-/

namespace IntvalpyKernel

/-- A finite endpoint pair. Properness is a predicate rather than a field so
that the endpoint formula can be stated for every pair before restricting to
the proper intervals covered by Stage 1. -/
@[ext] structure Interval where
  lower : ℚ
  upper : ℚ
  deriving DecidableEq

namespace Interval

/-- Proper finite interval: the lower endpoint does not exceed the upper one. -/
def IsProper (interval : Interval) : Prop :=
  interval.lower ≤ interval.upper

/-- Kaucher inclusion order: `inner` is contained in `outer`. -/
def Included (inner outer : Interval) : Prop :=
  outer.lower ≤ inner.lower ∧ inner.upper ≤ outer.upper

/-- Positive part of a rational endpoint. -/
def posPart (value : ℚ) : ℚ :=
  max value 0

/-- Negative part of a rational endpoint, as used by the Python endpoint
formula: `max value 0 - value`. -/
def negPart (value : ℚ) : ℚ :=
  max value 0 - value

lemma posPart_eq_ite (value : ℚ) :
    posPart value = if 0 ≤ value then value else 0 := by
  by_cases hypothesis : 0 ≤ value
  · simp [posPart, hypothesis, max_eq_left hypothesis]
  · have negative : value ≤ 0 := le_of_lt (lt_of_not_ge hypothesis)
    simp [posPart, hypothesis, max_eq_right negative]

lemma negPart_eq_ite (value : ℚ) :
    negPart value = if 0 ≤ value then 0 else -value := by
  by_cases hypothesis : 0 ≤ value
  · simp [negPart, hypothesis, max_eq_left hypothesis]
  · have negative : value ≤ 0 := le_of_lt (lt_of_not_ge hypothesis)
    simp [negPart, hypothesis, max_eq_right negative]

/-- Exact rational Kaucher endpoint formula, matching `_kaucher_mul`. -/
def krMul (left right : Interval) : Interval where
  lower :=
    max (posPart left.lower * posPart right.lower)
        (negPart left.upper * negPart right.upper)
      - max (posPart left.upper * negPart right.lower)
        (negPart left.lower * posPart right.upper)
  upper :=
    max (posPart left.upper * posPart right.upper)
        (negPart left.lower * negPart right.lower)
      - max (posPart left.lower * negPart right.upper)
        (negPart left.upper * posPart right.lower)

/-- Classical interval-product lower endpoint: the minimum of the four corner
products. -/
def standardLower (left right : Interval) : ℚ :=
  min (min (left.lower * right.lower) (left.lower * right.upper))
      (min (left.upper * right.lower) (left.upper * right.upper))

/-- Classical interval-product upper endpoint: the maximum of the four corner
products. -/
def standardUpper (left right : Interval) : ℚ :=
  max (max (left.lower * right.lower) (left.lower * right.upper))
      (max (left.upper * right.lower) (left.upper * right.upper))

/-- The exact zero interval `[0, 0]`. -/
def zeroInterval : Interval where
  lower := 0
  upper := 0

/-- Kaucher duality swaps the two endpoints; it does not negate them. -/
def dual (interval : Interval) : Interval where
  lower := interval.upper
  upper := interval.lower

/-- Kaucher opposite negates both endpoints. -/
def opp (interval : Interval) : Interval where
  lower := -interval.lower
  upper := -interval.upper

/-- Kaucher proper projection orders the endpoints without changing them. -/
def pro (interval : Interval) : Interval where
  lower := min interval.lower interval.upper
  upper := max interval.lower interval.upper

end Interval

end IntvalpyKernel
