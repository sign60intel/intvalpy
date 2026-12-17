import kernel.NeumannInitialEstimate
import kernel.InclusionMonotonicity

/-!
Book theorem 11.5.2: "compression and expansion of interval parameters" for
interval linear systems.

The AE solution set of a characteristic system is described by the Kaucher
inclusion `A x ⊆ b`.  This file machine-checks the algebraic monotonicity step
of the theorem: if a box `x` satisfies `A x ⊆ b` and the characteristic data
are corrected so that `A' ⊆ A` entrywise and `b ⊆ b'`, then `A' x ⊆ b'`.

The statement is proved over proper interval endpoints: `A`, `A'`, `x` and `b`,
`b'` are proper intervals, so Kaucher multiplication coincides with the
classical interval product.  The deeper Kaucher case with improper
characteristic matrices, the AE solution-set machinery of chapter 5, the
parameter-distribution predicates (11.19)-(11.20) of theorem 11.5.1 and any
binary64 or compiled execution are not claimed.
-/

namespace IntvalpyKernel

namespace ParameterCorrection

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalNormCore (sumInterval)
open _root_.IntvalpyKernel.NeumannRegularity.InitialEstimate (IMatrix IVector)

set_option maxHeartbeats 800000

/-- One row of the Kaucher matrix-vector product. -/
def rowProduct {n : Nat} (matrix : IMatrix n) (vector : IVector n)
    (row : Fin (n + 1)) : Interval :=
  sumInterval Finset.univ (fun column => krMul (matrix row column) (vector column))

/-- Membership in the AE solution set in the characteristic form `A x ⊆ b`. -/
def AEMember {n : Nat} (matrix : IMatrix n) (rhs : IVector n)
    (vector : IVector n) : Prop :=
  ∀ row, Included (rowProduct matrix vector row) (rhs row)

lemma included_refl (value : Interval) : Included value value :=
  ⟨le_rfl, le_rfl⟩

lemma included_trans {inner middle outer : Interval}
    (first : Included inner middle) (second : Included middle outer) :
    Included inner outer :=
  ⟨le_trans second.1 first.1, le_trans first.2 second.2⟩

lemma included_sumInterval {ι : Type} [DecidableEq ι] (support : Finset ι)
    {family family' : ι → Interval}
    (inclusion : ∀ index ∈ support, Included (family index) (family' index)) :
    Included (sumInterval support family) (sumInterval support family') := by
  induction support using Finset.induction with
  | empty =>
      show Included (sumInterval ∅ family) (sumInterval ∅ family')
      exact included_refl _
  | insert element rest absent induction =>
      have hstep : ∀ family : ι → Interval,
          sumInterval (insert element rest) family =
            add (family element) (sumInterval rest family) := by
        intro family
        apply Interval.ext
        · show (∑ index ∈ insert element rest, (family index).lower) =
              (family element).lower + ∑ index ∈ rest, (family index).lower
          rw [Finset.sum_insert absent]
        · show (∑ index ∈ insert element rest, (family index).upper) =
              (family element).upper + ∑ index ∈ rest, (family index).upper
          rw [Finset.sum_insert absent]
      rw [hstep, hstep]
      exact included_add
        (inclusion element (Finset.mem_insert_self _ _))
        (induction (fun index member => inclusion index (Finset.mem_insert_of_mem member)))

/-- Theorem 11.5.2, algebraic core: shrinking the characteristic matrix and
expanding the characteristic right-hand side preserves AE membership. -/
theorem parameter_correction {n : Nat} (matrix corrected : IMatrix n)
    (rhs corrected_rhs : IVector n) (vector : IVector n)
    (matrix_proper : ∀ row column, (matrix row column).IsProper)
    (corrected_proper : ∀ row column, (corrected row column).IsProper)
    (vector_proper : ∀ column, (vector column).IsProper)
    (matrix_inclusion : ∀ row column, Included (corrected row column) (matrix row column))
    (rhs_inclusion : ∀ row, Included (rhs row) (corrected_rhs row))
    (member : AEMember matrix rhs vector) :
    AEMember corrected corrected_rhs vector := by
  intro row
  have hrow : Included (rowProduct corrected vector row) (rowProduct matrix vector row) := by
    apply included_sumInterval
    intro column _
    exact included_krMul (corrected_proper row column) (vector_proper column)
      (matrix_proper row column) (vector_proper column)
      (matrix_inclusion row column) (included_refl _)
  exact included_trans (included_trans hrow (member row)) (rhs_inclusion row)

end ParameterCorrection

end IntvalpyKernel
