import kernel.Basic

/-!
Stage 2 theorem: exact endpoint formulas for the finite rational arithmetic
operations used by the Python trusted base.

This machine-checks the rational endpoint definitions for addition,
subtraction, negation, multiplication, division and the classical proper
interval variants. It does not machine-check compiled Cython arithmetic or
floating-point rounding.
-/

namespace IntvalpyKernel

namespace Interval

theorem add_endpoints (left right : Interval) :
    (add left right).lower = left.lower + right.lower ∧
    (add left right).upper = left.upper + right.upper := by
  constructor <;> rfl

theorem sub_endpoints (left right : Interval) :
    (sub left right).lower = left.lower - right.upper ∧
    (sub left right).upper = left.upper - right.lower := by
  constructor <;> rfl

theorem neg_eq_dual_opp (interval : Interval) :
    neg interval = dual (opp interval) := by
  rfl

theorem sub_eq_add_neg (left right : Interval) :
    sub left right = add left (neg right) := by
  ext <;> simp [sub, add, neg, _root_.sub_eq_add_neg]

theorem krDiv_eq_krMul_reciprocal (left right : Interval) :
    krDiv left right = krMul left (reciprocal right) := by
  rfl

theorem irMul_endpoints (left right : Interval) :
    (irMul left right).lower = standardLower left right ∧
    (irMul left right).upper = standardUpper left right := by
  constructor <;> rfl

theorem irDiv_eq_irMul_reciprocal (left right : Interval) :
    irDiv left right = irMul left (reciprocal right) := by
  rfl

end Interval

end IntvalpyKernel
