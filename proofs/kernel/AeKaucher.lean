import kernel.AeCharacterization

/-!
Book §5.2: theorem 5.2.3, the characteristic matrix of an AE solution set.

Definition 5.2.3 introduces `Ac = A∀ + dual A∃` and `bc = dual b∀ + b∃`, and
theorem 5.2.3 states that `x ∈ ΞAE` exactly when `Ac · x ⊆ bc` in the full
Kaucher arithmetic.  Since `x` is a point, the Kaucher product of an interval
row with `x` has the endpoint form used in `kaucherRowSum` below: the lower
(upper) endpoint is chosen when the coordinate is nonnegative (negative).

This file machine-checks, over finite rational data and proper interval rows,
that this characteristic inclusion is equivalent to the inclusion of
theorem 5.2.2.  The `dual` operation swaps endpoints, so the entries of `Ac`
are endpoint pairs of the original matrix `A`, as the book observes.  The
polyhedral system (5.22), the vertex characterization of 5.2.5 and any
binary64/compiled execution are not claimed.
-/

namespace IntvalpyKernel

namespace AeKaucher

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.ToleranceFunctional
  (mid rad pointInterval standardLower_pointInterval standardUpper_pointInterval)
open _root_.IntvalpyKernel.AeCharacterization (rowSum)

set_option maxHeartbeats 800000

lemma rowSum_endpoint_lower {n : Nat} (row : Fin n → Interval) (point : Fin n → ℚ) :
    (rowSum row point).lower =
      ∑ column, min ((row column).lower * point column)
        ((row column).upper * point column) := by
  show (∑ column, (irMul (row column) (pointInterval (point column))).lower) = _
  apply Finset.sum_congr rfl
  intro column _
  show standardLower (row column) (pointInterval (point column)) = _
  rw [standardLower_pointInterval]

lemma rowSum_endpoint_upper {n : Nat} (row : Fin n → Interval) (point : Fin n → ℚ) :
    (rowSum row point).upper =
      ∑ column, max ((row column).lower * point column)
        ((row column).upper * point column) := by
  show (∑ column, (irMul (row column) (pointInterval (point column))).upper) = _
  apply Finset.sum_congr rfl
  intro column _
  show standardUpper (row column) (pointInterval (point column)) = _
  rw [standardUpper_pointInterval]

/-- The point specialization of the Kaucher product of an interval row, in
endpoint form. -/
def kaucherRowSum {n : Nat} (row : Fin n → Interval) (point : Fin n → ℚ) : Interval where
  lower := ∑ column,
    (if 0 ≤ point column then (row column).lower else (row column).upper) * point column
  upper := ∑ column,
    (if 0 ≤ point column then (row column).upper else (row column).lower) * point column

/-- Characteristic row of definition 5.2.3: `A∀ + dual A∃`. -/
def characteristicRow {n : Nat} (aAll aExist : Fin n → Interval) : Fin n → Interval :=
  fun column => add (aAll column) (dual (aExist column))

/-- Characteristic right-hand side of definition 5.2.3: `dual b∀ + b∃`. -/
def characteristicRhs (bAll bExist : Interval) : Interval :=
  add (dual bAll) bExist

lemma kaucher_term (lA uA lE uE v : ℚ) (properA : lA ≤ uA) (properE : lE ≤ uE) :
    (if 0 ≤ v then lA + uE else uA + lE) * v =
      min (lA * v) (uA * v) + max (lE * v) (uE * v) := by
  by_cases h : 0 ≤ v
  · rw [ite_eq_left h, min_eq_left (mul_le_mul_of_nonneg_right properA h),
      max_eq_right (mul_le_mul_of_nonneg_right properE h)]
    ring
  · have hnonpositive : v ≤ 0 := le_of_lt (lt_of_not_ge h)
    have hupper_le : uA * v ≤ lA * v := by
      have := mul_le_mul_of_nonpos_left properA hnonpositive
      simpa only [mul_comm] using this
    have hlower_le : uE * v ≤ lE * v := by
      have := mul_le_mul_of_nonpos_left properE hnonpositive
      simpa only [mul_comm] using this
    rw [ite_eq_right h, min_eq_right hupper_le, max_eq_left hlower_le]
    ring

lemma kaucher_lower_eq {m n : Nat}
    (aAll aExist : Fin m → Fin n → Interval) (point : Fin n → ℚ)
    (properAll : ∀ i j, (aAll i j).IsProper)
    (properExist : ∀ i j, (aExist i j).IsProper) (row : Fin m) :
    (kaucherRowSum (characteristicRow (aAll row) (aExist row)) point).lower =
      (rowSum (aAll row) point).lower + (rowSum (aExist row) point).upper := by
  show (∑ column,
      (if 0 ≤ point column then
        (add (aAll row column) (dual (aExist row column))).lower
      else (add (aAll row column) (dual (aExist row column))).upper) * point column) = _
  rw [show (rowSum (aAll row) point).lower =
      ∑ column, min ((aAll row column).lower * point column)
        ((aAll row column).upper * point column) from rowSum_endpoint_lower _ _
    , show (rowSum (aExist row) point).upper =
      ∑ column, max ((aExist row column).lower * point column)
        ((aExist row column).upper * point column) from rowSum_endpoint_upper _ _]
  rw [← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro column _
  have hleft : (add (aAll row column) (dual (aExist row column))).lower =
      (aAll row column).lower + (aExist row column).upper := by
    show (aAll row column).lower + (dual (aExist row column)).lower = _
    rfl
  have hright : (add (aAll row column) (dual (aExist row column))).upper =
      (aAll row column).upper + (aExist row column).lower := by
    show (aAll row column).upper + (dual (aExist row column)).upper = _
    rfl
  rw [hleft, hright]
  exact kaucher_term _ _ _ _ _ (properAll row column) (properExist row column)

lemma kaucher_upper_eq {m n : Nat}
    (aAll aExist : Fin m → Fin n → Interval) (point : Fin n → ℚ)
    (properAll : ∀ i j, (aAll i j).IsProper)
    (properExist : ∀ i j, (aExist i j).IsProper) (row : Fin m) :
    (kaucherRowSum (characteristicRow (aAll row) (aExist row)) point).upper =
      (rowSum (aAll row) point).upper + (rowSum (aExist row) point).lower := by
  show (∑ column,
      (if 0 ≤ point column then
        (add (aAll row column) (dual (aExist row column))).upper
      else (add (aAll row column) (dual (aExist row column))).lower) * point column) = _
  rw [show (rowSum (aAll row) point).upper =
      ∑ column, max ((aAll row column).lower * point column)
        ((aAll row column).upper * point column) from rowSum_endpoint_upper _ _
    , show (rowSum (aExist row) point).lower =
      ∑ column, min ((aExist row column).lower * point column)
        ((aExist row column).upper * point column) from rowSum_endpoint_lower _ _]
  rw [← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro column _
  have hleft : (add (aAll row column) (dual (aExist row column))).upper =
      (aAll row column).upper + (aExist row column).lower := by
    show (aAll row column).upper + (dual (aExist row column)).upper = _
    rfl
  have hright : (add (aAll row column) (dual (aExist row column))).lower =
      (aAll row column).lower + (aExist row column).upper := by
    show (aAll row column).lower + (dual (aExist row column)).lower = _
    rfl
  by_cases h : 0 ≤ point column
  · rw [ite_eq_left h, hleft,
      max_eq_right (mul_le_mul_of_nonneg_right (properAll row column) h),
      min_eq_left (mul_le_mul_of_nonneg_right (properExist row column) h)]
    ring
  · rw [ite_eq_right h, hright]
    have hnonpositive : point column ≤ 0 := le_of_lt (lt_of_not_ge h)
    have hupper_le : (aAll row column).upper * point column ≤
        (aAll row column).lower * point column := by
      have := mul_le_mul_of_nonpos_left (properAll row column) hnonpositive
      simpa only [mul_comm] using this
    have hlower_le : (aExist row column).upper * point column ≤
        (aExist row column).lower * point column := by
      have := mul_le_mul_of_nonpos_left (properExist row column) hnonpositive
      simpa only [mul_comm] using this
    rw [min_eq_right hlower_le, max_eq_left hupper_le]
    ring

lemma characteristic_rhs_lower (bAll bExist : Interval) :
    (characteristicRhs bAll bExist).lower = bAll.upper + bExist.lower := rfl

lemma characteristic_rhs_upper (bAll bExist : Interval) :
    (characteristicRhs bAll bExist).upper = bAll.lower + bExist.upper := rfl

/-- Theorem 5.2.3: AE membership is the Kaucher inclusion `Ac · x ⊆ bc` of
the characteristic matrix and right-hand side. -/
theorem ae_characterization_kaucher {m n : Nat}
    (aAll aExist : Fin m → Fin n → Interval) (bAll bExist : Fin m → Interval)
    (point : Fin n → ℚ)
    (properAll : ∀ i j, (aAll i j).IsProper)
    (properExist : ∀ i j, (aExist i j).IsProper) :
    (∀ row, Included (sub (rowSum (aAll row) point) (bAll row))
        (sub (bExist row) (rowSum (aExist row) point))) ↔
      ∀ row, Included
        (kaucherRowSum (characteristicRow (aAll row) (aExist row)) point)
        (characteristicRhs (bAll row) (bExist row)) := by
  constructor
  · intro hinclusion row
    have hbounds := hinclusion row
    have hbounds_low : (bExist row).lower - (rowSum (aExist row) point).upper ≤
        (rowSum (aAll row) point).lower - (bAll row).upper := hbounds.1
    have hbounds_up : (rowSum (aAll row) point).upper - (bAll row).lower ≤
        (bExist row).upper - (rowSum (aExist row) point).lower := hbounds.2
    constructor
    · show (characteristicRhs (bAll row) (bExist row)).lower ≤
        (kaucherRowSum (characteristicRow (aAll row) (aExist row)) point).lower
      rw [characteristic_rhs_lower, kaucher_lower_eq aAll aExist point
        properAll properExist row]
      linarith [hbounds_low]
    · show (kaucherRowSum (characteristicRow (aAll row) (aExist row)) point).upper ≤
        (characteristicRhs (bAll row) (bExist row)).upper
      rw [characteristic_rhs_upper, kaucher_upper_eq aAll aExist point
        properAll properExist row]
      linarith [hbounds_up]
  · intro hkaucher row
    have hbounds := hkaucher row
    constructor
    · show (bExist row).lower - (rowSum (aExist row) point).upper ≤
        (rowSum (aAll row) point).lower - (bAll row).upper
      have hlow := hbounds.1
      rw [characteristic_rhs_lower,
        kaucher_lower_eq aAll aExist point properAll properExist row] at hlow
      linarith
    · show (rowSum (aAll row) point).upper - (bAll row).lower ≤
        (bExist row).upper - (rowSum (aExist row) point).lower
      have hup := hbounds.2
      rw [characteristic_rhs_upper,
        kaucher_upper_eq aAll aExist point properAll properExist row] at hup
      linarith

end AeKaucher

end IntvalpyKernel
