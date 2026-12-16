import kernel.AbsoluteRegularityCore
import kernel.NeumannInitialEstimate
import kernel.ToleranceFunctional

/-!
Book theorem 12.4.2 (existence of a formal solution for a sufficiently narrow
interval matrix): the algebraic core of inequality (12.57).

For a proper interval matrix `C`, a point `x` of the embedded space
`R^{2n}`, and `Q = mid C`:

* the Kaucher field `sti (C (sti⁻¹ x))` differs from the point field
  `Q x` by at most `2 ‖rad C‖ ‖x‖` in the Chebyshev norm;
* if `Q` and `|Q|` have left inverses `Qinv`, `QabsInv`, then
  `‖x‖ ≤ (‖Qinv‖ + ‖QabsInv‖) ‖Q x‖`;
* hence, when `2 ‖rad C‖ (‖Qinv‖ + ‖QabsInv‖) < 1`, the strict inequality
  `‖C x − Q x‖ < ‖Q x‖` of (12.57) holds for every nonzero `x`.

This is the algebraic persistence part of the proof.  The degree-theoretic
existence conclusion (Poincaré–Bohl, Brouwer) stays outside the claim
boundary, as does the derivation of `Qinv`, `QabsInv` from absolute regularity
of the proper projection.
-/

namespace IntvalpyKernel

namespace NarrowFormalSolution

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.NeumannRegularity
open _root_.IntvalpyKernel.NeumannRegularity.Inverse
open _root_.IntvalpyKernel.NeumannRegularity.InitialEstimate
open _root_.IntvalpyKernel.ToleranceFunctional (mid rad)
open _root_.IntvalpyKernel.AbsoluteRegularityCore
  (endpointMap absMatrix mulVec)

set_option maxHeartbeats 800000

abbrev IMatrix (n : Nat) := Fin (n + 1) → Fin (n + 1) → Interval

lemma abs_posPart_sub_posPart_le (left right : ℚ) :
    |Interval.posPart left - Interval.posPart right| ≤ |left - right| := by
  have h := abs_max_sub_max_le_max left 0 right 0
  simpa [Interval.posPart] using h

lemma negPart_eq_posPart_neg (value : ℚ) : Interval.negPart value = Interval.posPart (-value) := by
  unfold Interval.negPart Interval.posPart
  rcases le_total 0 value with h | h
  · rw [max_eq_left h, max_eq_right (by linarith : -value ≤ 0)]
    ring
  · rw [max_eq_right h, max_eq_left (by linarith : 0 ≤ -value)]
    ring

lemma abs_negPart_sub_negPart_le (left right : ℚ) :
    |Interval.negPart left - Interval.negPart right| ≤ |left - right| := by
  rw [negPart_eq_posPart_neg, negPart_eq_posPart_neg]
  have h := abs_posPart_sub_posPart_le (-left) (-right)
  have hrewrite : -left - -right = -(left - right) := by ring
  rw [hrewrite, abs_neg] at h
  exact h

lemma abs_posPart_le_abs (value : ℚ) : |Interval.posPart value| ≤ |value| := by
  have h := abs_posPart_sub_posPart_le value 0
  simpa [Interval.posPart] using h

lemma abs_negPart_le_abs (value : ℚ) : |Interval.negPart value| ≤ |value| := by
  rw [negPart_eq_posPart_neg]
  simpa using abs_posPart_le_abs (-value)

lemma max_mul_bound (radius left right : ℚ) (hradius : 0 ≤ radius) :
    max (radius * |left|) (radius * |right|) ≤
      radius * max |left| |right| := by
  exact max_le
    (mul_le_mul_of_nonneg_left (le_max_left _ _) hradius)
    (mul_le_mul_of_nonneg_left (le_max_right _ _) hradius)

lemma rad_nonneg {interval : Interval} (proper : interval.IsProper) :
    0 ≤ rad interval := by
  unfold rad
  have h := proper
  change interval.lower ≤ interval.upper at h
  linarith

lemma lower_sub_mid (interval : Interval) :
    interval.lower - mid interval = -rad interval := by
  unfold mid rad
  ring

lemma upper_sub_mid (interval : Interval) :
    interval.upper - mid interval = rad interval := by
  unfold mid rad
  ring

lemma abs_lower_sub_mid {interval : Interval} (proper : interval.IsProper) :
    |interval.lower - mid interval| = rad interval := by
  rw [lower_sub_mid, abs_neg, abs_of_nonneg (rad_nonneg proper)]

lemma abs_upper_sub_mid {interval : Interval} (proper : interval.IsProper) :
    |interval.upper - mid interval| = rad interval := by
  rw [upper_sub_mid, abs_of_nonneg (rad_nonneg proper)]

lemma abs_sub_le_abs_add_abs (left right : ℚ) :
    |left - right| ≤ |left| + |right| := by
  have h := abs_add_le left (-right)
  rwa [abs_neg, ← sub_eq_add_neg] at h


lemma krMul_mid_upper_abs_le (entry point : Interval)
    (proper : entry.IsProper) :
    |(krMul entry point).upper -
        (krMul ⟨mid entry, mid entry⟩ point).upper| ≤
      2 * rad entry * max |point.lower| |point.upper| := by
  have hrad : 0 ≤ rad entry := rad_nonneg proper
  have hlower := abs_posPart_sub_posPart_le entry.lower (mid entry)
  rw [abs_lower_sub_mid proper] at hlower
  have hupper := abs_posPart_sub_posPart_le entry.upper (mid entry)
  rw [abs_upper_sub_mid proper] at hupper
  have hnegLower := abs_negPart_sub_negPart_le entry.lower (mid entry)
  rw [abs_lower_sub_mid proper] at hnegLower
  have hnegUpper := abs_negPart_sub_negPart_le entry.upper (mid entry)
  rw [abs_upper_sub_mid proper] at hnegUpper
  have h1 : |max (Interval.posPart entry.upper * Interval.posPart point.upper)
        (Interval.negPart entry.lower * Interval.negPart point.lower) -
      max (Interval.posPart (mid entry) * Interval.posPart point.upper)
        (Interval.negPart (mid entry) * Interval.negPart point.lower)| ≤
      rad entry * max |point.lower| |point.upper| := by
    refine le_trans (abs_max_sub_max_le_max _ _ _ _) ?_
    refine max_le ?_ ?_
    · rw [← sub_mul, abs_mul]
      exact mul_le_mul hupper (le_trans (abs_posPart_le_abs point.upper) (le_max_right _ _)) (abs_nonneg _)
        (le_trans (abs_nonneg _) hupper)
    · rw [← sub_mul, abs_mul]
      exact mul_le_mul hnegLower (le_trans (abs_negPart_le_abs point.lower) (le_max_left _ _)) (abs_nonneg _)
        (le_trans (abs_nonneg _) hnegLower)
  have h2 : |max (Interval.posPart entry.lower * Interval.negPart point.upper)
        (Interval.negPart entry.upper * Interval.posPart point.lower) -
      max (Interval.posPart (mid entry) * Interval.negPart point.upper)
        (Interval.negPart (mid entry) * Interval.posPart point.lower)| ≤
      rad entry * max |point.lower| |point.upper| := by
    refine le_trans (abs_max_sub_max_le_max _ _ _ _) ?_
    refine max_le ?_ ?_
    · rw [← sub_mul, abs_mul]
      exact mul_le_mul hlower (le_trans (abs_negPart_le_abs point.upper) (le_max_right _ _)) (abs_nonneg _)
        (le_trans (abs_nonneg _) hlower)
    · rw [← sub_mul, abs_mul]
      exact mul_le_mul hnegUpper (le_trans (abs_posPart_le_abs point.lower) (le_max_left _ _)) (abs_nonneg _)
        (le_trans (abs_nonneg _) hnegUpper)
  have hsplit :
      (krMul entry point).upper -
          (krMul ⟨mid entry, mid entry⟩ point).upper =
        (max (Interval.posPart entry.upper * Interval.posPart point.upper)
            (Interval.negPart entry.lower * Interval.negPart point.lower) -
          max (Interval.posPart entry.lower * Interval.negPart point.upper)
            (Interval.negPart entry.upper * Interval.posPart point.lower)) -
        (max (Interval.posPart (mid entry) * Interval.posPart point.upper)
            (Interval.negPart (mid entry) * Interval.negPart point.lower) -
          max (Interval.posPart (mid entry) * Interval.negPart point.upper)
            (Interval.negPart (mid entry) * Interval.posPart point.lower)) := rfl
  rw [hsplit]
  have hcombine :
      (max (Interval.posPart entry.upper * Interval.posPart point.upper)
          (Interval.negPart entry.lower * Interval.negPart point.lower) -
        max (Interval.posPart entry.lower * Interval.negPart point.upper)
          (Interval.negPart entry.upper * Interval.posPart point.lower)) -
      (max (Interval.posPart (mid entry) * Interval.posPart point.upper)
          (Interval.negPart (mid entry) * Interval.negPart point.lower) -
        max (Interval.posPart (mid entry) * Interval.negPart point.upper)
          (Interval.negPart (mid entry) * Interval.posPart point.lower)) =
      (max (Interval.posPart entry.upper * Interval.posPart point.upper)
          (Interval.negPart entry.lower * Interval.negPart point.lower) -
        max (Interval.posPart (mid entry) * Interval.posPart point.upper)
          (Interval.negPart (mid entry) * Interval.negPart point.lower)) -
      (max (Interval.posPart entry.lower * Interval.negPart point.upper)
          (Interval.negPart entry.upper * Interval.posPart point.lower) -
        max (Interval.posPart (mid entry) * Interval.negPart point.upper)
          (Interval.negPart (mid entry) * Interval.posPart point.lower)) := by
    ring
  rw [hcombine]
  calc
    |(max (Interval.posPart entry.upper * Interval.posPart point.upper)
          (Interval.negPart entry.lower * Interval.negPart point.lower) -
        max (Interval.posPart (mid entry) * Interval.posPart point.upper)
          (Interval.negPart (mid entry) * Interval.negPart point.lower)) -
      (max (Interval.posPart entry.lower * Interval.negPart point.upper)
          (Interval.negPart entry.upper * Interval.posPart point.lower) -
        max (Interval.posPart (mid entry) * Interval.negPart point.upper)
          (Interval.negPart (mid entry) * Interval.posPart point.lower))|
        ≤ |max (Interval.posPart entry.upper * Interval.posPart point.upper)
              (Interval.negPart entry.lower * Interval.negPart point.lower) -
            max (Interval.posPart (mid entry) * Interval.posPart point.upper)
              (Interval.negPart (mid entry) * Interval.negPart point.lower)| +
          |max (Interval.posPart entry.lower * Interval.negPart point.upper)
              (Interval.negPart entry.upper * Interval.posPart point.lower) -
            max (Interval.posPart (mid entry) * Interval.negPart point.upper)
              (Interval.negPart (mid entry) * Interval.posPart point.lower)| :=
          abs_sub_le_abs_add_abs _ _
    _ ≤ rad entry * max |point.lower| |point.upper| +
          rad entry * max |point.lower| |point.upper| := add_le_add h1 h2
    _ = 2 * rad entry * max |point.lower| |point.upper| := by ring

lemma krMul_mid_lower_abs_le (entry point : Interval)
    (proper : entry.IsProper) :
    |(krMul entry point).lower -
        (krMul ⟨mid entry, mid entry⟩ point).lower| ≤
      2 * rad entry * max |point.lower| |point.upper| := by
  have hrad : 0 ≤ rad entry := rad_nonneg proper
  have hlower := abs_posPart_sub_posPart_le entry.lower (mid entry)
  rw [abs_lower_sub_mid proper] at hlower
  have hupper := abs_posPart_sub_posPart_le entry.upper (mid entry)
  rw [abs_upper_sub_mid proper] at hupper
  have hnegLower := abs_negPart_sub_negPart_le entry.lower (mid entry)
  rw [abs_lower_sub_mid proper] at hnegLower
  have hnegUpper := abs_negPart_sub_negPart_le entry.upper (mid entry)
  rw [abs_upper_sub_mid proper] at hnegUpper
  have h1 : |max (Interval.posPart entry.lower * Interval.posPart point.lower)
        (Interval.negPart entry.upper * Interval.negPart point.upper) -
      max (Interval.posPart (mid entry) * Interval.posPart point.lower)
        (Interval.negPart (mid entry) * Interval.negPart point.upper)| ≤
      rad entry * max |point.lower| |point.upper| := by
    refine le_trans (abs_max_sub_max_le_max _ _ _ _) ?_
    refine le_trans (max_le_max ?_ ?_) (max_mul_bound _ _ _ hrad)
    · rw [← sub_mul, abs_mul]
      exact mul_le_mul hlower (abs_posPart_le_abs _) (abs_nonneg _)
        (le_trans (abs_nonneg _) hlower)
    · rw [← sub_mul, abs_mul]
      exact mul_le_mul hnegUpper (abs_negPart_le_abs _) (abs_nonneg _)
        (le_trans (abs_nonneg _) hnegUpper)
  have h2 : |max (Interval.posPart entry.upper * Interval.negPart point.lower)
        (Interval.negPart entry.lower * Interval.posPart point.upper) -
      max (Interval.posPart (mid entry) * Interval.negPart point.lower)
        (Interval.negPart (mid entry) * Interval.posPart point.upper)| ≤
      rad entry * max |point.lower| |point.upper| := by
    refine le_trans (abs_max_sub_max_le_max _ _ _ _) ?_
    refine le_trans (max_le_max ?_ ?_) (max_mul_bound _ _ _ hrad)
    · rw [← sub_mul, abs_mul]
      exact mul_le_mul hupper (abs_negPart_le_abs _) (abs_nonneg _)
        (le_trans (abs_nonneg _) hupper)
    · rw [← sub_mul, abs_mul]
      exact mul_le_mul hnegLower (abs_posPart_le_abs _) (abs_nonneg _)
        (le_trans (abs_nonneg _) hnegLower)
  have hsplit :
      (krMul entry point).lower -
          (krMul ⟨mid entry, mid entry⟩ point).lower =
        (max (Interval.posPart entry.lower * Interval.posPart point.lower)
            (Interval.negPart entry.upper * Interval.negPart point.upper) -
          max (Interval.posPart entry.upper * Interval.negPart point.lower)
            (Interval.negPart entry.lower * Interval.posPart point.upper)) -
        (max (Interval.posPart (mid entry) * Interval.posPart point.lower)
            (Interval.negPart (mid entry) * Interval.negPart point.upper) -
          max (Interval.posPart (mid entry) * Interval.negPart point.lower)
            (Interval.negPart (mid entry) * Interval.posPart point.upper)) := rfl
  rw [hsplit]
  have hcombine :
      (max (Interval.posPart entry.lower * Interval.posPart point.lower)
          (Interval.negPart entry.upper * Interval.negPart point.upper) -
        max (Interval.posPart entry.upper * Interval.negPart point.lower)
          (Interval.negPart entry.lower * Interval.posPart point.upper)) -
      (max (Interval.posPart (mid entry) * Interval.posPart point.lower)
          (Interval.negPart (mid entry) * Interval.negPart point.upper) -
        max (Interval.posPart (mid entry) * Interval.negPart point.lower)
          (Interval.negPart (mid entry) * Interval.posPart point.upper)) =
      (max (Interval.posPart entry.lower * Interval.posPart point.lower)
          (Interval.negPart entry.upper * Interval.negPart point.upper) -
        max (Interval.posPart (mid entry) * Interval.posPart point.lower)
          (Interval.negPart (mid entry) * Interval.negPart point.upper)) -
      (max (Interval.posPart entry.upper * Interval.negPart point.lower)
          (Interval.negPart entry.lower * Interval.posPart point.upper) -
        max (Interval.posPart (mid entry) * Interval.negPart point.lower)
          (Interval.negPart (mid entry) * Interval.posPart point.upper)) := by
    ring
  rw [hcombine]
  calc
    |(max (Interval.posPart entry.lower * Interval.posPart point.lower)
          (Interval.negPart entry.upper * Interval.negPart point.upper) -
        max (Interval.posPart (mid entry) * Interval.posPart point.lower)
          (Interval.negPart (mid entry) * Interval.negPart point.upper)) -
      (max (Interval.posPart entry.upper * Interval.negPart point.lower)
          (Interval.negPart entry.lower * Interval.posPart point.upper) -
        max (Interval.posPart (mid entry) * Interval.negPart point.lower)
          (Interval.negPart (mid entry) * Interval.posPart point.upper))|
        ≤ |max (Interval.posPart entry.lower * Interval.posPart point.lower)
              (Interval.negPart entry.upper * Interval.negPart point.upper) -
            max (Interval.posPart (mid entry) * Interval.posPart point.lower)
              (Interval.negPart (mid entry) * Interval.negPart point.upper)| +
          |max (Interval.posPart entry.upper * Interval.negPart point.lower)
              (Interval.negPart entry.lower * Interval.posPart point.upper) -
            max (Interval.posPart (mid entry) * Interval.negPart point.lower)
              (Interval.negPart (mid entry) * Interval.posPart point.upper)| :=
          abs_sub_le_abs_add_abs _ _
    _ ≤ rad entry * max |point.lower| |point.upper| +
          rad entry * max |point.lower| |point.upper| := add_le_add h1 h2
    _ = 2 * rad entry * max |point.lower| |point.upper| := by ring

def midMatrix {n : Nat} (matrix : IMatrix n) : Matrix (n + 1) :=
  fun row column => mid (matrix row column)

def radMatrix {n : Nat} (matrix : IMatrix n) : Matrix (n + 1) :=
  fun row column => rad (matrix row column)

def actionLower {n : Nat} (matrix : IMatrix n)
    (lower upper : Vector (n + 1)) (row : Fin (n + 1)) : ℚ :=
  ∑ column, (krMul (matrix row column) ⟨lower column, upper column⟩).lower

def actionUpper {n : Nat} (matrix : IMatrix n)
    (lower upper : Vector (n + 1)) (row : Fin (n + 1)) : ℚ :=
  ∑ column, (krMul (matrix row column) ⟨lower column, upper column⟩).upper

def pairNorm {n : Nat} (lower upper : Vector (n + 1)) : ℚ :=
  max (vecNorm lower) (vecNorm upper)

lemma pairNorm_nonneg {n : Nat} (lower upper : Vector (n + 1)) :
    0 ≤ pairNorm lower upper :=
  le_trans (vecNorm_nonneg lower) (le_max_left _ _)

lemma le_pairNorm_left {n : Nat} (lower upper : Vector (n + 1))
    (index : Fin (n + 1)) : |lower index| ≤ pairNorm lower upper :=
  le_trans (le_vecNorm lower index) (le_max_left _ _)

lemma le_pairNorm_right {n : Nat} (lower upper : Vector (n + 1))
    (index : Fin (n + 1)) : |upper index| ≤ pairNorm lower upper :=
  le_trans (le_vecNorm upper index) (le_max_right _ _)

lemma action_mid_lower_bound {n : Nat} (matrix : IMatrix n)
    (hmatrix : ∀ row column, (matrix row column).IsProper)
    (lower upper : Vector (n + 1)) (row : Fin (n + 1)) :
    |actionLower matrix lower upper row -
        (endpointMap (midMatrix matrix) lower upper row).1| ≤
      2 * ∑ column, rad (matrix row column) * max |lower column| |upper column| := by
  have hpoint : (endpointMap (midMatrix matrix) lower upper row).1 =
      ∑ column, (krMul ⟨mid (matrix row column), mid (matrix row column)⟩
        ⟨lower column, upper column⟩).lower := by
    show (∑ column, (Interval.posPart (mid (matrix row column)) * lower column -
      Interval.negPart (mid (matrix row column)) * upper column)) = _
    apply Finset.sum_congr rfl
    intro column _
    rw [_root_.IntvalpyKernel.AbsoluteRegularityCore.krMul_left_point_lower]
  rw [hpoint]
  have hdiff : actionLower matrix lower upper row -
      ∑ column, (krMul ⟨mid (matrix row column), mid (matrix row column)⟩
        ⟨lower column, upper column⟩).lower =
      ∑ column, ((krMul (matrix row column) ⟨lower column, upper column⟩).lower -
        (krMul ⟨mid (matrix row column), mid (matrix row column)⟩
          ⟨lower column, upper column⟩).lower) := by
    rw [actionLower, Finset.sum_sub_distrib]
  rw [hdiff]
  calc
    |∑ column, ((krMul (matrix row column) ⟨lower column, upper column⟩).lower -
        (krMul ⟨mid (matrix row column), mid (matrix row column)⟩
          ⟨lower column, upper column⟩).lower)|
        ≤ ∑ column, |(krMul (matrix row column) ⟨lower column, upper column⟩).lower -
            (krMul ⟨mid (matrix row column), mid (matrix row column)⟩
              ⟨lower column, upper column⟩).lower| :=
          Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ column, 2 * rad (matrix row column) *
          max |lower column| |upper column| :=
        Finset.sum_le_sum (fun column _ =>
          krMul_mid_lower_abs_le _ _ (hmatrix row column))
    _ = 2 * ∑ column, rad (matrix row column) *
          max |lower column| |upper column| := by
        rw [Finset.mul_sum]
        apply Finset.sum_congr rfl
        intro column _
        ring

lemma action_mid_upper_bound {n : Nat} (matrix : IMatrix n)
    (hmatrix : ∀ row column, (matrix row column).IsProper)
    (lower upper : Vector (n + 1)) (row : Fin (n + 1)) :
    |actionUpper matrix lower upper row -
        (endpointMap (midMatrix matrix) lower upper row).2| ≤
      2 * ∑ column, rad (matrix row column) * max |lower column| |upper column| := by
  have hpoint : (endpointMap (midMatrix matrix) lower upper row).2 =
      ∑ column, (krMul ⟨mid (matrix row column), mid (matrix row column)⟩
        ⟨lower column, upper column⟩).upper := by
    show (∑ column, (-(Interval.negPart (mid (matrix row column))) * lower column +
      Interval.posPart (mid (matrix row column)) * upper column)) = _
    apply Finset.sum_congr rfl
    intro column _
    rw [_root_.IntvalpyKernel.AbsoluteRegularityCore.krMul_left_point_upper]
    ring
  rw [hpoint]
  have hdiff : actionUpper matrix lower upper row -
      ∑ column, (krMul ⟨mid (matrix row column), mid (matrix row column)⟩
        ⟨lower column, upper column⟩).upper =
      ∑ column, ((krMul (matrix row column) ⟨lower column, upper column⟩).upper -
        (krMul ⟨mid (matrix row column), mid (matrix row column)⟩
          ⟨lower column, upper column⟩).upper) := by
    rw [actionUpper, Finset.sum_sub_distrib]
  rw [hdiff]
  calc
    |∑ column, ((krMul (matrix row column) ⟨lower column, upper column⟩).upper -
        (krMul ⟨mid (matrix row column), mid (matrix row column)⟩
          ⟨lower column, upper column⟩).upper)|
        ≤ ∑ column, |(krMul (matrix row column) ⟨lower column, upper column⟩).upper -
            (krMul ⟨mid (matrix row column), mid (matrix row column)⟩
              ⟨lower column, upper column⟩).upper| :=
          Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ column, 2 * rad (matrix row column) *
          max |lower column| |upper column| :=
        Finset.sum_le_sum (fun column _ =>
          krMul_mid_upper_abs_le _ _ (hmatrix row column))
    _ = 2 * ∑ column, rad (matrix row column) *
          max |lower column| |upper column| := by
        rw [Finset.mul_sum]
        apply Finset.sum_congr rfl
        intro column _
        ring

lemma row_rad_bound {n : Nat} (matrix : IMatrix n)
    (hmatrix : ∀ row column, (matrix row column).IsProper)
    (lower upper : Vector (n + 1)) (row : Fin (n + 1)) :
    (∑ column, rad (matrix row column) * max |lower column| |upper column|) ≤
      matNorm (radMatrix matrix) * pairNorm lower upper := by
  calc
    ∑ column, rad (matrix row column) * max |lower column| |upper column|
        ≤ ∑ column, rad (matrix row column) * pairNorm lower upper :=
          Finset.sum_le_sum (fun column _ =>
            mul_le_mul_of_nonneg_left
              (max_le (le_pairNorm_left _ _ _) (le_pairNorm_right _ _ _))
              (rad_nonneg (hmatrix row column)))
    _ = (∑ column, rad (matrix row column)) * pairNorm lower upper := by
        rw [Finset.sum_mul]
    _ = rowSum (radMatrix matrix) row * pairNorm lower upper := by
        have hrow : rowSum (radMatrix matrix) row =
            ∑ column, rad (matrix row column) := by
          rw [rowSum]
          apply Finset.sum_congr rfl
          intro column _
          show |rad (matrix row column)| = rad (matrix row column)
          rw [abs_of_nonneg (rad_nonneg (hmatrix row column))]
        rw [hrow]
    _ ≤ matNorm (radMatrix matrix) * pairNorm lower upper :=
        mul_le_mul_of_nonneg_right (le_rowSum _ _) (pairNorm_nonneg _ _)

lemma pairNorm_action_sub_le {n : Nat} (matrix : IMatrix n)
    (hmatrix : ∀ row column, (matrix row column).IsProper)
    (lower upper : Vector (n + 1)) :
    pairNorm
      (fun row => actionLower matrix lower upper row -
        (endpointMap (midMatrix matrix) lower upper row).1)
      (fun row => actionUpper matrix lower upper row -
        (endpointMap (midMatrix matrix) lower upper row).2) ≤
      2 * matNorm (radMatrix matrix) * pairNorm lower upper := by
  have hlower : ∀ row, |actionLower matrix lower upper row -
      (endpointMap (midMatrix matrix) lower upper row).1| ≤
      2 * matNorm (radMatrix matrix) * pairNorm lower upper := by
    intro row
    calc
      |actionLower matrix lower upper row -
          (endpointMap (midMatrix matrix) lower upper row).1|
          ≤ 2 * ∑ column, rad (matrix row column) *
              max |lower column| |upper column| :=
            action_mid_lower_bound matrix hmatrix lower upper row
      _ ≤ 2 * (matNorm (radMatrix matrix) * pairNorm lower upper) :=
          mul_le_mul_of_nonneg_left (row_rad_bound matrix hmatrix lower upper row)
            (by norm_num)
      _ = 2 * matNorm (radMatrix matrix) * pairNorm lower upper := by ring
  have hupper : ∀ row, |actionUpper matrix lower upper row -
      (endpointMap (midMatrix matrix) lower upper row).2| ≤
      2 * matNorm (radMatrix matrix) * pairNorm lower upper := by
    intro row
    calc
      |actionUpper matrix lower upper row -
          (endpointMap (midMatrix matrix) lower upper row).2|
          ≤ 2 * ∑ column, rad (matrix row column) *
              max |lower column| |upper column| :=
            action_mid_upper_bound matrix hmatrix lower upper row
      _ ≤ 2 * (matNorm (radMatrix matrix) * pairNorm lower upper) :=
          mul_le_mul_of_nonneg_left (row_rad_bound matrix hmatrix lower upper row)
            (by norm_num)
      _ = 2 * matNorm (radMatrix matrix) * pairNorm lower upper := by ring
  apply max_le
  · unfold vecNorm
    exact Finset.sup'_le _ _ (fun row _ => hlower row)
  · unfold vecNorm
    exact Finset.sup'_le _ _ (fun row _ => hupper row)

lemma vecNorm_eq_zero_iff {n : Nat} (vector : Vector (n + 1)) :
    vecNorm vector = 0 ↔ vector = 0 := by
  constructor
  · intro hzero
    funext index
    have hle := le_vecNorm vector index
    rw [hzero] at hle
    have : |vector index| = 0 := le_antisymm hle (abs_nonneg _)
    exact abs_eq_zero.mp this
  · intro hzero
    subst hzero
    unfold vecNorm
    simp

lemma pairNorm_le_inverse_bound {n : Nat} (point : Matrix (n + 1))
    (pointInverse absInverse : Matrix (n + 1))
    (left_inverse : matMul pointInverse point = one)
    (abs_left_inverse : matMul absInverse (absMatrix point) = one)
    (lower upper : Vector (n + 1)) :
    pairNorm lower upper ≤
      (matNorm pointInverse + matNorm absInverse) *
        pairNorm (fun index => (endpointMap point lower upper index).1)
          (fun index => (endpointMap point lower upper index).2) := by
  set y1 : Vector (n + 1) :=
    fun index => (endpointMap point lower upper index).1 with hy1
  set y2 : Vector (n + 1) :=
    fun index => (endpointMap point lower upper index).2 with hy2
  set total := pairNorm y1 y2 with htotal
  have htotalNonneg : 0 ≤ total := pairNorm_nonneg y1 y2
  have hpointSum : matVec point (lower + upper) = y1 + y2 := by
    funext index
    exact _root_.IntvalpyKernel.AbsoluteRegularityCore.mulVec_add_eq_endpointMap_sum
      point lower upper index
  have hpointDiff : matVec (absMatrix point) (lower - upper) = y1 - y2 := by
    funext index
    exact _root_.IntvalpyKernel.AbsoluteRegularityCore.mulVec_sub_eq_endpointMap_diff
      point lower upper index
  have hsum : lower + upper = matVec pointInverse (y1 + y2) := by
    calc
      lower + upper = matVec (one : Matrix (n + 1)) (lower + upper) :=
        (matVec_one _).symm
      _ = matVec (matMul pointInverse point) (lower + upper) := by rw [left_inverse]
      _ = matVec pointInverse (matVec point (lower + upper)) :=
        matVec_matMul _ _ _
      _ = matVec pointInverse (y1 + y2) := by rw [hpointSum]
  have hdiff : lower - upper = matVec absInverse (y1 - y2) := by
    calc
      lower - upper = matVec (one : Matrix (n + 1)) (lower - upper) :=
        (matVec_one _).symm
      _ = matVec (matMul absInverse (absMatrix point)) (lower - upper) := by
        rw [abs_left_inverse]
      _ = matVec absInverse (matVec (absMatrix point) (lower - upper)) :=
        matVec_matMul _ _ _
      _ = matVec absInverse (y1 - y2) := by rw [hpointDiff]
  have hsumNorm : vecNorm (lower + upper) ≤ 2 * matNorm pointInverse * total := by
    have hpair : vecNorm (y1 + y2) ≤ 2 * total := by
      calc
        vecNorm (y1 + y2) ≤ vecNorm y1 + vecNorm y2 := vecNorm_add_le _ _
        _ ≤ total + total :=
          add_le_add (le_max_left _ _) (le_max_right _ _)
        _ = 2 * total := by ring
    calc
      vecNorm (lower + upper) = vecNorm (matVec pointInverse (y1 + y2)) := by rw [hsum]
      _ ≤ matNorm pointInverse * vecNorm (y1 + y2) :=
        vecNorm_matVec_le _ _
      _ ≤ matNorm pointInverse * (2 * total) :=
        mul_le_mul_of_nonneg_left hpair (matNorm_nonneg _)
      _ = 2 * matNorm pointInverse * total := by ring
  have hdiffNorm : vecNorm (lower - upper) ≤ 2 * matNorm absInverse * total := by
    have hpair : vecNorm (y1 - y2) ≤ 2 * total := by
      calc
        vecNorm (y1 - y2) ≤ vecNorm y1 + vecNorm y2 := vecNorm_sub_le _ _
        _ ≤ total + total :=
          add_le_add (le_max_left _ _) (le_max_right _ _)
        _ = 2 * total := by ring
    calc
      vecNorm (lower - upper) = vecNorm (matVec absInverse (y1 - y2)) := by rw [hdiff]
      _ ≤ matNorm absInverse * vecNorm (y1 - y2) :=
        vecNorm_matVec_le _ _
      _ ≤ matNorm absInverse * (2 * total) :=
        mul_le_mul_of_nonneg_left hpair (matNorm_nonneg _)
      _ = 2 * matNorm absInverse * total := by ring
  have hcoordinate : ∀ index : Fin (n + 1),
      |lower index| ≤ (matNorm pointInverse + matNorm absInverse) * total ∧
      |upper index| ≤ (matNorm pointInverse + matNorm absInverse) * total := by
    intro index
    have hsumEntry : (lower + upper) index = lower index + upper index := rfl
    have hdiffEntry : (lower - upper) index = lower index - upper index := rfl
    have hsumAbs : |(lower + upper) index| ≤ vecNorm (lower + upper) :=
      le_vecNorm _ index
    have hdiffAbs : |(lower - upper) index| ≤ vecNorm (lower - upper) :=
      le_vecNorm _ index
    have hlowerRepr : lower index =
        ((lower + upper) index + (lower - upper) index) / 2 := by
      rw [hsumEntry, hdiffEntry]
      ring
    have hupperRepr : upper index =
        ((lower + upper) index - (lower - upper) index) / 2 := by
      rw [hsumEntry, hdiffEntry]
      ring
    constructor
    · rw [hlowerRepr]
      have htri : |((lower + upper) index + (lower - upper) index) / 2| ≤
          (|(lower + upper) index| + |(lower - upper) index|) / 2 := by
        rw [abs_div, abs_of_pos (by norm_num : (0:ℚ) < 2)]
        linarith [abs_add_le ((lower + upper) index) ((lower - upper) index)]
      linarith [hsumAbs, hdiffAbs, hsumNorm, hdiffNorm]
    · rw [hupperRepr]
      have htri : |((lower + upper) index - (lower - upper) index) / 2| ≤
          (|(lower + upper) index| + |(lower - upper) index|) / 2 := by
        rw [abs_div, abs_of_pos (by norm_num : (0:ℚ) < 2)]
        have := abs_sub_le_abs_add_abs ((lower + upper) index) ((lower - upper) index)
        linarith
      linarith [hsumAbs, hdiffAbs, hsumNorm, hdiffNorm]
  apply max_le
  · unfold vecNorm
    exact Finset.sup'_le _ _ (fun index _ => (hcoordinate index).1)
  · unfold vecNorm
    exact Finset.sup'_le _ _ (fun index _ => (hcoordinate index).2)

theorem narrow_field_inequality {n : Nat} (matrix : IMatrix n)
    (hmatrix : ∀ row column, (matrix row column).IsProper)
    (pointInverse absInverse : Matrix (n + 1))
    (left_inverse : matMul pointInverse (midMatrix matrix) = one)
    (abs_left_inverse : matMul absInverse (absMatrix (midMatrix matrix)) = one)
    (lower upper : Vector (n + 1))
    (hnonzero : lower ≠ 0 ∨ upper ≠ 0)
    (narrow : 2 * matNorm (radMatrix matrix) *
      (matNorm pointInverse + matNorm absInverse) < 1) :
    pairNorm
      (fun row => actionLower matrix lower upper row -
        (endpointMap (midMatrix matrix) lower upper row).1)
      (fun row => actionUpper matrix lower upper row -
        (endpointMap (midMatrix matrix) lower upper row).2) <
    pairNorm
      (fun row => (endpointMap (midMatrix matrix) lower upper row).1)
      (fun row => (endpointMap (midMatrix matrix) lower upper row).2) := by
  set fieldNorm := pairNorm
    (fun row => (endpointMap (midMatrix matrix) lower upper row).1)
    (fun row => (endpointMap (midMatrix matrix) lower upper row).2) with hfield
  have hinputPositive : 0 < pairNorm lower upper := by
    have hle := pairNorm_nonneg lower upper
    have hne : pairNorm lower upper ≠ 0 := by
      intro hzero
      have hmax : max (vecNorm lower) (vecNorm upper) = 0 := hzero
      have hlowerZero : vecNorm lower = 0 :=
        le_antisymm (le_trans (le_max_left _ _) (le_of_eq hmax)) (vecNorm_nonneg _)
      have hupperZero : vecNorm upper = 0 :=
        le_antisymm (le_trans (le_max_right _ _) (le_of_eq hmax)) (vecNorm_nonneg _)
      rcases hnonzero with h | h
      · exact h ((vecNorm_eq_zero_iff _).mp hlowerZero)
      · exact h ((vecNorm_eq_zero_iff _).mp hupperZero)
    exact lt_of_le_of_ne hle (fun hzero => hne hzero.symm)
  have hfieldBound := pairNorm_action_sub_le matrix hmatrix lower upper
  have hinverse := pairNorm_le_inverse_bound (midMatrix matrix) pointInverse
    absInverse left_inverse abs_left_inverse lower upper
  have hradNonneg : 0 ≤ matNorm (radMatrix matrix) := matNorm_nonneg _
  have hconst : 0 ≤ 2 * matNorm (radMatrix matrix) := by linarith
  have hconstNonneg : 0 ≤ matNorm pointInverse + matNorm absInverse :=
    add_nonneg (matNorm_nonneg _) (matNorm_nonneg _)
  have hfieldPositive : 0 < fieldNorm := by
    have hproduct : 0 < (matNorm pointInverse + matNorm absInverse) * fieldNorm :=
      lt_of_lt_of_le hinputPositive hinverse
    by_contra hnot
    push Not at hnot
    have : (matNorm pointInverse + matNorm absInverse) * fieldNorm ≤ 0 :=
      mul_nonpos_of_nonneg_of_nonpos hconstNonneg hnot
    linarith
  calc
    pairNorm
        (fun row => actionLower matrix lower upper row -
          (endpointMap (midMatrix matrix) lower upper row).1)
        (fun row => actionUpper matrix lower upper row -
          (endpointMap (midMatrix matrix) lower upper row).2)
        ≤ 2 * matNorm (radMatrix matrix) * pairNorm lower upper := hfieldBound
    _ ≤ 2 * matNorm (radMatrix matrix) *
          ((matNorm pointInverse + matNorm absInverse) * fieldNorm) :=
        mul_le_mul_of_nonneg_left hinverse hconst
    _ = (2 * matNorm (radMatrix matrix) *
          (matNorm pointInverse + matNorm absInverse)) * fieldNorm := by ring
    _ < 1 * fieldNorm := mul_lt_mul_of_pos_right narrow hfieldPositive
    _ = pairNorm
        (fun row => (endpointMap (midMatrix matrix) lower upper row).1)
        (fun row => (endpointMap (midMatrix matrix) lower upper row).2) := by
        rw [one_mul]

end NarrowFormalSolution

end IntvalpyKernel
