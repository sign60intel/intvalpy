import kernel.ControllableSet

/-!
Book §5.4: theorem 5.4.1 (Lakaev–Noskov), the linear representation (5.31) of
the controllable solution set.

For an interval matrix `A`, an interval right-hand side `b` and a point `x`,
`x` lies in the controllable solution set
`Ξctl(A, b) = { x | A · x ⊇ b }` exactly when `x = x′ − x′′` with
`x′, x′′ ≥ 0`, `(x′)ᵀ x′′ = 0` and

  A̲x′ − Āx′′ ≤ b̲,      −Āx′ + A̲x′′ ≤ −b̄.

The second inequality is `b̄ ≤ Āx′ − A̲x′′`.  Writing `x⁺ = max{x,0}` and
`x⁻ = max{-x,0}`, the endpoint formulas of the row product are

  (A · x)̲ = A̲x⁺ − Āx⁻,      (A · x)̄ = Āx⁺ − A̲x⁻,

and the complementarity condition forces `x′ = x⁺`, `x′′ = x⁻`.  This file
machine-checks the equivalence over finite rational data and proper interval
matrix entries.  It does not claim emptiness criteria, the NP-hardness of
deciding emptiness, orthant-wise criteria or any binary64/compiled execution.
-/

namespace IntvalpyKernel

namespace LakeevNoskov

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.AeCharacterization
  (rowSum rowSum_lower_eq rowSum_upper_eq)

set_option maxHeartbeats 800000

/-- Positive part of a point vector. -/
def positivePart {n : Nat} (point : Fin n → ℚ) : Fin n → ℚ :=
  fun column => max (point column) 0

/-- Negative part of a point vector. -/
def negativePart {n : Nat} (point : Fin n → ℚ) : Fin n → ℚ :=
  fun column => max (-(point column)) 0

lemma positivePart_nonneg {n : Nat} (point : Fin n → ℚ) :
    ∀ column, 0 ≤ positivePart point column :=
  fun _ => le_max_right _ _

lemma negativePart_nonneg {n : Nat} (point : Fin n → ℚ) :
    ∀ column, 0 ≤ negativePart point column :=
  fun _ => le_max_right _ _

lemma sub_positivePart_negativePart {n : Nat} (point : Fin n → ℚ) :
    point = positivePart point - negativePart point := by
  funext column
  show point column = max (point column) 0 - max (-(point column)) 0
  by_cases h : 0 ≤ point column
  · rw [max_eq_left h, max_eq_right (neg_nonpos.mpr h), sub_zero]
  · have hle : point column ≤ 0 := le_of_lt (lt_of_not_ge h)
    rw [max_eq_right hle, max_eq_left (neg_nonneg.mpr hle), zero_sub, neg_neg]

lemma positivePart_mul_negativePart {n : Nat} (point : Fin n → ℚ)
    (column : Fin n) :
    positivePart point column * negativePart point column = 0 := by
  show max (point column) 0 * max (-(point column)) 0 = 0
  by_cases h : 0 ≤ point column
  · rw [max_eq_left h, max_eq_right (neg_nonpos.mpr h), mul_zero]
  · have hle : point column ≤ 0 := le_of_lt (lt_of_not_ge h)
    rw [max_eq_right hle, max_eq_left (neg_nonneg.mpr hle), zero_mul]

lemma sum_positivePart_mul_negativePart {n : Nat} (point : Fin n → ℚ) :
    ∑ column, positivePart point column * negativePart point column = 0 := by
  apply Finset.sum_eq_zero
  intro column _
  exact positivePart_mul_negativePart point column

/-- The endpoint formula for the lower end of a row product, in terms of the
positive and negative parts of the point. -/
lemma rowSum_lower_pos_neg {n : Nat} (row : Fin n → Interval)
    (point : Fin n → ℚ) (proper : ∀ column, (row column).IsProper) :
    (rowSum row point).lower =
      ∑ column, (row column).lower * positivePart point column
        - ∑ column, (row column).upper * negativePart point column := by
  rw [rowSum_lower_eq, ← Finset.sum_sub_distrib]
  apply Finset.sum_congr rfl
  intro column _
  have hproper := proper column
  by_cases h : 0 ≤ point column
  · rw [min_eq_left (mul_le_mul_of_nonneg_left hproper h)]
    show point column * (row column).lower =
      (row column).lower * max (point column) 0
        - (row column).upper * max (-(point column)) 0
    rw [max_eq_left h, max_eq_right (neg_nonpos.mpr h), mul_zero, sub_zero,
      mul_comm]
  · have hle : point column ≤ 0 := le_of_lt (lt_of_not_ge h)
    rw [min_eq_right (mul_le_mul_of_nonpos_left hproper hle)]
    show point column * (row column).upper =
      (row column).lower * max (point column) 0
        - (row column).upper * max (-(point column)) 0
    rw [max_eq_right hle, max_eq_left (neg_nonneg.mpr hle), mul_zero,
      zero_sub]
    ring

/-- The endpoint formula for the upper end of a row product, in terms of the
positive and negative parts of the point. -/
lemma rowSum_upper_pos_neg {n : Nat} (row : Fin n → Interval)
    (point : Fin n → ℚ) (proper : ∀ column, (row column).IsProper) :
    (rowSum row point).upper =
      ∑ column, (row column).upper * positivePart point column
        - ∑ column, (row column).lower * negativePart point column := by
  rw [rowSum_upper_eq, ← Finset.sum_sub_distrib]
  apply Finset.sum_congr rfl
  intro column _
  have hproper := proper column
  by_cases h : 0 ≤ point column
  · rw [max_eq_right (mul_le_mul_of_nonneg_left hproper h)]
    show point column * (row column).upper =
      (row column).upper * max (point column) 0
        - (row column).lower * max (-(point column)) 0
    rw [max_eq_left h, max_eq_right (neg_nonpos.mpr h), mul_zero, sub_zero,
      mul_comm]
  · have hle : point column ≤ 0 := le_of_lt (lt_of_not_ge h)
    rw [max_eq_left (mul_le_mul_of_nonpos_left hproper hle)]
    show point column * (row column).lower =
      (row column).upper * max (point column) 0
        - (row column).lower * max (-(point column)) 0
    rw [max_eq_right hle, max_eq_left (neg_nonneg.mpr hle), mul_zero,
      zero_sub]
    ring

/-- A nonnegative complementary decomposition `x = x′ − x′′` is the
positive/negative part decomposition. -/
lemma decomposition_unique {n : Nat} {point positive negative : Fin n → ℚ}
    (hpositive : ∀ column, 0 ≤ positive column)
    (hnegative : ∀ column, 0 ≤ negative column)
    (hdecompose : ∀ column, point column = positive column - negative column)
    (hcomplement : ∑ column, positive column * negative column = 0) :
    positive = positivePart point ∧ negative = negativePart point := by
  have hterm : ∀ column, positive column * negative column = 0 := by
    intro column
    have hnonnegative : ∀ index ∈ Finset.univ,
        0 ≤ positive index * negative index :=
      fun index _ => mul_nonneg (hpositive index) (hnegative index)
    exact (Finset.sum_eq_zero_iff_of_nonneg hnonnegative).mp hcomplement
      column (Finset.mem_univ column)
  have hpointwise : ∀ column,
      positive column = max (point column) 0 ∧
        negative column = max (-(point column)) 0 := by
    intro column
    have hpositive_column := hpositive column
    have hnegative_column := hnegative column
    have hdecompose_column := hdecompose column
    rcases mul_eq_zero.mp (hterm column) with hzero | hzero
    · have hnegative_value : negative column = -point column := by linarith
      have hpoint_nonpositive : point column ≤ 0 := by linarith
      exact
        ⟨by rw [hzero, max_eq_right hpoint_nonpositive],
          by rw [hnegative_value,
            max_eq_left (neg_nonneg.mpr hpoint_nonpositive)]⟩
    · have hpositive_value : positive column = point column := by linarith
      have hpoint_nonnegative : 0 ≤ point column := by linarith
      exact
        ⟨by rw [hpositive_value, max_eq_left hpoint_nonnegative],
          by rw [hzero, max_eq_right (neg_nonpos.mpr hpoint_nonnegative)]⟩
  exact ⟨funext (fun column => (hpointwise column).1),
    funext (fun column => (hpointwise column).2)⟩

/-- Theorem 5.4.1 (Lakaev–Noskov): `x` is controllable exactly when it has a
nonnegative complementary decomposition satisfying (5.31). -/
theorem lakeev_noskov_decomposition {m n : Nat}
    (matrix : Fin (m + 1) → Fin n → Interval) (rhs : Fin (m + 1) → Interval)
    (point : Fin n → ℚ) (proper : ∀ i j, (matrix i j).IsProper) :
    (∀ i, Included (rhs i) (rowSum (matrix i) point)) ↔
      ∃ positive negative : Fin n → ℚ,
        (∀ column, 0 ≤ positive column) ∧
        (∀ column, 0 ≤ negative column) ∧
        (∀ column, point column = positive column - negative column) ∧
        (∑ column, positive column * negative column = 0) ∧
        (∀ i, (∑ column, (matrix i column).lower * positive column)
              - (∑ column, (matrix i column).upper * negative column)
              ≤ (rhs i).lower) ∧
        (∀ i, (rhs i).upper
              ≤ (∑ column, (matrix i column).upper * positive column)
              - (∑ column, (matrix i column).lower * negative column)) := by
  constructor
  · intro member
    refine ⟨positivePart point, negativePart point, positivePart_nonneg point,
      negativePart_nonneg point, ?_, ?_, ?_, ?_⟩
    · intro column
      have := congrFun (sub_positivePart_negativePart point) column
      simpa using this
    · exact sum_positivePart_mul_negativePart point
    · intro i
      have hlower := (member i).1
      rw [rowSum_lower_pos_neg (matrix i) point (fun column => proper i column)]
        at hlower
      exact hlower
    · intro i
      have hupper := (member i).2
      rw [rowSum_upper_pos_neg (matrix i) point (fun column => proper i column)]
        at hupper
      exact hupper
  · rintro ⟨positive, negative, hpositive, hnegative, hdecompose,
      hcomplement, hlower, hupper⟩
    have unique := decomposition_unique hpositive hnegative hdecompose
      hcomplement
    rw [unique.1, unique.2] at hlower hupper
    intro i
    constructor
    · rw [rowSum_lower_pos_neg (matrix i) point (fun column => proper i column)]
      exact hlower i
    · rw [rowSum_upper_pos_neg (matrix i) point (fun column => proper i column)]
      exact hupper i

end LakeevNoskov

end IntvalpyKernel
