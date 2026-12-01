import kernel.KernelMathlib
import kernel.Basic
import kernel.KRMultiplication
import kernel.InclusionMonotonicity

/-!
Stage 7 algebraic core for finite rational polynomial expression DAGs.

The machine-checked statement covers only constants, variables, addition,
subtraction, multiplication and negation over finite rational endpoint pairs.
It proves that evaluating such a DAG on an inner box included in an outer box
preserves the rational interval inclusion relation. No claim is made about
division, powers, transcendental functions, centered-form mean-value identities,
compiled arithmetic, floating-point execution or conformance.
-/

namespace IntvalpyKernel

namespace RationalExpressionCore

open _root_.IntvalpyKernel.Interval

set_option maxHeartbeats 800000

/-- A finite expression DAG restricted to polynomial rational operations. -/
inductive PolynomialDag (n : Nat) where
  | const (value : Interval) : PolynomialDag n
  | var (index : Fin n) : PolynomialDag n
  | plus (left right : PolynomialDag n) : PolynomialDag n
  | minus (left right : PolynomialDag n) : PolynomialDag n
  | times (left right : PolynomialDag n) : PolynomialDag n
  | opposite (operand : PolynomialDag n) : PolynomialDag n

namespace PolynomialDag

/-- Exact rational endpoint evaluation matching the Python polynomial checker. -/
def evaluate {n : Nat} (dag : PolynomialDag n) (box : Fin n → Interval) : Interval :=
  match dag with
  | const value => value
  | var index => box index
  | plus left right =>
      _root_.IntvalpyKernel.Interval.add (evaluate left box) (evaluate right box)
  | minus left right =>
      _root_.IntvalpyKernel.Interval.add
        (evaluate left box) (_root_.IntvalpyKernel.Interval.neg (evaluate right box))
  | times left right =>
      _root_.IntvalpyKernel.Interval.irMul (evaluate left box) (evaluate right box)
  | opposite operand =>
      _root_.IntvalpyKernel.Interval.neg (evaluate operand box)

/-- Every box coordinate is a proper rational interval. -/
def boxProper {n : Nat} (box : Fin n → Interval) : Prop :=
  ∀ index, IsProper (box index)

/-- Every inner coordinate is included in the corresponding outer coordinate. -/
def boxIncluded {n : Nat} (inner outer : Fin n → Interval) : Prop :=
  ∀ index, Included (inner index) (outer index)

/-- Every constant node is a proper rational interval. -/
def constantsProper {n : Nat} : PolynomialDag n → Prop
  | const value => IsProper value
  | var _ => True
  | plus left right => constantsProper left ∧ constantsProper right
  | minus left right => constantsProper left ∧ constantsProper right
  | times left right => constantsProper left ∧ constantsProper right
  | opposite operand => constantsProper operand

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

private lemma included_opposite {inner outer : Interval} (h : Included inner outer) :
    Included (_root_.IntvalpyKernel.Interval.neg inner)
      (_root_.IntvalpyKernel.Interval.neg outer) := by
  rcases inner with ⟨inner_lower, inner_upper⟩
  rcases outer with ⟨outer_lower, outer_upper⟩
  change outer_lower ≤ inner_lower ∧ inner_upper ≤ outer_upper at h
  change -outer_upper ≤ -inner_upper ∧ -inner_lower ≤ -outer_lower
  constructor <;> linarith

private lemma included_plus {inner_left inner_right outer_left outer_right : Interval}
    (left_inclusion : Included inner_left outer_left)
    (right_inclusion : Included inner_right outer_right) :
    Included (_root_.IntvalpyKernel.Interval.add inner_left inner_right)
      (_root_.IntvalpyKernel.Interval.add outer_left outer_right) := by
  rcases inner_left with ⟨inner_left_lower, inner_left_upper⟩
  rcases inner_right with ⟨inner_right_lower, inner_right_upper⟩
  rcases outer_left with ⟨outer_left_lower, outer_left_upper⟩
  rcases outer_right with ⟨outer_right_lower, outer_right_upper⟩
  change outer_left_lower ≤ inner_left_lower ∧ inner_left_upper ≤ outer_left_upper at left_inclusion
  change outer_right_lower ≤ inner_right_lower ∧ inner_right_upper ≤ outer_right_upper at right_inclusion
  change
    outer_left_lower + outer_right_lower ≤
        inner_left_lower + inner_right_lower ∧
      inner_left_upper + inner_right_upper ≤
        outer_left_upper + outer_right_upper
  exact
    ⟨add_le_add left_inclusion.1 right_inclusion.1,
      add_le_add left_inclusion.2 right_inclusion.2⟩

private lemma irMul_eq_krMul_of_proper (left right : Interval)
    (left_proper : IsProper left) (right_proper : IsProper right) :
    irMul left right = krMul left right := by
  ext
  · simp [irMul, krMul_lower_eq_standardLower left_proper right_proper]
  · simp [irMul, krMul_upper_eq_standardUpper left_proper right_proper]

theorem evaluate_proper {n : Nat} (dag : PolynomialDag n)
    (constants_proper : constantsProper dag) {box : Fin n → Interval}
    (box_proper : boxProper box) : IsProper (evaluate dag box) := by
  induction dag with
  | const value =>
      simpa [evaluate, constantsProper] using constants_proper
  | var index =>
      simpa [evaluate] using box_proper index
  | plus left right ih_left ih_right =>
      rcases constants_proper with ⟨left_constants, right_constants⟩
      have left_proper := ih_left left_constants
      have right_proper := ih_right right_constants
      change (evaluate left box).lower ≤ (evaluate left box).upper at left_proper
      change (evaluate right box).lower ≤ (evaluate right box).upper at right_proper
      change
        (evaluate left box).lower + (evaluate right box).lower ≤
          (evaluate left box).upper + (evaluate right box).upper
      exact add_le_add left_proper right_proper
  | minus left right ih_left ih_right =>
      rcases constants_proper with ⟨left_constants, right_constants⟩
      have left_proper := ih_left left_constants
      have right_proper := ih_right right_constants
      change (evaluate left box).lower ≤ (evaluate left box).upper at left_proper
      change (evaluate right box).lower ≤ (evaluate right box).upper at right_proper
      change
        (evaluate left box).lower + -(evaluate right box).upper ≤
          (evaluate left box).upper + -(evaluate right box).lower
      linarith
  | times left right ih_left ih_right =>
      rcases constants_proper with ⟨left_constants, right_constants⟩
      have left_proper := ih_left left_constants
      have right_proper := ih_right right_constants
      change
        standardLower (evaluate left box) (evaluate right box) ≤
          standardUpper (evaluate left box) (evaluate right box)
      exact standardLower_le_standardUpper (evaluate left box) (evaluate right box)
  | opposite operand ih_operand =>
      have operand_proper := ih_operand constants_proper
      change (evaluate operand box).lower ≤ (evaluate operand box).upper at operand_proper
      change -(evaluate operand box).upper ≤ -(evaluate operand box).lower
      linarith

/-- The algebraic core theorem: rational polynomial evaluation preserves
inclusion from an inner box to an enclosing outer box. -/
theorem rational_polynomial_dag_inclusion_core {n : Nat} (dag : PolynomialDag n) :
    constantsProper dag →
    ∀ {inner outer : Fin n → Interval},
      boxProper inner →
      boxProper outer →
      boxIncluded inner outer →
      Included (evaluate dag inner) (evaluate dag outer) := by
  induction dag with
  | const value =>
      intro constants_proper inner outer inner_proper outer_proper box_inclusion
      exact ⟨le_rfl, le_rfl⟩
  | var index =>
      intro constants_proper inner outer inner_proper outer_proper box_inclusion
      simpa [evaluate] using box_inclusion index
  | plus left right ih_left ih_right =>
      intro constants_proper inner outer inner_proper outer_proper box_inclusion
      rcases constants_proper with ⟨left_constants, right_constants⟩
      have left_inclusion :=
        ih_left left_constants inner_proper outer_proper box_inclusion
      have right_inclusion :=
        ih_right right_constants inner_proper outer_proper box_inclusion
      simpa [evaluate] using included_plus left_inclusion right_inclusion
  | minus left right ih_left ih_right =>
      intro constants_proper inner outer inner_proper outer_proper box_inclusion
      rcases constants_proper with ⟨left_constants, right_constants⟩
      have left_inclusion :=
        ih_left left_constants inner_proper outer_proper box_inclusion
      have right_inclusion :=
        ih_right right_constants inner_proper outer_proper box_inclusion
      simpa [evaluate] using included_plus left_inclusion (included_opposite right_inclusion)
  | times left right ih_left ih_right =>
      intro constants_proper inner outer inner_proper outer_proper box_inclusion
      rcases constants_proper with ⟨left_constants, right_constants⟩
      have left_inclusion :=
        ih_left left_constants inner_proper outer_proper box_inclusion
      have right_inclusion :=
        ih_right right_constants inner_proper outer_proper box_inclusion
      have inner_left_proper := evaluate_proper left left_constants inner_proper
      have inner_right_proper := evaluate_proper right right_constants inner_proper
      have outer_left_proper := evaluate_proper left left_constants outer_proper
      have outer_right_proper := evaluate_proper right right_constants outer_proper
      change
        Included
          (irMul (evaluate left inner) (evaluate right inner))
          (irMul (evaluate left outer) (evaluate right outer))
      rw [irMul_eq_krMul_of_proper (evaluate left inner) (evaluate right inner)
            inner_left_proper inner_right_proper,
        irMul_eq_krMul_of_proper (evaluate left outer) (evaluate right outer)
            outer_left_proper outer_right_proper]
      exact
        included_krMul inner_left_proper inner_right_proper outer_left_proper
          outer_right_proper left_inclusion right_inclusion
  | opposite operand ih_operand =>
      intro constants_proper inner outer inner_proper outer_proper box_inclusion
      have operand_inclusion :=
        ih_operand constants_proper inner_proper outer_proper box_inclusion
      simpa [evaluate] using included_opposite operand_inclusion

end PolynomialDag

end RationalExpressionCore

end IntvalpyKernel
