import kernel.KernelMathlib
import kernel.Basic

/-!
Post-Stage 6 algebraic core: duality laws of the rational Kaucher lattice.

The machine-checked statements are endpoint identities for all rational endpoint
pairs, proper or improper. They prove De Morgan laws under Kaucher dual and
opposite, and that both operations are involutions. No claim is made about
solution sets, optimality, division, powers, transcendental functions, compiled
arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.
-/

namespace IntvalpyKernel

namespace LatticeDuality

open _root_.IntvalpyKernel.Interval

set_option maxHeartbeats 800000

private lemma neg_min_eq_max_neg (x y : ℚ) : -min x y = max (-x) (-y) := by
  by_cases h : x ≤ y
  · rw [min_eq_left h, max_eq_left (neg_le_neg h)]
  · have h' : y ≤ x := le_of_lt (lt_of_not_ge h)
    rw [min_eq_right h', max_eq_right (neg_le_neg h')]

private lemma neg_max_eq_min_neg (x y : ℚ) : -max x y = min (-x) (-y) := by
  by_cases h : x ≤ y
  · rw [max_eq_right h, min_eq_right (neg_le_neg h)]
  · have h' : y ≤ x := le_of_lt (lt_of_not_ge h)
    rw [max_eq_left h', min_eq_left (neg_le_neg h')]

theorem interval_lattice_duality (a b : Interval) :
    dual (meet a b) = join (dual a) (dual b) ∧
      dual (join a b) = meet (dual a) (dual b) ∧
      opp (meet a b) = join (opp a) (opp b) ∧
      opp (join a b) = meet (opp a) (opp b) ∧
      dual (dual a) = a ∧
      opp (opp a) = a := by
  constructor
  · ext <;> simp [meet, join, dual]
  constructor
  · ext <;> simp [meet, join, dual]
  constructor
  · ext <;> simp [meet, join, opp, neg_min_eq_max_neg, neg_max_eq_min_neg]
  constructor
  · ext <;> simp [meet, join, opp, neg_min_eq_max_neg, neg_max_eq_min_neg]
  constructor
  · ext <;> simp [dual]
  · ext <;> simp [opp]

end LatticeDuality

end IntvalpyKernel
