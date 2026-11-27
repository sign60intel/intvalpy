import kernel.Basic
import kernel.OutwardRounding

/-!
Stage 3 theorem: outward endpoints for finite rational interval operations.

The exact operation result is computed with rational endpoint formulas from
Stage 2. Each endpoint is rounded with the bounded directed rounding model from
`kernel.OutwardRounding`. The enclosure is theorem-supported only when both
exact endpoints lie inside the declared finite range.
-/

namespace IntvalpyKernel

namespace Interval

open RoundingFormat

/-- An interval whose lower endpoint was rounded down and whose upper endpoint
was rounded up encloses the exact interval. -/
def Outward (_format : RoundingFormat) (exact rounded : Interval) : Prop :=
  rounded.lower ≤ exact.lower ∧ exact.upper ≤ rounded.upper

/-- Round both exact endpoints with the bounded directed rounding model. -/
def outwardInterval (format : RoundingFormat) (exact : Interval)
    (_lower_in_range : inRange format exact.lower)
    (_upper_in_range : inRange format exact.upper) : Interval where
  lower := roundDown format exact.lower
  upper := roundUp format exact.upper

/-- Any exact endpoint pair becomes outward after directed rounding, provided
both endpoints are in the declared finite range. -/
theorem outward_operation (format : RoundingFormat)
    (operation : Interval → Interval → Interval) (left right : Interval)
    (lower_in_range : inRange format (operation left right).lower)
    (upper_in_range : inRange format (operation left right).upper) :
    Outward format (operation left right)
      (outwardInterval format (operation left right)
        lower_in_range upper_in_range) := by
  constructor
  · exact (outward_bounds format lower_in_range).1
  · exact (outward_bounds format upper_in_range).2

/-- Outward addition endpoints. -/
theorem outward_add (format : RoundingFormat) (left right : Interval)
    (lower_in_range : inRange format (add left right).lower)
    (upper_in_range : inRange format (add left right).upper) :
    Outward format (add left right)
      (outwardInterval format (add left right) lower_in_range upper_in_range) :=
  outward_operation format add left right lower_in_range upper_in_range

/-- Outward subtraction endpoints. -/
theorem outward_sub (format : RoundingFormat) (left right : Interval)
    (lower_in_range : inRange format (sub left right).lower)
    (upper_in_range : inRange format (sub left right).upper) :
    Outward format (sub left right)
      (outwardInterval format (sub left right) lower_in_range upper_in_range) :=
  outward_operation format sub left right lower_in_range upper_in_range

/-- Outward Kaucher multiplication endpoints. -/
theorem outward_krMul (format : RoundingFormat) (left right : Interval)
    (lower_in_range : inRange format (krMul left right).lower)
    (upper_in_range : inRange format (krMul left right).upper) :
    Outward format (krMul left right)
      (outwardInterval format (krMul left right) lower_in_range upper_in_range) :=
  outward_operation format krMul left right lower_in_range upper_in_range

/-- Outward classical multiplication endpoints. -/
theorem outward_irMul (format : RoundingFormat) (left right : Interval)
    (lower_in_range : inRange format (irMul left right).lower)
    (upper_in_range : inRange format (irMul left right).upper) :
    Outward format (irMul left right)
      (outwardInterval format (irMul left right) lower_in_range upper_in_range) :=
  outward_operation format irMul left right lower_in_range upper_in_range

/-- Outward Kaucher division endpoints. -/
theorem outward_krDiv (format : RoundingFormat) (left right : Interval)
    (lower_in_range : inRange format (krDiv left right).lower)
    (upper_in_range : inRange format (krDiv left right).upper) :
    Outward format (krDiv left right)
      (outwardInterval format (krDiv left right) lower_in_range upper_in_range) :=
  outward_operation format krDiv left right lower_in_range upper_in_range

/-- Outward classical division endpoints. -/
theorem outward_irDiv (format : RoundingFormat) (left right : Interval)
    (lower_in_range : inRange format (irDiv left right).lower)
    (upper_in_range : inRange format (irDiv left right).upper) :
    Outward format (irDiv left right)
      (outwardInterval format (irDiv left right) lower_in_range upper_in_range) :=
  outward_operation format irDiv left right lower_in_range upper_in_range

end Interval
end IntvalpyKernel
