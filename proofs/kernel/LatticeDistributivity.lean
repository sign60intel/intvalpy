import kernel.KernelMathlib
import kernel.Basic

/-!
Post-Stage 6 algebraic core: distributivity of the rational Kaucher lattice.

The machine-checked statements are endpoint identities for all rational endpoint
pairs, proper or improper. They prove that meet distributes over join and join
distributes over meet under endpointwise max/min and min/max. No claim is made
about solution sets, optimality, division, powers, transcendental functions,
compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.
-/

namespace IntvalpyKernel

namespace LatticeDistributivity

open _root_.IntvalpyKernel.Interval

set_option maxHeartbeats 800000

theorem interval_lattice_distributivity (a b c : Interval) :
    meet a (join b c) = join (meet a b) (meet a c) ∧
      join a (meet b c) = meet (join a b) (join a c) := by
  constructor
  · ext
    · simp [meet, join, max_min_distrib_left]
    · simp [meet, join, min_max_distrib_left]
  · ext
    · simp [meet, join, min_max_distrib_left]
    · simp [meet, join, max_min_distrib_left]

end LatticeDistributivity

end IntvalpyKernel
