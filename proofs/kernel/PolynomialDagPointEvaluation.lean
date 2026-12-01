import kernel.KernelMathlib
import kernel.RationalExpressionCore

/-!
Post-Stage 6 algebraic core: exact rational point evaluation of polynomial DAGs.

The machine-checked statement covers finite polynomial DAGs whose constant
intervals are degenerate. Evaluating such a DAG on the degenerate box built from
a rational point returns the degenerate interval whose endpoint is the ordinary
rational scalar evaluation. The Python checker recomputes both evaluations from
proof inputs. No claim is made about non-degenerate constants, division, powers,
transcendental functions, compiled arithmetic, IEEE-754, Cython, libm, fenv or
binary64 conformance.
-/

namespace IntvalpyKernel

namespace PolynomialDagPointEvaluation

open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.RationalExpressionCore
open _root_.IntvalpyKernel.RationalExpressionCore.PolynomialDag

set_option maxHeartbeats 800000

abbrev Box (n : Nat) := Fin n → Interval

/-- The degenerate box whose coordinate endpoints equal the rational point. -/
def pointBox {n : Nat} (point : Fin n → ℚ) : Box n :=
  fun index => ⟨point index, point index⟩

/-- Every constant node has equal rational endpoints. -/
def constantsDegenerate {n : Nat} : PolynomialDag n → Prop
  | const value => value.lower = value.upper
  | var _ => True
  | plus left right => constantsDegenerate left ∧ constantsDegenerate right
  | minus left right => constantsDegenerate left ∧ constantsDegenerate right
  | times left right => constantsDegenerate left ∧ constantsDegenerate right
  | opposite operand => constantsDegenerate operand

/-- Ordinary rational scalar evaluation of a polynomial DAG at a point. -/
def scalarEvaluate {n : Nat} (dag : PolynomialDag n) (point : Fin n → ℚ) : ℚ :=
  match dag with
  | const value => value.lower
  | var index => point index
  | plus left right => scalarEvaluate left point + scalarEvaluate right point
  | minus left right => scalarEvaluate left point - scalarEvaluate right point
  | times left right => scalarEvaluate left point * scalarEvaluate right point
  | opposite operand => -scalarEvaluate operand point

/-- Interval evaluation on a rational point box is exact when all constants are
degenerate. -/
theorem polynomial_dag_point_evaluation_exact {n : Nat}
    (dag : PolynomialDag n) (point : Fin n → ℚ)
    (constants_degenerate : constantsDegenerate dag) :
    evaluate dag (pointBox point) =
      ⟨scalarEvaluate dag point, scalarEvaluate dag point⟩ := by
  induction dag generalizing point with
  | const value =>
      change value.lower = value.upper at constants_degenerate
      ext <;> simp [evaluate, scalarEvaluate, constants_degenerate]
  | var index =>
      ext <;> simp [evaluate, pointBox, scalarEvaluate]
  | plus left right ih_left ih_right =>
      rcases constants_degenerate with ⟨left_degenerate, right_degenerate⟩
      rw [evaluate, scalarEvaluate, ih_left point left_degenerate,
        ih_right point right_degenerate]
      ext <;> simp [add]
  | minus left right ih_left ih_right =>
      rcases constants_degenerate with ⟨left_degenerate, right_degenerate⟩
      rw [evaluate, scalarEvaluate, ih_left point left_degenerate,
        ih_right point right_degenerate]
      ext <;> simp [add, neg, sub_eq_add_neg]
  | times left right ih_left ih_right =>
      rcases constants_degenerate with ⟨left_degenerate, right_degenerate⟩
      rw [evaluate, scalarEvaluate, ih_left point left_degenerate,
        ih_right point right_degenerate]
      ext <;> simp [irMul, standardLower, standardUpper]
  | opposite operand ih =>
      rw [evaluate, scalarEvaluate, ih point constants_degenerate]
      ext <;> simp [neg]

end PolynomialDagPointEvaluation

end IntvalpyKernel
