import kernel.Basic
import kernel.IntervalNormCore
import kernel.ToleranceFunctional

/-!
Book §6.6: correction of the tolerance problem.  This slice machine-checks
the algebraic core of the right-hand-side correction and proposition 6.6.1.

* Proposition 6.6.1: for a balanced interval `s = [-K, K]` and a proper
  interval `x` with `rad x ≥ K`, the inner (algebraic) difference
  `x ⊖ s = [x.lower + K, x.upper - K]` is proper and
  `|x ⊖ s| = |x| - |s|`.
* Right-hand-side correction: widening every component of `b` by
  `K * [-1, 1]` adds `K` to every row of the recognizing functional, hence
  `Tol(x, A, b + K e) = K + Tol(x, A, b)`.  Consequently a point with
  `Tol(x, A, b) ≥ -K` solves the widened problem, and the set of maximizers
  of `Tol` is unchanged.

`§6.6` has no position in the fixed 65-position book index, so this claim
carries no book index reference.  The existence and numerical computation of
the maximum `T(A, b)`, the choice of the scaling vector `v` beyond the
identity shift, the matrix-correction procedure with its linear program for
`e_ij`, and any binary64/compiled execution are not claimed.
-/

namespace IntvalpyKernel

namespace ToleranceCorrection

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalNormCore (mag)
open _root_.IntvalpyKernel.ToleranceFunctional

set_option maxHeartbeats 800000

/-- The balanced interval `[-radius, radius]`. -/
def balanced (radius : ℚ) : Interval := ⟨-radius, radius⟩

/-- Inner (algebraic) subtraction of the book, `a ⊖ b = a + opp b`. -/
def innerSub (left right : Interval) : Interval := add left (opp right)

@[simp] lemma mid_balanced (radius : ℚ) : mid (balanced radius) = 0 := by
  show (-radius + radius) / 2 = 0
  ring

@[simp] lemma rad_balanced (radius : ℚ) : rad (balanced radius) = radius := by
  show (radius - -radius) / 2 = radius
  ring

lemma mid_rhs_widen (rhs : Interval) (radius : ℚ) :
    mid (add rhs (balanced radius)) = mid rhs := by
  rw [mid_add, mid_balanced, add_zero]

lemma rad_rhs_widen (rhs : Interval) (radius : ℚ) :
    rad (add rhs (balanced radius)) = rad rhs + radius := by
  rw [rad_add, rad_balanced]

/-- Proposition 6.6.1: the inner difference of a proper interval and a
balanced interval of no larger radius is proper and its magnitude decreases
by the radius. -/
theorem inner_sub_balanced_mag (interval : Interval) (radius : ℚ)
    (_hradius : 0 ≤ radius) (proper : interval.IsProper)
    (hwidth : radius ≤ rad interval) :
    (innerSub interval (balanced radius)).IsProper ∧
      mag (innerSub interval (balanced radius)) = mag interval - radius := by
  have hproper : interval.lower ≤ interval.upper := proper
  have hrad_value : rad interval = (interval.upper - interval.lower) / 2 := rfl
  have hrad_nonnegative : 0 ≤ rad interval := by
    rw [hrad_value]
    linarith
  have hremaining : 0 ≤ rad interval - radius := by linarith
  have hendpoints : innerSub interval (balanced radius) =
      ⟨interval.lower + radius, interval.upper - radius⟩ := by
    show add interval (opp ⟨-radius, radius⟩) = _
    ext
    · simp [add, opp]
    · simp [add, opp, sub_eq_add_neg]
  have hmag_interval : mag interval = |mid interval| + rad interval := by
    have hleft : interval.lower = mid interval - rad interval :=
      lower_eq_mid_sub_rad interval
    have hright : interval.upper = mid interval + rad interval :=
      upper_eq_mid_add_rad interval
    show max |interval.lower| |interval.upper| = |mid interval| + rad interval
    rw [hleft, hright]
    exact max_abs_sub_add _ _ hrad_nonnegative
  have hwidth' : 2 * radius ≤ interval.upper - interval.lower := by
    have := hwidth
    rw [hrad_value] at this
    linarith
  constructor
  · rw [hendpoints]
    show interval.lower + radius ≤ interval.upper - radius
    linarith
  · rw [hendpoints]
    have hleft : interval.lower + radius = mid interval - (rad interval - radius) := by
      rw [lower_eq_mid_sub_rad interval]
      ring
    have hright : interval.upper - radius = mid interval + (rad interval - radius) := by
      rw [upper_eq_mid_add_rad interval]
      ring
    show max |interval.lower + radius| |interval.upper - radius| = mag interval - radius
    rw [hleft, hright, max_abs_sub_add _ _ hremaining, hmag_interval]
    ring

lemma tolRowPoint_rhs_widen {m n : Nat}
    (matrix : Fin (m + 1) → Fin n → Interval) (rhs : Fin (m + 1) → Interval)
    (point : Fin n → ℚ) (radius : ℚ) (row : Fin (m + 1)) :
    tolRowPoint matrix (fun i => add (rhs i) (balanced radius)) point row =
      radius + tolRowPoint matrix rhs point row := by
  unfold tolRowPoint
  rw [rad_rhs_widen, mid_rhs_widen]
  ring

lemma inf'_add_const {ι : Type} (s : Finset ι) (nonempty : s.Nonempty)
    (family : ι → ℚ) (constant : ℚ) :
    s.inf' nonempty (fun index => constant + family index) =
      constant + s.inf' nonempty family := by
  apply le_antisymm
  · obtain ⟨index, member, minimum⟩ := Finset.exists_mem_eq_inf' nonempty family
    calc s.inf' nonempty (fun index => constant + family index)
        ≤ constant + family index := Finset.inf'_le _ member
      _ = constant + s.inf' nonempty family := by rw [minimum]
  · apply Finset.le_inf'
    intro index member
    have := Finset.inf'_le family member
    linarith

/-- Widening the right-hand side by `K * [-1, 1]` adds `K` to `Tol`. -/
theorem tolValue_rhs_widen {m n : Nat}
    (matrix : Fin (m + 1) → Fin n → Interval) (rhs : Fin (m + 1) → Interval)
    (point : Fin n → ℚ) (radius : ℚ) :
    tolValue matrix (fun i => add (rhs i) (balanced radius)) point =
      radius + tolValue matrix rhs point := by
  show Finset.univ.inf' Finset.univ_nonempty
      (fun row => tolRowPoint matrix (fun i => add (rhs i) (balanced radius)) point row) =
    radius + Finset.univ.inf' Finset.univ_nonempty
      (fun row => tolRowPoint matrix rhs point row)
  rw [Finset.inf'_congr Finset.univ_nonempty rfl
    (fun row _ => tolRowPoint_rhs_widen matrix rhs point radius row)]
  exact inf'_add_const _ _ _ _

/-- A point whose recognizing functional is at least `-K` solves the problem
with the right-hand side widened by `K * [-1, 1]`. -/
theorem tolerance_member_widened {m n : Nat}
    (matrix : Fin (m + 1) → Fin n → Interval) (rhs : Fin (m + 1) → Interval)
    (point : Fin n → ℚ) (radius : ℚ)
    (proper_matrix : ∀ i j, (matrix i j).IsProper)
    (hvalue : -radius ≤ tolValue matrix rhs point) :
    toleranceMember matrix (fun i => add (rhs i) (balanced radius)) point := by
  rw [tolerance_membership_iff_value_nonnegative _ _ _ proper_matrix,
    tolValue_rhs_widen]
  linarith

/-- The maximizers of `Tol` are unchanged by the uniform widening. -/
theorem maximizer_widen {m n : Nat}
    (matrix : Fin (m + 1) → Fin n → Interval) (rhs : Fin (m + 1) → Interval)
    (point : Fin n → ℚ) (radius : ℚ)
    (hmax : ∀ candidate, tolValue matrix rhs candidate ≤ tolValue matrix rhs point) :
    ∀ candidate,
      tolValue matrix (fun i => add (rhs i) (balanced radius)) candidate ≤
        tolValue matrix (fun i => add (rhs i) (balanced radius)) point := by
  intro candidate
  rw [tolValue_rhs_widen, tolValue_rhs_widen]
  linarith [hmax candidate]

end ToleranceCorrection

end IntvalpyKernel
