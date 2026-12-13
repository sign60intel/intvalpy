import kernel.NeumannInverse

/-!
Book §5.8: the explicit initial estimate for a solution of `A x = b` under a
Neumann contraction `η = ‖I − ΛA‖∞ < 1` (proposition 5.8.1).

For point rational matrices `A`, `Λ` and vectors `b`, `x` with `A x = b`, if
`‖I − ΛA‖∞ < 1` then `‖x‖∞ ≤ ‖Λb‖∞ / (1 − ‖I − ΛA‖∞)`, where `‖·‖∞` is the
Chebyshev vector norm and the row-sum matrix norm of `kernel.NeumannRegularity`.

This file machine-checks proposition 5.8.1 over finite rational data.  The
interval version of proposition 5.8.2 (enclosure of `Ξuni(A, b)` in the box
`[−θ, θ]`), the Krawczyk refinement, and any binary64/compiled execution are
not claimed.
-/

namespace IntvalpyKernel

namespace NeumannRegularity

namespace InitialEstimate

open BigOperators
open _root_.IntvalpyKernel.NeumannRegularity.Inverse
  (sub_one_matVec matVec_matMul matNorm_nonneg)

set_option maxHeartbeats 800000

lemma vecNorm_add_le {n : Nat} (left right : Vector (n + 1)) :
    vecNorm (left + right) ≤ vecNorm left + vecNorm right := by
  have hle : ∀ index : Fin (n + 1),
      |(left + right) index| ≤ vecNorm left + vecNorm right := by
    intro index
    have hleft := le_vecNorm left index
    have hright := le_vecNorm right index
    calc
      |(left + right) index| = |left index + right index| := rfl
      _ ≤ |left index| + |right index| := abs_add_le _ _
      _ ≤ vecNorm left + vecNorm right := add_le_add hleft hright
  unfold vecNorm
  exact Finset.sup'_le _ _ (fun index _ => hle index)

lemma vecNorm_sub_le {n : Nat} (left right : Vector (n + 1)) :
    vecNorm (left - right) ≤ vecNorm left + vecNorm right := by
  have hneg : vecNorm (-right) = vecNorm right := by
    unfold vecNorm
    apply Finset.sup'_congr _ rfl
    intro index _
    rw [Pi.neg_apply, abs_neg]
  have hrewrite : left - right = left + -right := sub_eq_add_neg _ _
  rw [hrewrite]
  calc
    vecNorm (left + -right) ≤ vecNorm left + vecNorm (-right) := vecNorm_add_le _ _
    _ = vecNorm left + vecNorm right := by rw [hneg]

/-- Proposition 5.8.1: the explicit norm estimate under a Neumann
contraction. -/
theorem neumann_initial_estimate {n : Nat} (matrix precondition : Matrix (n + 1))
    (rhs point : Vector (n + 1))
    (solves : matVec matrix point = rhs)
    (contractive : matNorm (sub one (matMul precondition matrix)) < 1) :
    vecNorm point ≤ vecNorm (matVec precondition rhs) /
      (1 - matNorm (sub one (matMul precondition matrix))) := by
  set contraction := sub one (matMul precondition matrix) with hcontraction_def
  have hdecompose : point = matVec precondition rhs + matVec contraction point := by
    have hunfold : matVec contraction point =
        point - matVec (matMul precondition matrix) point :=
      sub_one_matVec (matMul precondition matrix) point
    rw [hunfold, matVec_matMul, solves]
    abel
  have hnorm : vecNorm point ≤ vecNorm (matVec precondition rhs) +
      matNorm contraction * vecNorm point := by
    calc
      vecNorm point = vecNorm (matVec precondition rhs + matVec contraction point) :=
        congrArg vecNorm hdecompose
      _ ≤ vecNorm (matVec precondition rhs) + vecNorm (matVec contraction point) :=
        vecNorm_add_le _ _
      _ ≤ vecNorm (matVec precondition rhs) + matNorm contraction * vecNorm point := by
        have := vecNorm_matVec_le contraction point
        linarith
  have hnonnegative : 0 ≤ matNorm contraction := matNorm_nonneg contraction
  have hcontraction : matNorm contraction < 1 := contractive
  have hpositive : 0 < 1 - matNorm contraction := by linarith
  rw [le_div_iff₀ hpositive]
  linarith

end InitialEstimate

end NeumannRegularity

end IntvalpyKernel
