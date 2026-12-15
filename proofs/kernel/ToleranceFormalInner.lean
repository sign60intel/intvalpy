import kernel.FormalAEInnerEstimate
import kernel.AeKaucher
import kernel.KRMultiplication

/-!
Book theorem 11.3.2, linear case: a proper formal solution of `A x = b` is an
inner estimate of the tolerance solution set.

For an interval matrix `A`, an interval right-hand side `b` and a proper
interval vector `x`, if every row of `A x = b` is a formal Kaucher equation,
then every point `p` of `x` satisfies `A p ⊆ b`, i.e. `p` belongs to the
tolerance solution set `Ξtol(A, b)`. The general nonlinear statement of
theorem 11.3.2 and any compiled or binary64 execution are not claimed.
-/

namespace IntvalpyKernel

namespace ToleranceFormalInner

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.ToleranceFunctional (pointInterval)
open _root_.IntvalpyKernel.AeCharacterization
  (VectorMember rowSum rowSum_lower_eq rowSum_upper_eq)

set_option maxHeartbeats 800000

lemma pointInterval_proper (value : ℚ) :
    (pointInterval value).IsProper := le_rfl

lemma krMul_point_proper {left : Interval} (proper : left.IsProper)
    (value : ℚ) :
    krMul left (pointInterval value) = irMul left (pointInterval value) := by
  ext
  · exact krMul_lower_eq_standardLower proper (pointInterval_proper value)
  · exact krMul_upper_eq_standardUpper proper (pointInterval_proper value)

lemma box_proper_of_member {n : Nat} {box : Fin n → Interval}
    {point : Fin n → ℚ} (member : VectorMember box point) (i : Fin n) :
    (box i).IsProper :=
  le_trans (member i).1 (member i).2

lemma rowSum_eq_productAt {n : Nat} (row : Fin n → Interval)
    (proper : ∀ i, (row i).IsProper) (point : Fin n → ℚ) :
    rowSum row point =
      FormalAECore.productAt (fun _ : Fin 1 => row)
        (fun i => pointInterval (point i)) 0 := by
  ext
  · show (∑ column, (irMul (row column) (pointInterval (point column))).lower) =
      ∑ column,
        (krMul (row column) (pointInterval (point column))).lower
    apply Finset.sum_congr rfl
    intro column _
    rw [krMul_point_proper (proper column)]
  · show (∑ column, (irMul (row column) (pointInterval (point column))).upper) =
      ∑ column,
        (krMul (row column) (pointInterval (point column))).upper
    apply Finset.sum_congr rfl
    intro column _
    rw [krMul_point_proper (proper column)]

/-- Theorem 11.3.2 (linear case): a proper formal solution of `A x = b` is
contained in the tolerance solution set. -/
theorem tolerance_formal_inner {m n : Nat}
    (A : Fin m → Fin n → Interval) (b : Fin m → Interval)
    (x : Fin n → Interval) (point : Fin n → ℚ)
    (hA : ∀ i j, (A i j).IsProper)
    (hformal : ∀ row, FormalAECore.rowFormal A x b row)
    (hpoint : VectorMember x point) :
    ∀ row, Included (rowSum (A row) point) (b row) := by
  intro row
  have hxproper : ∀ i, (x i).IsProper := box_proper_of_member hpoint
  have hterm : ∀ column,
      Included
        (krMul (A row column) (pointInterval (point column)))
        (krMul (A row column) (x column)) :=
    fun column =>
      FormalAEInnerEstimate.included_krMul_of_right
        (FormalAEInnerEstimate.included_pointInterval (hpoint column))
  have hsum : Included
      (FormalAECore.productAt A (fun i => pointInterval (point i)) row)
      (FormalAECore.productAt A x row) := by
    constructor
    · show (∑ column, (krMul (A row column) (x column)).lower) ≤
        ∑ column,
          (krMul (A row column) (pointInterval (point column))).lower
      exact Finset.sum_le_sum (fun column _ => (hterm column).1)
    · show (∑ column,
          (krMul (A row column) (pointInterval (point column))).upper) ≤
        ∑ column, (krMul (A row column) (x column)).upper
      exact Finset.sum_le_sum (fun column _ => (hterm column).2)
  have hformalRow : FormalAECore.productAt A x row = b row := by
    ext
    · exact (hformal row).1
    · exact (hformal row).2
  have hpointSum : rowSum (A row) point =
      FormalAECore.productAt A (fun i => pointInterval (point i)) row :=
    rowSum_eq_productAt (A row) (hA row) point
  rw [hpointSum]
  rw [hformalRow] at hsum
  exact hsum

end ToleranceFormalInner

end IntvalpyKernel
