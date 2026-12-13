import kernel.AeCharacterization

/-!
Book §5.2: Rohn's modulus characterization (5.18) of AE solution sets.

Theorem 5.2.4 of the book restates the inclusion `A∀ x − b∀ ⊆ b∃ − A∃ x`
as the componentwise inequality

`|(mid A) x - mid b| ≤ (rad A∃ - rad A∀) |x| + (rad b∃ - rad b∀)`

where `A = A∀ + A∃` and `b = b∀ + b∃`.  This file machine-checks that
equivalence over finite rational data and proper intervals, building on the
machine-checked characterization `ae_characterization` of theorem 5.2.2.
The polyhedrality of AE sets, their intersection with orthants (5.2.5),
enumeration of solutions and any binary64/compiled execution are not
claimed.
-/

namespace IntvalpyKernel

namespace AeModulus

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalNormCore (mag)
open _root_.IntvalpyKernel.ToleranceFunctional
  (mid rad mid_add rad_add included_iff_abs_mid_add_rad mid_rowProduct rad_rowProduct
    rowProduct)
open _root_.IntvalpyKernel.AeCharacterization
  (MatrixMember VectorMember rowSum ae_characterization)

set_option maxHeartbeats 800000

lemma mid_neg (interval : Interval) : mid (neg interval) = -mid interval := by
  show (-interval.upper + -interval.lower) / 2 =
    -((interval.lower + interval.upper) / 2)
  ring

lemma rad_neg (interval : Interval) : rad (neg interval) = rad interval := by
  show (-interval.lower - -interval.upper) / 2 =
    (interval.upper - interval.lower) / 2
  ring

lemma mid_sub (left right : Interval) :
    mid (sub left right) = mid left - mid right := by
  show ((left.lower - right.upper) + (left.upper - right.lower)) / 2 =
    (left.lower + left.upper) / 2 - (right.lower + right.upper) / 2
  ring

lemma rad_sub (left right : Interval) :
    rad (sub left right) = rad left + rad right := by
  show ((left.upper - right.lower) - (left.lower - right.upper)) / 2 =
    (left.upper - left.lower) / 2 + (right.upper - right.lower) / 2
  ring

/-- Rohn's modulus characterization at the level of a single interval row. -/
lemma row_modulus_iff {n : Nat} (aAll aExist : Fin n → Interval) (bAll bExist : Interval)
    (point : Fin n → ℚ)
    (properAll : ∀ column, (aAll column).IsProper)
    (properExist : ∀ column, (aExist column).IsProper) :
    Included (sub (rowSum aAll point) bAll) (sub bExist (rowSum aExist point)) ↔
      |(∑ column, mid (add (aAll column) (aExist column)) * point column) -
          mid (add bAll bExist)| ≤
        ((∑ column, rad (aExist column) * |point column|) -
          (∑ column, rad (aAll column) * |point column|)) +
          (rad bExist - rad bAll) := by
  have hall : rowSum aAll point = rowProduct (fun _ : Fin 1 => aAll) point 0 := rfl
  have hexist : rowSum aExist point = rowProduct (fun _ : Fin 1 => aExist) point 0 := rfl
  have hmid_sum :
      (∑ column, mid (add (aAll column) (aExist column)) * point column) =
        (∑ column, mid (aAll column) * point column) +
          ∑ column, mid (aExist column) * point column := by
    rw [← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro column _
    rw [mid_add]
    ring
  have hmid_rhs : mid (add bAll bExist) = mid bAll + mid bExist := mid_add _ _
  rw [included_iff_abs_mid_add_rad, hall, hexist,
    mid_sub, mid_sub, rad_sub, rad_sub,
    mid_rowProduct, rad_rowProduct _ _ _ (fun _ => properExist),
    mid_rowProduct, rad_rowProduct _ _ _ (fun _ => properAll),
    hmid_sum, hmid_rhs]
  have harg : (∑ column, mid (aAll column) * point column +
        ∑ column, mid (aExist column) * point column - (mid bAll + mid bExist)) =
      -(mid bExist - ∑ column, mid (aExist column) * point column -
        (∑ column, mid (aAll column) * point column - mid bAll)) := by ring
  rw [harg, abs_neg]
  constructor <;> intro h <;> linarith

/-- Book theorem 5.2.4: Rohn's modulus characterization (5.18) of the AE
solution set. -/
theorem ae_modulus_characterization {m n : Nat}
    (aAll aExist : Fin m → Fin n → Interval) (bAll bExist : Fin m → Interval)
    (point : Fin n → ℚ)
    (properAll : ∀ row column, (aAll row column).IsProper)
    (properExist : ∀ row column, (aExist row column).IsProper)
    (properRhsAll : ∀ row, (bAll row).IsProper)
    (properRhsExist : ∀ row, (bExist row).IsProper) :
    (∀ (am : Fin m → Fin n → ℚ) (bm : Fin m → ℚ),
        MatrixMember aAll am → VectorMember bAll bm →
        ∃ (ae : Fin m → Fin n → ℚ) (be : Fin m → ℚ),
          MatrixMember aExist ae ∧ VectorMember bExist be ∧
          ∀ row, (∑ column, (am row column + ae row column) * point column) =
            bm row + be row) ↔
      ∀ row,
        |(∑ column, mid (add (aAll row column) (aExist row column)) * point column) -
            mid (add (bAll row) (bExist row))| ≤
          ((∑ column, rad (aExist row column) * |point column|) -
            (∑ column, rad (aAll row column) * |point column|)) +
            (rad (bExist row) - rad (bAll row)) := by
  rw [ae_characterization aAll aExist bAll bExist point properAll properExist
    properRhsAll properRhsExist]
  exact forall_congr' (fun row =>
    row_modulus_iff (aAll row) (aExist row) (bAll row) (bExist row) point
      (properAll row) (properExist row))

end AeModulus

end IntvalpyKernel
