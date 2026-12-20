import kernel.ParameterCorrection
import kernel.FormalAEInnerEstimate

/-!
Book theorem 11.5.2 in the full Kaucher arithmetic: the compression and
expansion of interval parameters preserves AE membership.

`ParameterCorrection` machine-checks the proper case with the properness
hypotheses required by `included_krMul`.  The kernel's
`included_krMul_of_left` (monotonicity of the Kaucher product in its left
argument) is unconditional, so the same chain

`A' x included A x included b included b'`

works for arbitrary (improper) characteristic matrices and right-hand sides.
-/

namespace IntvalpyKernel

namespace ParameterCorrectionGeneral

open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.NeumannRegularity.InitialEstimate (IMatrix IVector)
open _root_.IntvalpyKernel.ParameterCorrection
  (rowProduct AEMember included_sumInterval included_trans)
open _root_.IntvalpyKernel.FormalAEInnerEstimate (included_krMul_of_left)

set_option maxHeartbeats 800000

/-- Theorem 11.5.2, general Kaucher form: shrinking the characteristic matrix
and expanding the characteristic right-hand side preserves AE membership,
without properness assumptions. -/
theorem parameter_correction_full {n : Nat} (matrix corrected : IMatrix n)
    (rhs corrected_rhs : IVector n) (vector : IVector n)
    (matrix_inclusion : ∀ row column,
      Included (corrected row column) (matrix row column))
    (rhs_inclusion : ∀ row, Included (rhs row) (corrected_rhs row))
    (member : AEMember matrix rhs vector) :
    AEMember corrected corrected_rhs vector := by
  intro row
  have hrow : Included (rowProduct corrected vector row)
      (rowProduct matrix vector row) := by
    apply included_sumInterval
    intro column _
    exact included_krMul_of_left (matrix_inclusion row column)
  exact included_trans (included_trans hrow (member row)) (rhs_inclusion row)

end ParameterCorrectionGeneral

end IntvalpyKernel
