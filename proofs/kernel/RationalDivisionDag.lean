import kernel.RationalExpressionCore
import kernel.InclusionMonotonicity

/-!
Book §1.4, theorem 1.4.1 (main theorem of interval arithmetic) for rational
functions: the natural interval extension of a rational expression contains
its range over the argument box.

`RationalExpressionCore` machine-checks the polynomial part.  This file
extends the expression DAG with division and machine-checks

`evaluate dag inner included evaluate dag outer`

for an inner box included in an outer box, provided every denominator
evaluation on the outer box is zero-free.  The book's division formula (1.5)
is defined only for a zero-free divisor, so this is the natural statement.

Division nodes, non-proper source boxes, integer powers, transcendental
functions, compiled arithmetic and binary64 execution are not claimed.
-/

namespace IntvalpyKernel

namespace RationalDivisionDag

open _root_.IntvalpyKernel.Interval

set_option maxHeartbeats 800000

/-- A finite expression DAG over polynomial operations and division. -/
inductive DivisionDag (n : Nat) where
  | polynomial (dag : RationalExpressionCore.PolynomialDag n) : DivisionDag n
  | divide (left right : DivisionDag n) : DivisionDag n

namespace DivisionDag

open RationalExpressionCore

/-- Exact rational endpoint evaluation of the division DAG. -/
def evaluate {n : Nat} (dag : DivisionDag n) (box : Fin n → Interval) :
    Interval :=
  match dag with
  | polynomial dag => PolynomialDag.evaluate dag box
  | divide left right =>
      irDiv (evaluate left box) (evaluate right box)

/-- Every constant node is a proper rational interval. -/
def constantsProper {n : Nat} : DivisionDag n → Prop
  | polynomial dag => PolynomialDag.constantsProper dag
  | divide left right => constantsProper left ∧ constantsProper right

/-- Every denominator evaluates to a zero-free interval on the box. -/
def denominatorsZeroFree {n : Nat} : DivisionDag n → (Fin n → Interval) → Prop
  | polynomial _, _ => True
  | divide left right, box =>
      denominatorsZeroFree left box ∧ denominatorsZeroFree right box ∧
        avoidsZero (evaluate right box)

private lemma standardLower_le_standardUpper (left right : Interval) :
    standardLower left right ≤ standardUpper left right := by
  change
    min (min (left.lower * right.lower) (left.lower * right.upper))
        (min (left.upper * right.lower) (left.upper * right.upper)) ≤
      max (max (left.lower * right.lower) (left.lower * right.upper))
        (max (left.upper * right.lower) (left.upper * right.upper))
  exact
    le_trans
      (le_trans (min_le_left _ _) (min_le_left _ _))
      (le_trans (le_max_left _ _) (le_max_left _ _))

private lemma irMul_eq_krMul_of_proper (left right : Interval)
    (left_proper : IsProper left) (right_proper : IsProper right) :
    irMul left right = krMul left right := by
  ext
  · simp [irMul, krMul_lower_eq_standardLower left_proper right_proper]
  · simp [irMul, krMul_upper_eq_standardUpper left_proper right_proper]

private lemma irDiv_eq_krDiv_of_proper (left right : Interval)
    (left_proper : IsProper left) (right_proper : IsProper right)
    (right_zero_free : avoidsZero right) :
    irDiv left right = krDiv left right := by
  unfold irDiv krDiv
  exact irMul_eq_krMul_of_proper left (reciprocal right) left_proper
    (reciprocal_proper right_proper right_zero_free)

/-- Evaluation of the division DAG stays proper on a proper box. -/
theorem evaluate_proper {n : Nat} (dag : DivisionDag n)
    (constants_proper : constantsProper dag) {box : Fin n → Interval}
    (box_proper : PolynomialDag.boxProper box) :
    IsProper (evaluate dag box) := by
  induction dag with
  | polynomial dag =>
      exact PolynomialDag.evaluate_proper dag constants_proper box_proper
  | divide left right inductionLeft inductionRight =>
      rcases constants_proper with ⟨left_constants, right_constants⟩
      have left_proper := inductionLeft left_constants
      have right_proper := inductionRight right_constants
      change IsProper (irMul (evaluate left box) (reciprocal (evaluate right box)))
      exact standardLower_le_standardUpper _ _

/-- The algebraic core theorem: evaluation of a rational division DAG
preserves inclusion from an inner box to an enclosing outer box, provided
denominators are zero-free on the outer box. -/
theorem rational_division_dag_inclusion_core {n : Nat} (dag : DivisionDag n) :
    constantsProper dag →
    ∀ {inner outer : Fin n → Interval},
      PolynomialDag.boxProper inner →
      PolynomialDag.boxProper outer →
      PolynomialDag.boxIncluded inner outer →
      denominatorsZeroFree dag outer →
      Included (evaluate dag inner) (evaluate dag outer) := by
  induction dag with
  | polynomial dag =>
      intro constants_proper inner outer inner_proper outer_proper box_inclusion _
      exact PolynomialDag.rational_polynomial_dag_inclusion_core dag
        constants_proper inner_proper outer_proper box_inclusion
  | divide left right inductionLeft inductionRight =>
      intro constants_proper inner outer inner_proper outer_proper
        box_inclusion zero_free
      rcases constants_proper with ⟨left_constants, right_constants⟩
      rcases zero_free with ⟨left_free, right_free, outer_right_zero_free⟩
      have left_inclusion :=
        inductionLeft left_constants inner_proper outer_proper box_inclusion
          left_free
      have right_inclusion :=
        inductionRight right_constants inner_proper outer_proper box_inclusion
          right_free
      have inner_left_proper :=
        evaluate_proper left left_constants inner_proper
      have inner_right_proper :=
        evaluate_proper right right_constants inner_proper
      have outer_left_proper :=
        evaluate_proper left left_constants outer_proper
      have outer_right_proper :=
        evaluate_proper right right_constants outer_proper
      have inner_right_zero_free : avoidsZero (evaluate right inner) :=
        avoidsZero_included inner_right_proper right_inclusion
          outer_right_zero_free
      change Included
        (irDiv (evaluate left inner) (evaluate right inner))
        (irDiv (evaluate left outer) (evaluate right outer))
      rw [irDiv_eq_krDiv_of_proper (evaluate left inner)
            (evaluate right inner) inner_left_proper inner_right_proper
            inner_right_zero_free,
        irDiv_eq_krDiv_of_proper (evaluate left outer)
            (evaluate right outer) outer_left_proper outer_right_proper
            outer_right_zero_free]
      exact included_krDiv inner_left_proper inner_right_proper
        outer_left_proper outer_right_proper outer_right_zero_free
        left_inclusion right_inclusion

end DivisionDag

end RationalDivisionDag

end IntvalpyKernel
