import kernel.AeKaucher
import kernel.FormalAEInnerEstimate

/-!
Book §10.1, theorem 10.1.1: a point `x` belongs to the AE solution set
`Xi_A beta(A, b)` of an interval linear system if and only if

`x ⊆ (I ⊖ Ac) x + bc`

in the full Kaucher arithmetic, where `Ac, bc` are the characteristic matrix
and right-hand side of definition 5.2.3 and `⊖` is the Kaucher subtraction
`a ⊖ b = a + opp b`.

This file machine-checks the equivalence for a point `x` and proper source
data:

* `kaucherRowSum_one`: the Kaucher row sum of the identity row is the point
  interval of the coordinate;
* `kaucherRowSum_kaucherSub`: the Kaucher row sum of a row difference is
  the difference of the row sums (endpointwise formulas);
* `included_iff_kaucherSub_add`: `x ⊆ (x ⊖ y) + rhs` iff `y ⊆ rhs` in the
  Kaucher order;
* `ae_member_iff_newton_inclusion`: the AE membership inclusion of theorem
  5.2.2 is equivalent to `x ⊆ (I ⊖ Ac) x + bc`, using the characteristic
  Kaucher form `ae_characterization_kaucher` of theorem 5.2.3.

The general AE quantifier semantics for improper source data, the
characteristic system solver, and formal solution existence are not claimed.
-/

namespace IntvalpyKernel

namespace FormalNewtonInclusion

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.ToleranceFunctional (pointInterval)
open _root_.IntvalpyKernel.AeKaucher
  (kaucherRowSum characteristicRow characteristicRhs ae_characterization_kaucher)
open _root_.IntvalpyKernel.AeCharacterization (rowSum)

set_option maxHeartbeats 1000000

noncomputable section

/-- Kaucher subtraction: `a ⊖ b = a + opp b`. -/
def kaucherSub (left right : Interval) : Interval :=
  add left (opp right)

/-- The identity row: the point interval of the Kronecker delta. -/
def identityRow {n : Nat} (row : Fin n) : Fin n → Interval :=
  fun column => pointInterval (if column = row then 1 else 0)

lemma kaucherRowSum_one {n : Nat} (point : Fin n → ℚ) (row : Fin n) :
    kaucherRowSum (identityRow row) point = pointInterval (point row) := by
  ext
  · show (∑ column,
        (if 0 ≤ point column then (identityRow row column).lower
          else (identityRow row column).upper) * point column) = point row
    rw [show (∑ column,
        (if 0 ≤ point column then (identityRow row column).lower
          else (identityRow row column).upper) * point column) =
        ∑ column, (if column = row then (1 : ℚ) else 0) * point column from by
      apply Finset.sum_congr rfl
      intro column _
      have term : (if 0 ≤ point column then (identityRow row column).lower
          else (identityRow row column).upper) =
          (if column = row then (1 : ℚ) else 0) := by
        show (if 0 ≤ point column then
            (pointInterval (if column = row then (1 : ℚ) else 0)).lower
          else (pointInterval (if column = row then (1 : ℚ) else 0)).upper) = _
        by_cases nonnegative : 0 ≤ point column
        · simp only [if_pos nonnegative, pointInterval]
        · simp only [if_neg nonnegative, pointInterval]
      rw [term]]
    rw [Finset.sum_eq_single row]
    · simp
    · intro other _ different
      rw [if_neg different, zero_mul]
    · intro absent
      exact absurd (Finset.mem_univ row) absent
  · show (∑ column,
        (if 0 ≤ point column then (identityRow row column).upper
          else (identityRow row column).lower) * point column) = point row
    rw [show (∑ column,
        (if 0 ≤ point column then (identityRow row column).upper
          else (identityRow row column).lower) * point column) =
        ∑ column, (if column = row then (1 : ℚ) else 0) * point column from by
      apply Finset.sum_congr rfl
      intro column _
      have term : (if 0 ≤ point column then (identityRow row column).upper
          else (identityRow row column).lower) =
          (if column = row then (1 : ℚ) else 0) := by
        show (if 0 ≤ point column then
            (pointInterval (if column = row then (1 : ℚ) else 0)).upper
          else (pointInterval (if column = row then (1 : ℚ) else 0)).lower) = _
        by_cases nonnegative : 0 ≤ point column
        · simp only [if_pos nonnegative, pointInterval]
        · simp only [if_neg nonnegative, pointInterval]
      rw [term]]
    rw [Finset.sum_eq_single row]
    · simp
    · intro other _ different
      rw [if_neg different, zero_mul]
    · intro absent
      exact absurd (Finset.mem_univ row) absent

lemma kaucherRowSum_kaucherSub {n : Nat}
    (left right : Fin n → Interval) (point : Fin n → ℚ) :
    kaucherRowSum (fun column => kaucherSub (left column) (right column))
        point =
      kaucherSub (kaucherRowSum left point) (kaucherRowSum right point) := by
  have lower_value :
      (kaucherSub (kaucherRowSum left point) (kaucherRowSum right point)).lower =
        (kaucherRowSum left point).lower -
          (kaucherRowSum right point).lower := by
    show (add (kaucherRowSum left point) (opp (kaucherRowSum right point))).lower = _
    simp only [add, opp]
    ring
  have upper_value :
      (kaucherSub (kaucherRowSum left point) (kaucherRowSum right point)).upper =
        (kaucherRowSum left point).upper -
          (kaucherRowSum right point).upper := by
    show (add (kaucherRowSum left point) (opp (kaucherRowSum right point))).upper = _
    simp only [add, opp]
    ring
  ext
  · show (∑ column,
        (if 0 ≤ point column
          then (kaucherSub (left column) (right column)).lower
          else (kaucherSub (left column) (right column)).upper) * point column) =
      (kaucherSub (kaucherRowSum left point) (kaucherRowSum right point)).lower
    rw [lower_value]
    rw [show (∑ column,
        (if 0 ≤ point column
          then (kaucherSub (left column) (right column)).lower
          else (kaucherSub (left column) (right column)).upper) * point column) =
        ∑ column,
          ((if 0 ≤ point column then (left column).lower
            else (left column).upper) -
          (if 0 ≤ point column then (right column).lower
            else (right column).upper)) * point column from by
      apply Finset.sum_congr rfl
      intro column _
      have term :
          (if 0 ≤ point column
            then (kaucherSub (left column) (right column)).lower
            else (kaucherSub (left column) (right column)).upper) =
          (if 0 ≤ point column then (left column).lower
            else (left column).upper) -
          (if 0 ≤ point column then (right column).lower
            else (right column).upper) := by
        show (if 0 ≤ point column
            then (add (left column) (opp (right column))).lower
            else (add (left column) (opp (right column))).upper) = _
        by_cases nonnegative : 0 ≤ point column
        · simp only [if_pos nonnegative, add, opp]
          ring
        · simp only [if_neg nonnegative, add, opp]
          ring
      rw [term]]
    rw [show (kaucherRowSum left point).lower = ∑ column,
        (if 0 ≤ point column then (left column).lower
          else (left column).upper) * point column from rfl,
      show (kaucherRowSum right point).lower = ∑ column,
        (if 0 ≤ point column then (right column).lower
          else (right column).upper) * point column from rfl,
      ← Finset.sum_sub_distrib]
    apply Finset.sum_congr rfl
    intro column _
    ring
  · show (∑ column,
        (if 0 ≤ point column
          then (kaucherSub (left column) (right column)).upper
          else (kaucherSub (left column) (right column)).lower) * point column) =
      (kaucherSub (kaucherRowSum left point) (kaucherRowSum right point)).upper
    rw [upper_value]
    rw [show (∑ column,
        (if 0 ≤ point column
          then (kaucherSub (left column) (right column)).upper
          else (kaucherSub (left column) (right column)).lower) * point column) =
        ∑ column,
          ((if 0 ≤ point column then (left column).upper
            else (left column).lower) -
          (if 0 ≤ point column then (right column).upper
            else (right column).lower)) * point column from by
      apply Finset.sum_congr rfl
      intro column _
      have term :
          (if 0 ≤ point column
            then (kaucherSub (left column) (right column)).upper
            else (kaucherSub (left column) (right column)).lower) =
          (if 0 ≤ point column then (left column).upper
            else (left column).lower) -
          (if 0 ≤ point column then (right column).upper
            else (right column).lower) := by
        show (if 0 ≤ point column
            then (add (left column) (opp (right column))).upper
            else (add (left column) (opp (right column))).lower) = _
        by_cases nonnegative : 0 ≤ point column
        · simp only [if_pos nonnegative, add, opp]
          ring
        · simp only [if_neg nonnegative, add, opp]
          ring
      rw [term]]
    rw [show (kaucherRowSum left point).upper = ∑ column,
        (if 0 ≤ point column then (left column).upper
          else (left column).lower) * point column from rfl,
      show (kaucherRowSum right point).upper = ∑ column,
        (if 0 ≤ point column then (right column).upper
          else (right column).lower) * point column from rfl,
      ← Finset.sum_sub_distrib]
    apply Finset.sum_congr rfl
    intro column _
    ring

/-- Rearrangement in the Kaucher order: `x ⊆ (x ⊖ y) + rhs` iff
`y ⊆ rhs`. -/
lemma included_iff_kaucherSub_add {x y rhs : Interval} :
    Included x (add (kaucherSub x y) rhs) ↔ Included y rhs := by
  constructor
  · rintro ⟨lower_bound, upper_bound⟩
    constructor
    · simp only [Included, add, kaucherSub, opp] at lower_bound upper_bound ⊢
      linarith
    · simp only [Included, add, kaucherSub, opp] at lower_bound upper_bound ⊢
      linarith
  · rintro ⟨lower_bound, upper_bound⟩
    constructor <;>
      simp only [Included, add, kaucherSub, opp] at lower_bound upper_bound ⊢ <;>
      linarith

/-- Book theorem 10.1.1: AE membership of a point is the Kaucher inclusion
`x ⊆ (I ⊖ Ac) x + bc`. -/
theorem ae_member_iff_newton_inclusion {n : Nat}
    (aAll aExist : Fin n → Fin n → Interval) (bAll bExist : Fin n → Interval)
    (point : Fin n → ℚ)
    (properAll : ∀ i j, (aAll i j).IsProper)
    (properExist : ∀ i j, (aExist i j).IsProper) :
    (∀ row, Included (sub (rowSum (aAll row) point) (bAll row))
        (sub (bExist row) (rowSum (aExist row) point))) ↔
      ∀ row, Included (pointInterval (point row))
        (add (kaucherRowSum (fun column =>
            kaucherSub (identityRow row column)
              (characteristicRow (aAll row) (aExist row) column)) point)
          (characteristicRhs (bAll row) (bExist row))) := by
  rw [ae_characterization_kaucher aAll aExist bAll bExist point properAll
    properExist]
  constructor
  · intro rows row
    rw [kaucherRowSum_kaucherSub, kaucherRowSum_one]
    exact included_iff_kaucherSub_add.mpr (rows row)
  · intro rows row
    have kaucher := rows row
    rw [kaucherRowSum_kaucherSub, kaucherRowSum_one] at kaucher
    exact included_iff_kaucherSub_add.mp kaucher

end

end FormalNewtonInclusion

end IntvalpyKernel
