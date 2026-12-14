import kernel.KernelMathlib
import kernel.Basic

/-!
Post-Stage 6 algebraic core: the additive lattice-ordered group laws of the
rational Kaucher arithmetic.

The machine-checked statements are endpoint identities for all rational
endpoint pairs, proper or improper: addition is commutative, associative, has
`[0, 0]` as identity and the Kaucher opposite as inverse; duality commutes with
addition (book (1.64)); addition distributes over Kaucher meet and join (book
(1.72)-(1.73)); and inclusion is monotone under addition (book §1.7в).

No claim is made about the multiplicative algebra, associativity of Kaucher
multiplication, division, powers, solution sets, optimality, transcendental
functions, compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64
conformance.
-/

namespace IntvalpyKernel

namespace KaucherOrderedGroup

open _root_.IntvalpyKernel.Interval

theorem add_commutative (left right : Interval) :
    add left right = add right left := by
  ext <;> simp [add, add_comm]

theorem add_associative (first second third : Interval) :
    add (add first second) third = add first (add second third) := by
  ext <;> simp [add, add_assoc]

theorem add_zero (interval : Interval) :
    add interval zeroInterval = interval := by
  ext <;> simp [add, zeroInterval]

theorem zero_add (interval : Interval) :
    add zeroInterval interval = interval := by
  ext <;> simp [add, zeroInterval]

theorem add_opp (interval : Interval) :
    add interval (opp interval) = zeroInterval := by
  ext <;> simp [add, opp, zeroInterval]

theorem opp_add (left right : Interval) :
    opp (add left right) = add (opp left) (opp right) := by
  ext <;> simp [add, opp] <;> ring

theorem dual_add (left right : Interval) :
    dual (add left right) = add (dual left) (dual right) := by
  ext <;> simp [add, dual]

theorem add_meet (a b c : Interval) :
    add a (meet b c) = meet (add a b) (add a c) := by
  ext
  · simp [add, meet, add_max]
  · simp [add, meet, add_min]

theorem add_join (a b c : Interval) :
    add a (join b c) = join (add a b) (add a c) := by
  ext
  · simp [add, join, add_min]
  · simp [add, join, add_max]

theorem add_monotone {a a' b b' : Interval}
    (ha : Included a a') (hb : Included b b') :
    Included (add a b) (add a' b') := by
  constructor
  · show a'.lower + b'.lower ≤ a.lower + b.lower
    linarith [ha.1, hb.1]
  · show a.upper + b.upper ≤ a'.upper + b'.upper
    linarith [ha.2, hb.2]

end KaucherOrderedGroup

end IntvalpyKernel
