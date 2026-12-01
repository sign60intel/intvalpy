import kernel.KernelMathlib
import kernel.Basic

/-!
Post-Stage 6 algebraic core: associativity of the rational Kaucher lattice.

The machine-checked statements are endpoint identities for all rational endpoint
pairs, proper or improper. They prove that both meet and join are associative,
so parenthesisation does not affect their endpointwise values. No claim is made
about solution sets, optimality, division, powers, transcendental functions,
compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.
-/

namespace IntvalpyKernel

namespace LatticeAssociativity

open _root_.IntvalpyKernel.Interval

set_option maxHeartbeats 800000

theorem interval_lattice_associativity (left middle right : Interval) :
    meet (meet left middle) right = meet left (meet middle right) ∧
      join (join left middle) right = join left (join middle right) := by
  constructor
  · ext
    · simp [meet, max_assoc]
    · simp [meet, min_assoc]
  · ext
    · simp [join, min_assoc]
    · simp [join, max_assoc]

end LatticeAssociativity

end IntvalpyKernel
