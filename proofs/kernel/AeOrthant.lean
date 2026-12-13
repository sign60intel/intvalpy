import kernel.AeCharacterization
import kernel.ToleranceRowVertex

/-!
Book §5.2: the intersection of an AE solution set with an orthant is convex
(part of theorem 5.2.5).

For a sign vector `σ` the orthant of `σ` is the set of points whose `j`-th
coordinate is nonnegative when `σ j` is true and nonpositive otherwise.  On a
fixed orthant every endpoint of an interval row product is a *linear*
function of the point (`Σ_j (σ j ? a_j.lower : a_j.upper) x_j` for the lower
endpoint, and the mirror choice for the upper one).  Therefore the inclusion

`A∀ x − b∀ ⊆ b∃ − A∃ x`

is a finite system of linear inequalities on the orthant, and its solution
set is convex.  This file machine-checks that convexity over finite rational
data and proper intervals.  The vertex characterization of theorem 5.2.5
(vertices are solutions of point systems formed by vertex equations or
coordinate hyperplanes), polyhedral algorithms and any binary64/compiled
execution are not claimed.
-/

namespace IntvalpyKernel

namespace AeOrthant

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalNormCore (mag)
open _root_.IntvalpyKernel.ToleranceFunctional (mid rad)
open _root_.IntvalpyKernel.AeCharacterization (rowSum rowSum_lower_eq rowSum_upper_eq)
open _root_.IntvalpyKernel.ToleranceRowVertex (min_mul_eq max_mul_eq)

set_option maxHeartbeats 800000

/-- Membership in the orthant selected by a sign vector. -/
def Orthant {n : Nat} (sign : Fin n → Bool) (point : Fin n → ℚ) : Prop :=
  ∀ column, (sign column = true → 0 ≤ point column) ∧
    (sign column = false → point column ≤ 0)

/-- The convex combination used in the convexity statements. -/
def combination {n : Nat} (left right : Fin n → ℚ) (weight : ℚ) : Fin n → ℚ :=
  fun column => weight * left column + (1 - weight) * right column

lemma orthant_combination {n : Nat} {sign : Fin n → Bool}
    {left right : Fin n → ℚ} {weight : ℚ} (hleft : Orthant sign left)
    (hright : Orthant sign right) (hweight : 0 ≤ weight) (hle : weight ≤ 1) :
    Orthant sign (combination left right weight) := by
  intro column
  have hleft_column := hleft column
  have hright_column := hright column
  have hcomplement : 0 ≤ 1 - weight := by linarith
  constructor
  · intro htrue
    have := hleft_column.1 htrue
    have := hright_column.1 htrue
    unfold combination
    nlinarith
  · intro hfalse
    have := hleft_column.2 hfalse
    have := hright_column.2 hfalse
    unfold combination
    nlinarith

lemma min_mul_orthant_nonneg {lower upper value : ℚ} (proper : lower ≤ upper)
    (nonnegative : 0 ≤ value) :
    min (value * lower) (value * upper) = lower * value := by
  rw [min_eq_left (mul_le_mul_of_nonneg_left proper nonnegative), mul_comm]

lemma min_mul_orthant_nonpos {lower upper value : ℚ} (proper : lower ≤ upper)
    (nonpositive : value ≤ 0) :
    min (value * lower) (value * upper) = upper * value := by
  rw [min_eq_right (mul_le_mul_of_nonpos_left proper nonpositive), mul_comm]

lemma max_mul_orthant_nonneg {lower upper value : ℚ} (proper : lower ≤ upper)
    (nonnegative : 0 ≤ value) :
    max (value * lower) (value * upper) = upper * value := by
  rw [max_eq_right (mul_le_mul_of_nonneg_left proper nonnegative), mul_comm]

lemma max_mul_orthant_nonpos {lower upper value : ℚ} (proper : lower ≤ upper)
    (nonpositive : value ≤ 0) :
    max (value * lower) (value * upper) = lower * value := by
  rw [max_eq_left (mul_le_mul_of_nonpos_left proper nonpositive), mul_comm]

lemma rowSum_lower_on_orthant {n : Nat} (row : Fin n → Interval)
    (point : Fin n → ℚ) (sign : Fin n → Bool) (orthant : Orthant sign point)
    (proper : ∀ column, (row column).IsProper) :
    (rowSum row point).lower =
      ∑ column, (if sign column then (row column).lower else (row column).upper) *
        point column := by
  rw [rowSum_lower_eq]
  apply Finset.sum_congr rfl
  intro column _
  have hsign := orthant column
  have hproper := proper column
  by_cases htrue : sign column = true
  · rw [ite_eq_left htrue,
      min_mul_orthant_nonneg hproper (hsign.1 htrue)]
  · rw [ite_eq_right htrue]
    have hnonpositive : point column ≤ 0 := by
      cases hvalue : sign column
      · exact hsign.2 hvalue
      · exact absurd hvalue htrue
    exact min_mul_orthant_nonpos hproper hnonpositive

lemma rowSum_upper_on_orthant {n : Nat} (row : Fin n → Interval)
    (point : Fin n → ℚ) (sign : Fin n → Bool) (orthant : Orthant sign point)
    (proper : ∀ column, (row column).IsProper) :
    (rowSum row point).upper =
      ∑ column, (if sign column then (row column).upper else (row column).lower) *
        point column := by
  rw [rowSum_upper_eq]
  apply Finset.sum_congr rfl
  intro column _
  have hsign := orthant column
  have hproper := proper column
  by_cases htrue : sign column = true
  · rw [ite_eq_left htrue,
      max_mul_orthant_nonneg hproper (hsign.1 htrue)]
  · rw [ite_eq_right htrue]
    have hnonpositive : point column ≤ 0 := by
      cases hvalue : sign column
      · exact hsign.2 hvalue
      · exact absurd hvalue htrue
    exact max_mul_orthant_nonpos hproper hnonpositive

lemma rowSum_combination_lower {n : Nat} (row : Fin n → Interval)
    (sign : Fin n → Bool) (proper : ∀ column, (row column).IsProper)
    {left right : Fin n → ℚ} (hleft : Orthant sign left)
    (hright : Orthant sign right) {weight : ℚ} (hweight : 0 ≤ weight)
    (hle : weight ≤ 1) :
    (rowSum row (combination left right weight)).lower =
      weight * (rowSum row left).lower + (1 - weight) * (rowSum row right).lower := by
  have hcombination := orthant_combination hleft hright hweight hle
  rw [rowSum_lower_on_orthant row _ sign hcombination proper,
    rowSum_lower_on_orthant row left sign hleft proper,
    rowSum_lower_on_orthant row right sign hright proper]
  rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro column _
  unfold combination
  ring

lemma rowSum_combination_upper {n : Nat} (row : Fin n → Interval)
    (sign : Fin n → Bool) (proper : ∀ column, (row column).IsProper)
    {left right : Fin n → ℚ} (hleft : Orthant sign left)
    (hright : Orthant sign right) {weight : ℚ} (hweight : 0 ≤ weight)
    (hle : weight ≤ 1) :
    (rowSum row (combination left right weight)).upper =
      weight * (rowSum row left).upper + (1 - weight) * (rowSum row right).upper := by
  have hcombination := orthant_combination hleft hright hweight hle
  rw [rowSum_upper_on_orthant row _ sign hcombination proper,
    rowSum_upper_on_orthant row left sign hleft proper,
    rowSum_upper_on_orthant row right sign hright proper]
  rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro column _
  unfold combination
  ring

/-- Theorem 5.2.5 (convexity part): the intersection of the AE solution set
with an orthant is convex. -/
theorem ae_orthant_convex {m n : Nat}
    (aAll aExist : Fin m → Fin n → Interval) (bAll bExist : Fin m → Interval)
    (sign : Fin n → Bool)
    (properAll : ∀ row column, (aAll row column).IsProper)
    (properExist : ∀ row column, (aExist row column).IsProper) :
    ∀ left, Orthant sign left →
      (∀ row, Included (sub (rowSum (aAll row) left) (bAll row))
        (sub (bExist row) (rowSum (aExist row) left))) →
      ∀ right, Orthant sign right →
        (∀ row, Included (sub (rowSum (aAll row) right) (bAll row))
          (sub (bExist row) (rowSum (aExist row) right))) →
        ∀ weight : ℚ, 0 ≤ weight → weight ≤ 1 →
          Orthant sign (combination left right weight) ∧
            ∀ row, Included
              (sub (rowSum (aAll row) (combination left right weight)) (bAll row))
              (sub (bExist row)
                (rowSum (aExist row) (combination left right weight))) := by
  intro left hleft hleft_row right hright hright_row weight hweight hle
  refine ⟨orthant_combination hleft hright hweight hle, ?_⟩
  intro row
  have hlower_all := rowSum_combination_lower (aAll row) sign
    (properAll row) hleft hright hweight hle
  have hupper_all := rowSum_combination_upper (aAll row) sign
    (properAll row) hleft hright hweight hle
  have hlower_exist := rowSum_combination_lower (aExist row) sign
    (properExist row) hleft hright hweight hle
  have hupper_exist := rowSum_combination_upper (aExist row) sign
    (properExist row) hleft hright hweight hle
  have hleft_bounds := hleft_row row
  have hright_bounds := hright_row row
  have hleft_low : (bExist row).lower - (rowSum (aExist row) left).upper ≤
      (rowSum (aAll row) left).lower - (bAll row).upper := hleft_bounds.1
  have hleft_up : (rowSum (aAll row) left).upper - (bAll row).lower ≤
      (bExist row).upper - (rowSum (aExist row) left).lower := hleft_bounds.2
  have hright_low : (bExist row).lower - (rowSum (aExist row) right).upper ≤
      (rowSum (aAll row) right).lower - (bAll row).upper := hright_bounds.1
  have hright_up : (rowSum (aAll row) right).upper - (bAll row).lower ≤
      (bExist row).upper - (rowSum (aExist row) right).lower := hright_bounds.2
  constructor
  · show (bExist row).lower -
        (rowSum (aExist row) (combination left right weight)).upper ≤
      (rowSum (aAll row) (combination left right weight)).lower - (bAll row).upper
    rw [hlower_all, hupper_exist]
    nlinarith [hleft_low, hright_low]
  · show (rowSum (aAll row) (combination left right weight)).upper -
        (bAll row).lower ≤
      (bExist row).upper -
        (rowSum (aExist row) (combination left right weight)).lower
    rw [hupper_all, hlower_exist]
    nlinarith [hleft_up, hright_up]

end AeOrthant

end IntvalpyKernel
