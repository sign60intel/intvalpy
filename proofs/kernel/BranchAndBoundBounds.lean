import kernel.Basic
import kernel.IntervalNormCore
import kernel.ToleranceFunctional

/-!
Book §6.9: the bounds tracking used by the branch-and-bound algorithm of
table 6.6.

The algorithm works with the natural interval extension of

`Φ(x) = Ψ(x) / Θ(x)`,  `Ψ(x) = R - |M - Σ_j x_j y_j|`,  `Θ(x) = Σ_j |x_j|`

over a box `X` and splits the box along an incipient component.  This file
machine-checks the elementary tracking facts the algorithm relies on:

* `Θ(X) = Σ_j mag X_j` is the maximum of `Θ` over `X`, and it is attained at
  the vertex that picks, in each component, the endpoint with the larger
  magnitude (the book's pseudocode for `Θ(X)` and `Arg Θ(X)`);
* for a linear form `Σ_j c_j x_j` the minimum and maximum over `X` are the
  sums of the endpoint extrema, and they are attained at the sign-selected
  vertices (`Arg` tracking for (6.41));
* if `Ψ(x) ≥ 0` at a point `x ∈ X`, then the box lower bound
  `Φ(X) = (R - mag(M - Σ_j X_j y_j)) / Θ(X)` is at most `Φ(x)`.

The branch-and-bound algorithm itself (table 6.6), its finiteness guarantee
of at most `2l` steps, the monotonicity of the leading estimates, and the
exactness of the bound when the argument sets intersect are not claimed.
-/

namespace IntvalpyKernel

namespace BranchAndBoundBounds

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalNormCore (mag)
open _root_.IntvalpyKernel.ToleranceFunctional (pointInterval)

set_option maxHeartbeats 800000

/-- Endpoint of an interval with the larger magnitude (the book's
pseudocode choice for `Arg Θ`). -/
def magEndpoint (interval : Interval) : ℚ :=
  if |interval.lower| ≤ |interval.upper| then interval.upper else interval.lower

/-- Sign-selected vertex minimizing a linear form: lower endpoint for a
nonnegative coefficient, upper endpoint otherwise. -/
def lowerVertex {n : Nat} (box : Fin n → Interval) (coefficient : Fin n → ℚ) :
    Fin n → ℚ :=
  fun index => if 0 ≤ coefficient index then (box index).lower else (box index).upper

/-- Sign-selected vertex maximizing a linear form. -/
def upperVertex {n : Nat} (box : Fin n → Interval) (coefficient : Fin n → ℚ) :
    Fin n → ℚ :=
  fun index => if 0 ≤ coefficient index then (box index).upper else (box index).lower

lemma magEndpoint_member (interval : Interval) (proper : interval.IsProper) :
    interval.lower ≤ magEndpoint interval ∧ magEndpoint interval ≤ interval.upper := by
  have hproper : interval.lower ≤ interval.upper := proper
  unfold magEndpoint
  by_cases hle : |interval.lower| ≤ |interval.upper|
  · rw [ite_eq_left hle]
    exact ⟨hproper, le_rfl⟩
  · rw [ite_eq_right hle]
    exact ⟨le_rfl, hproper⟩

lemma abs_magEndpoint (interval : Interval) (proper : interval.IsProper) :
    |magEndpoint interval| = mag interval := by
  have hproper : interval.lower ≤ interval.upper := proper
  unfold magEndpoint
  by_cases hle : |interval.lower| ≤ |interval.upper|
  · rw [ite_eq_left hle]
    rcases le_or_gt 0 interval.upper with hnonnegative | hnegative
    · rw [mag, max_eq_right hle]
    · have hlower_abs : |interval.lower| = -interval.lower := abs_of_neg (by linarith)
      have hupper_abs : |interval.upper| = -interval.upper := abs_of_neg hnegative
      have hequal : interval.lower = interval.upper := by
        have hcompare := hle
        rw [hlower_abs, hupper_abs] at hcompare
        linarith
      have hmag : mag interval = |interval.upper| := by
        rw [mag, hequal, max_self]
      rw [hmag]
  · rw [ite_eq_right hle]
    have hlt : |interval.upper| < |interval.lower| := lt_of_not_ge hle
    have hmax : mag interval = |interval.lower| := by
      rw [mag]
      exact max_eq_left (le_of_lt hlt)
    rw [hmax]

/-- Any point of an interval is bounded in magnitude by the interval
magnitude. -/
lemma abs_le_mag {interval : Interval} (_proper : interval.IsProper) {value : ℚ}
    (member_low : interval.lower ≤ value) (member_up : value ≤ interval.upper) :
    |value| ≤ mag interval := by
  rcases le_or_gt 0 value with hnonnegative | hnegative
  · rw [abs_of_nonneg hnonnegative]
    calc value ≤ interval.upper := member_up
      _ ≤ |interval.upper| := le_abs_self _
      _ ≤ mag interval := le_max_right _ _
  · rw [abs_of_neg hnegative]
    calc -value ≤ -interval.lower := by linarith
      _ ≤ |interval.lower| := by rw [← abs_neg]; exact le_abs_self _
      _ ≤ mag interval := le_max_left _ _

lemma theta_le {n : Nat} (box : Fin n → Interval)
    (proper : ∀ index, (box index).IsProper) (point : Fin n → ℚ)
    (member : ∀ index, (box index).lower ≤ point index ∧
      point index ≤ (box index).upper) :
    ∑ index, |point index| ≤ ∑ index, mag (box index) :=
  Finset.sum_le_sum (fun index _ =>
    abs_le_mag (proper index) (member index).1 (member index).2)

lemma theta_attained {n : Nat} (box : Fin n → Interval)
    (proper : ∀ index, (box index).IsProper) :
    ∑ index, |magEndpoint (box index)| = ∑ index, mag (box index) :=
  Finset.sum_congr rfl (fun index _ => abs_magEndpoint (box index) (proper index))

lemma mul_bounds (coefficient lower upper value : ℚ)
    (hlow : lower ≤ value) (hup : value ≤ upper) :
    min (coefficient * lower) (coefficient * upper) ≤ coefficient * value ∧
      coefficient * value ≤ max (coefficient * lower) (coefficient * upper) := by
  have horder : lower ≤ upper := le_trans hlow hup
  constructor
  · rcases le_or_gt 0 coefficient with h | h
    · rw [min_eq_left (mul_le_mul_of_nonneg_left horder h)]
      exact mul_le_mul_of_nonneg_left hlow h
    · rw [min_eq_right (mul_le_mul_of_nonpos_left horder (le_of_lt h))]
      exact mul_le_mul_of_nonpos_left hup (le_of_lt h)
  · rcases le_or_gt 0 coefficient with h | h
    · rw [max_eq_right (mul_le_mul_of_nonneg_left horder h)]
      exact mul_le_mul_of_nonneg_left hup h
    · rw [max_eq_left (mul_le_mul_of_nonpos_left horder (le_of_lt h))]
      exact mul_le_mul_of_nonpos_left hlow (le_of_lt h)

/-- Endpointwise interval product of a box with a coefficient vector. -/
def boxDot {n : Nat} (box : Fin n → Interval) (coefficient : Fin n → ℚ) :
    Interval where
  lower := ∑ index, min (coefficient index * (box index).lower)
    (coefficient index * (box index).upper)
  upper := ∑ index, max (coefficient index * (box index).lower)
    (coefficient index * (box index).upper)

lemma boxDot_member {n : Nat} (box : Fin n → Interval)
    (coefficient : Fin n → ℚ) (point : Fin n → ℚ)
    (member : ∀ index, (box index).lower ≤ point index ∧
      point index ≤ (box index).upper) :
    (boxDot box coefficient).lower ≤ ∑ index, coefficient index * point index ∧
      ∑ index, coefficient index * point index ≤ (boxDot box coefficient).upper := by
  constructor
  · show ∑ index, min (coefficient index * (box index).lower)
        (coefficient index * (box index).upper) ≤
      ∑ index, coefficient index * point index
    apply Finset.sum_le_sum
    intro index _
    exact (mul_bounds _ _ _ _ (member index).1 (member index).2).1
  · show ∑ index, coefficient index * point index ≤
      ∑ index, max (coefficient index * (box index).lower)
        (coefficient index * (box index).upper)
    apply Finset.sum_le_sum
    intro index _
    exact (mul_bounds _ _ _ _ (member index).1 (member index).2).2

lemma boxDot_proper {n : Nat} (box : Fin n → Interval)
    (coefficient : Fin n → ℚ) :
    (boxDot box coefficient).IsProper := by
  show (∑ index, min (coefficient index * (box index).lower)
      (coefficient index * (box index).upper)) ≤
    ∑ index, max (coefficient index * (box index).lower)
      (coefficient index * (box index).upper)
  exact Finset.sum_le_sum (fun index _ => min_le_max)

lemma lowerVertex_member {n : Nat} (box : Fin n → Interval)
    (coefficient : Fin n → ℚ) (proper : ∀ index, (box index).IsProper) :
    ∀ index, (box index).lower ≤ lowerVertex box coefficient index ∧
      lowerVertex box coefficient index ≤ (box index).upper := by
  intro index
  unfold lowerVertex
  by_cases h : 0 ≤ coefficient index
  · rw [ite_eq_left h]
    exact ⟨le_rfl, proper index⟩
  · rw [ite_eq_right h]
    exact ⟨proper index, le_rfl⟩

lemma upperVertex_member {n : Nat} (box : Fin n → Interval)
    (coefficient : Fin n → ℚ) (proper : ∀ index, (box index).IsProper) :
    ∀ index, (box index).lower ≤ upperVertex box coefficient index ∧
      upperVertex box coefficient index ≤ (box index).upper := by
  intro index
  unfold upperVertex
  by_cases h : 0 ≤ coefficient index
  · rw [ite_eq_left h]
    exact ⟨proper index, le_rfl⟩
  · rw [ite_eq_right h]
    exact ⟨le_rfl, proper index⟩

lemma lowerVertex_attains {n : Nat} (box : Fin n → Interval)
    (coefficient : Fin n → ℚ) (proper : ∀ index, (box index).IsProper) :
    ∑ index, coefficient index * lowerVertex box coefficient index =
      ∑ index, min (coefficient index * (box index).lower)
        (coefficient index * (box index).upper) := by
  apply Finset.sum_congr rfl
  intro index _
  unfold lowerVertex
  by_cases h : 0 ≤ coefficient index
  · rw [ite_eq_left h]
    exact (min_eq_left (mul_le_mul_of_nonneg_left (proper index) h)).symm
  · rw [ite_eq_right h]
    exact (min_eq_right (mul_le_mul_of_nonpos_left (proper index)
      (le_of_lt (lt_of_not_ge h)))).symm

lemma upperVertex_attains {n : Nat} (box : Fin n → Interval)
    (coefficient : Fin n → ℚ) (proper : ∀ index, (box index).IsProper) :
    ∑ index, coefficient index * upperVertex box coefficient index =
      ∑ index, max (coefficient index * (box index).lower)
        (coefficient index * (box index).upper) := by
  apply Finset.sum_congr rfl
  intro index _
  unfold upperVertex
  by_cases h : 0 ≤ coefficient index
  · rw [ite_eq_left h]
    exact (max_eq_right (mul_le_mul_of_nonneg_left (proper index) h)).symm
  · rw [ite_eq_right h]
    exact (max_eq_left (mul_le_mul_of_nonpos_left (proper index)
      (le_of_lt (lt_of_not_ge h)))).symm

/-- The box lower bound `Φ(X)` is below `Φ(x)` whenever `Ψ(x) ≥ 0`. -/
theorem phi_lower_bound {n : Nat} (box : Fin n → Interval)
    (coefficient : Fin n → ℚ) (proper : ∀ index, (box index).IsProper)
    (point : Fin n → ℚ)
    (member : ∀ index, (box index).lower ≤ point index ∧
      point index ≤ (box index).upper)
    (constant center : ℚ)
    (nonnegative : 0 ≤ constant - |center - ∑ index, coefficient index * point index|)
    (point_positive : 0 < ∑ index, |point index|)
    (box_positive : 0 < ∑ index, mag (box index)) :
    (constant - mag (sub (pointInterval center) (boxDot box coefficient))) /
        (∑ index, mag (box index)) ≤
      (constant - |center - ∑ index, coefficient index * point index|) /
        (∑ index, |point index|) := by
  have hsub_proper : (sub (pointInterval center) (boxDot box coefficient)).IsProper := by
    have hleft : (pointInterval center).lower ≤ (pointInterval center).upper := le_rfl
    have hright : (boxDot box coefficient).lower ≤ (boxDot box coefficient).upper :=
      boxDot_proper box coefficient
    show (pointInterval center).lower - (boxDot box coefficient).upper ≤
      (pointInterval center).upper - (boxDot box coefficient).lower
    linarith
  have hmagnitude : |center - ∑ index, coefficient index * point index| ≤
      mag (sub (pointInterval center) (boxDot box coefficient)) := by
    have hmember := boxDot_member box coefficient point member
    apply abs_le_mag hsub_proper
    · show (pointInterval center).lower - (boxDot box coefficient).upper ≤
        center - ∑ index, coefficient index * point index
      have hcenter : (pointInterval center).lower = center := rfl
      linarith [hcenter, hmember.2]
    · show center - ∑ index, coefficient index * point index ≤
        (pointInterval center).upper - (boxDot box coefficient).lower
      have hcenter : (pointInterval center).upper = center := rfl
      linarith [hcenter, hmember.1]
  have htheta := theta_le box proper point member
  calc (constant - mag (sub (pointInterval center) (boxDot box coefficient))) /
        (∑ index, mag (box index))
      ≤ (constant - |center - ∑ index, coefficient index * point index|) /
        (∑ index, mag (box index)) := by
        apply div_le_div_of_nonneg_right _ (le_of_lt box_positive)
        linarith
    _ ≤ (constant - |center - ∑ index, coefficient index * point index|) /
        (∑ index, |point index|) := by
        exact div_le_div_of_nonneg_left nonnegative point_positive htheta

end BranchAndBoundBounds

end IntvalpyKernel
