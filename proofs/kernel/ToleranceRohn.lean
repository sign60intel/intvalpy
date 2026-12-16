import kernel.Basic
import kernel.ToleranceFunctional

/-!
Book §6.2: Rohn's linear-programming representation (6.13) of the tolerance
solution set.

For a proper rational interval matrix `A`, a rational interval right-hand
side `b` and a point `x`, theorem 6.2.2 of the book presents
`x ∈ Ξtol(A, b)` as `x = x' - x''` with `x', x'' ≥ 0` solving the linear
inequality system

`A x' - A x'' ⊆ b,   x', x'' ≥ 0`,

where `A x'` for a nonnegative `x'` has endpoints `A.lower x'` and
`A.upper x'`.  This file machine-checks that equivalence over finite rational
data and proper interval rows, together with the endpoint identities
`A x = [ (mid A) x - (rad A) |x|, (mid A) x + (rad A) |x| ]` used in the
proof.  The polyhedrality of the set, its boundedness (§6.3), enumeration of
solutions, linear-programming algorithms and any binary64/compiled execution
are not claimed.
-/

namespace IntvalpyKernel

namespace ToleranceRohn

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.ToleranceFunctional
  (pointInterval rowProduct mid rad lower_eq_mid_sub_rad upper_eq_mid_add_rad
    mid_rowProduct rad_rowProduct rowProduct_proper toleranceMember)

set_option maxHeartbeats 800000

lemma posPart_sub_eq_min (left right : ℚ) (_hleft : 0 ≤ left) (_hright : 0 ≤ right) :
    (left - right)⁺ = left - min left right := by
  rcases lt_trichotomy left right with h | h | h
  · rw [min_eq_left (le_of_lt h), _root_.posPart_eq_ite, ite_eq_right (by linarith)]
    ring
  · rw [h, min_eq_left le_rfl, _root_.posPart_eq_ite, ite_eq_left (by linarith)]
  · rw [min_eq_right (le_of_lt h), _root_.posPart_eq_ite, ite_eq_left (by linarith)]

lemma negPart_sub_eq_min (left right : ℚ) (_hleft : 0 ≤ left) (_hright : 0 ≤ right) :
    (left - right)⁻ = right - min left right := by
  rcases lt_trichotomy left right with h | h | h
  · rw [min_eq_left (le_of_lt h), _root_.negPart_eq_ite, ite_eq_left (by linarith)]
    ring
  · rw [h, min_eq_left le_rfl, _root_.negPart_eq_ite, ite_eq_left (by linarith)]
    ring
  · rw [min_eq_right (le_of_lt h), _root_.negPart_eq_ite, ite_eq_right (by linarith)]
    ring

lemma abs_sub_eq (left right : ℚ) (hleft : 0 ≤ left) (hright : 0 ≤ right) :
    |left - right| = left + right - 2 * min left right := by
  rw [← posPart_add_negPart (left - right), posPart_sub_eq_min left right hleft hright,
    negPart_sub_eq_min left right hleft hright]
  ring

/-- The two-sided interval of Rohn's system (6.13): `A x' - A x''` for
nonnegative `x'` and `x''`. -/
def rohnProduct {m n : Nat} (matrix : Fin (m + 1) → Fin n → Interval)
    (positive negative : Fin n → ℚ) (row : Fin (m + 1)) : Interval where
  lower := ∑ column, (matrix row column).lower * positive column -
    ∑ column, (matrix row column).upper * negative column
  upper := ∑ column, (matrix row column).upper * positive column -
    ∑ column, (matrix row column).lower * negative column

lemma rowProduct_lower_as_sum {m n : Nat}
    (matrix : Fin (m + 1) → Fin n → Interval) (point : Fin n → ℚ)
    (row : Fin (m + 1)) (proper : ∀ i j, (matrix i j).IsProper) :
    (rowProduct matrix point row).lower =
      ∑ column, (mid (matrix row column) * point column -
        rad (matrix row column) * |point column|) := by
  rw [lower_eq_mid_sub_rad, mid_rowProduct,
    rad_rowProduct matrix point row proper]
  rw [Finset.sum_sub_distrib]

lemma rowProduct_upper_as_sum {m n : Nat}
    (matrix : Fin (m + 1) → Fin n → Interval) (point : Fin n → ℚ)
    (row : Fin (m + 1)) (proper : ∀ i j, (matrix i j).IsProper) :
    (rowProduct matrix point row).upper =
      ∑ column, (mid (matrix row column) * point column +
        rad (matrix row column) * |point column|) := by
  rw [upper_eq_mid_add_rad, mid_rowProduct,
    rad_rowProduct matrix point row proper]
  rw [Finset.sum_add_distrib]

/-- Theorem 6.2.2 (Rohn): the tolerance solution set is the projection of the
nonnegative solutions of the linear system (6.13). -/
theorem tolerance_rohn_iff {m n : Nat}
    (matrix : Fin (m + 1) → Fin n → Interval) (rhs : Fin (m + 1) → Interval)
    (point : Fin n → ℚ) (proper_matrix : ∀ i j, (matrix i j).IsProper) :
    toleranceMember matrix rhs point ↔
      ∃ positive negative : Fin n → ℚ,
        (∀ column, 0 ≤ positive column) ∧
        (∀ column, 0 ≤ negative column) ∧
        (∀ column, point column = positive column - negative column) ∧
        (∀ row, Included (rohnProduct matrix positive negative row) (rhs row)) := by
  constructor
  · intro hmember
    refine ⟨(fun column => (point column)⁺ : Fin n → ℚ),
      (fun column => (point column)⁻ : Fin n → ℚ), ?_, ?_, ?_, ?_⟩
    · exact fun column => _root_.posPart_nonneg _
    · exact fun column => _root_.negPart_nonneg _
    · intro column
      exact (_root_.posPart_sub_negPart _).symm
    · intro row
      have hrow := hmember row
      have hproper : ∀ column, (matrix row column).IsProper :=
        fun column => proper_matrix row column
      have hrohn : (rohnProduct matrix (fun column => (point column)⁺)
          (fun column => (point column)⁻) row).lower =
          (rowProduct matrix point row).lower := by
        rw [rowProduct_lower_as_sum matrix point row proper_matrix]
        show (∑ column, (matrix row column).lower * (point column)⁺ -
            ∑ column, (matrix row column).upper * (point column)⁻) =
          ∑ column, (mid (matrix row column) * point column -
            rad (matrix row column) * |point column|)
        rw [← Finset.sum_sub_distrib]
        apply Finset.sum_congr rfl
        intro column _
        rw [lower_eq_mid_sub_rad (matrix row column),
          upper_eq_mid_add_rad (matrix row column)]
        have hdifference := posPart_sub_negPart (point column)
        have hsum := posPart_add_negPart (point column)
        have hidentity :
            (mid (matrix row column) - rad (matrix row column)) * (point column)⁺ -
                (mid (matrix row column) + rad (matrix row column)) * (point column)⁻ =
              mid (matrix row column) * ((point column)⁺ - (point column)⁻) -
                rad (matrix row column) * ((point column)⁺ + (point column)⁻) := by
          ring
        rw [hidentity, hdifference, hsum]
      have hrohn_upper : (rohnProduct matrix (fun column => (point column)⁺)
          (fun column => (point column)⁻) row).upper =
          (rowProduct matrix point row).upper := by
        rw [rowProduct_upper_as_sum matrix point row proper_matrix]
        show (∑ column, (matrix row column).upper * (point column)⁺ -
            ∑ column, (matrix row column).lower * (point column)⁻) =
          ∑ column, (mid (matrix row column) * point column +
            rad (matrix row column) * |point column|)
        rw [← Finset.sum_sub_distrib]
        apply Finset.sum_congr rfl
        intro column _
        rw [lower_eq_mid_sub_rad (matrix row column),
          upper_eq_mid_add_rad (matrix row column)]
        have hdifference := posPart_sub_negPart (point column)
        have hsum := posPart_add_negPart (point column)
        have hidentity :
            (mid (matrix row column) + rad (matrix row column)) * (point column)⁺ -
                (mid (matrix row column) - rad (matrix row column)) * (point column)⁻ =
              mid (matrix row column) * ((point column)⁺ - (point column)⁻) +
                rad (matrix row column) * ((point column)⁺ + (point column)⁻) := by
          ring
        rw [hidentity, hdifference, hsum]
      constructor
      · rw [hrohn]
        exact hrow.1
      · rw [hrohn_upper]
        exact hrow.2
  · rintro ⟨positive, negative, hpositive, hnegative, hdifference, hincluded⟩
    intro row
    have hproper : ∀ column, (matrix row column).IsProper :=
      fun column => proper_matrix row column
    have hmin_nonnegative : ∀ column, 0 ≤ min (positive column) (negative column) :=
      fun column => le_min (hpositive column) (hnegative column)
    have hpositive_part : ∀ column,
        (point column)⁺ = positive column -
          min (positive column) (negative column) := by
      intro column
      rw [hdifference column]
      exact posPart_sub_eq_min _ _ (hpositive column) (hnegative column)
    have hnegative_part : ∀ column,
        (point column)⁻ = negative column -
          min (positive column) (negative column) := by
      intro column
      rw [hdifference column]
      exact negPart_sub_eq_min _ _ (hpositive column) (hnegative column)
    have habsolute : ∀ column, |point column| =
        positive column + negative column -
          2 * min (positive column) (negative column) := by
      intro column
      rw [hdifference column]
      exact abs_sub_eq _ _ (hpositive column) (hnegative column)
    have hupper_bound : (rowProduct matrix point row).upper ≤ (rhs row).upper := by
      have hbound := (hincluded row).2
      rw [rowProduct_upper_as_sum matrix point row proper_matrix]
      have hrohn_upper :
          ∑ column, (mid (matrix row column) * point column +
              rad (matrix row column) * |point column|) =
            (rohnProduct matrix positive negative row).upper -
              2 * ∑ column, rad (matrix row column) *
                min (positive column) (negative column) := by
        show _ = (∑ column, (matrix row column).upper * positive column -
            ∑ column, (matrix row column).lower * negative column) - 2 * _
        rw [← Finset.sum_sub_distrib, Finset.mul_sum, ← Finset.sum_sub_distrib]
        apply Finset.sum_congr rfl
        intro column _
        rw [lower_eq_mid_sub_rad (matrix row column),
          upper_eq_mid_add_rad (matrix row column),
          habsolute column, hdifference column]
        ring
      rw [hrohn_upper]
      have hradius_nonnegative : 0 ≤
          ∑ column, rad (matrix row column) *
            min (positive column) (negative column) := by
        apply Finset.sum_nonneg
        intro column _
        apply mul_nonneg
        · show 0 ≤ ((matrix row column).upper - (matrix row column).lower) / 2
          have hle : (matrix row column).lower ≤ (matrix row column).upper :=
            hproper column
          linarith
        · exact hmin_nonnegative column
      linarith
    have hlower_bound : (rhs row).lower ≤ (rowProduct matrix point row).lower := by
      have hbound := (hincluded row).1
      rw [rowProduct_lower_as_sum matrix point row proper_matrix]
      have hrohn_lower :
          ∑ column, (mid (matrix row column) * point column -
              rad (matrix row column) * |point column|) =
            (rohnProduct matrix positive negative row).lower +
              2 * ∑ column, rad (matrix row column) *
                min (positive column) (negative column) := by
        show _ = (∑ column, (matrix row column).lower * positive column -
            ∑ column, (matrix row column).upper * negative column) + 2 * _
        rw [← Finset.sum_sub_distrib, Finset.mul_sum, ← Finset.sum_add_distrib]
        apply Finset.sum_congr rfl
        intro column _
        rw [lower_eq_mid_sub_rad (matrix row column),
          upper_eq_mid_add_rad (matrix row column),
          habsolute column, hdifference column]
        ring
      rw [hrohn_lower]
      have hradius_nonnegative : 0 ≤
          ∑ column, rad (matrix row column) *
            min (positive column) (negative column) := by
        apply Finset.sum_nonneg
        intro column _
        apply mul_nonneg
        · show 0 ≤ ((matrix row column).upper - (matrix row column).lower) / 2
          have hle : (matrix row column).lower ≤ (matrix row column).upper :=
            hproper column
          linarith
        · exact hmin_nonnegative column
      linarith
    constructor
    · exact hlower_bound
    · exact hupper_bound

/-- Oettli-Prager form of the tolerance solution set (book §6.2): membership is
equivalent to the finite system
`|(mid A) x - mid b| <= rad b - (rad A) |x|`. -/
theorem tolerance_mid_rad_iff {m n : Nat}
    (matrix : Fin (m + 1) → Fin n → Interval) (rhs : Fin (m + 1) → Interval)
    (point : Fin n → ℚ) (proper_matrix : ∀ i j, (matrix i j).IsProper) :
    toleranceMember matrix rhs point ↔
      ∀ row,
        |∑ column, mid (matrix row column) * point column - mid (rhs row)| ≤
          rad (rhs row) -
            ∑ column, rad (matrix row column) * |point column| := by
  have hlower_sum : ∀ row,
      (rowProduct matrix point row).lower =
        (∑ column, mid (matrix row column) * point column) -
          ∑ column, rad (matrix row column) * |point column| := by
    intro row
    rw [rowProduct_lower_as_sum matrix point row proper_matrix,
      Finset.sum_sub_distrib]
  have hupper_sum : ∀ row,
      (rowProduct matrix point row).upper =
        (∑ column, mid (matrix row column) * point column) +
          ∑ column, rad (matrix row column) * |point column| := by
    intro row
    rw [rowProduct_upper_as_sum matrix point row proper_matrix,
      Finset.sum_add_distrib]
  constructor
  · intro hmember row
    have hrow := hmember row
    have hlower := hrow.1
    have hupper := hrow.2
    rw [hlower_sum row, lower_eq_mid_sub_rad (rhs row)] at hlower
    rw [hupper_sum row, upper_eq_mid_add_rad (rhs row)] at hupper
    rw [abs_le]
    constructor <;> linarith
  · intro hbound row
    have hrow := hbound row
    rw [abs_le] at hrow
    constructor
    · rw [hlower_sum row, lower_eq_mid_sub_rad (rhs row)]
      linarith [hrow.1]
    · rw [hupper_sum row, upper_eq_mid_add_rad (rhs row)]
      linarith [hrow.2]


end ToleranceRohn

end IntvalpyKernel
