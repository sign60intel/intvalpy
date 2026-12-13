import kernel.ToleranceRowVertex

/-!
Book §6.7: theorem 6.7.1, the formula for the radius of the solution box.

For a center `y ∈ Ξtol(A, b)` the book defines

`r = min_i min_{A ∈ vert A} ( rad b_i - |mid b_i - Σ_j a_ij y_j| ) / ( Σ_j |a_ij| )`

and proves that `r ≥ 0` and that the box `U = y + r e`
(`e = ([-1, 1], …, [-1, 1])`) is contained in `Ξtol(A, b)`.

The minimum over the vertex matrices only depends on the corresponding row,
so this file uses the equivalent row-vertex form: the index set is a pair of a
row and a sign mask, and the vertex row is `maskVertex` (upper endpoint where
the mask is true, lower endpoint otherwise).  This is a finite rational slice:
the book's real-valued formulation, the numerical optimization of `r`, the
weighted variant with a scaling vector `w`, the Neumaier and Shaydurov
procedures (tables 6.2 and 6.3), optimal center choice and any
binary64/compiled execution are not claimed.
-/

namespace IntvalpyKernel

namespace ToleranceBoxRadius

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.ToleranceFunctional
open _root_.IntvalpyKernel.ToleranceRowVertex

set_option maxHeartbeats 800000

/-- Vertex row selected by a sign mask: upper endpoint for a true bit and
lower endpoint otherwise. -/
def maskVertex {n : Nat} (row : Fin n → Interval) (mask : Fin n → Bool) : Fin n → ℚ :=
  fun column => if mask column then (row column).upper else (row column).lower

lemma isVertexRow_maskVertex {n : Nat} (row : Fin n → Interval) (mask : Fin n → Bool) :
    IsVertexRow row (maskVertex row mask) := by
  intro column
  unfold maskVertex
  by_cases hbit : mask column
  · rw [ite_eq_left hbit]
    exact Or.inr rfl
  · rw [ite_eq_right hbit]
    exact Or.inl rfl

lemma exists_mask_eq_of_isVertexRow {n : Nat} {row : Fin n → Interval}
    {vertex : Fin n → ℚ} (hvertex : IsVertexRow row vertex) :
    ∃ mask : Fin n → Bool, maskVertex row mask = vertex := by
  refine ⟨fun column => decide (vertex column = (row column).upper), ?_⟩
  funext column
  show (if decide (vertex column = (row column).upper) then
      (row column).upper else (row column).lower) = vertex column
  rcases hvertex column with hlower | hupper
  · rcases eq_or_ne (vertex column) ((row column).upper) with hequal | hne
    · rw [hequal]
      simp
    · rw [hlower] at hne ⊢
      simp [hne]
  · rw [hupper]
    simp

/-- One term of the book's radius formula (6.31) for a row and a vertex row. -/
def vertexTerm {m n : Nat} (matrix : Fin (m + 1) → Fin n → Interval)
    (rhs : Fin (m + 1) → Interval) (center : Fin n → ℚ)
    (index : Fin (m + 1) × (Fin n → Bool)) : ℚ :=
  (rad (rhs index.1) -
      |mid (rhs index.1) -
        ∑ column, maskVertex (matrix index.1) index.2 column * center column|) /
    ∑ column, |maskVertex (matrix index.1) index.2 column|

/-- The book's box radius (6.31) as the minimum of `vertexTerm` over all rows
and all vertex rows of that row. -/
def boxRadius {m n : Nat} (matrix : Fin (m + 1) → Fin n → Interval)
    (rhs : Fin (m + 1) → Interval) (center : Fin n → ℚ) : ℚ :=
  Finset.univ.inf' Finset.univ_nonempty (vertexTerm matrix rhs center)

/-- Key estimate: a point of the box `|x_j - y_j| ≤ r` differs from the center
on any vertex row by at most `r` times the row magnitude. -/
lemma abs_sum_mul_sub_le {n : Nat}
    (center point : Fin n → ℚ) (radius : ℚ) (vertex : Fin n → ℚ)
    (hpoint : ∀ column, |point column - center column| ≤ radius) :
    |∑ column, vertex column * (point column - center column)| ≤
      radius * ∑ column, |vertex column| := by
  calc |∑ column, vertex column * (point column - center column)|
      ≤ ∑ column, |vertex column * (point column - center column)| :=
        Finset.abs_sum_le_sum_abs _ _
    _ = ∑ column, |vertex column| * |point column - center column| := by
        apply Finset.sum_congr rfl
        intro column _
        rw [abs_mul]
    _ ≤ ∑ column, |vertex column| * radius := by
        apply Finset.sum_le_sum
        intro column _
        exact mul_le_mul_of_nonneg_left (hpoint column) (abs_nonneg _)
    _ = radius * ∑ column, |vertex column| := by
        rw [Finset.mul_sum]
        apply Finset.sum_congr rfl
        intro column _
        ring

lemma le_add_abs_sub (value base : ℚ) : base ≤ value + |base - value| := by
  have hle := le_abs_self (base - value)
  linarith

lemma sub_abs_sub_le (value base : ℚ) : value - |base - value| ≤ base := by
  have hle := neg_abs_le (base - value)
  linarith

/-- Theorem 6.7.1: for a center `y ∈ Ξtol(A, b)` the radius (6.31) is
nonnegative and the box `y + r e` is contained in the tolerance solution set. -/
theorem tolerance_member_box_vertex_radius {m n : Nat}
    (matrix : Fin (m + 1) → Fin n → Interval) (rhs : Fin (m + 1) → Interval)
    (center : Fin n → ℚ) (proper_matrix : ∀ i j, (matrix i j).IsProper)
    (hcenter : toleranceMember matrix rhs center) :
    0 ≤ boxRadius matrix rhs center ∧
      ∀ point, (∀ column, |point column - center column| ≤
          boxRadius matrix rhs center) →
        toleranceMember matrix rhs point := by
  classical
  have hterm : ∀ index : Fin (m + 1) × (Fin n → Bool),
      boxRadius matrix rhs center ≤ vertexTerm matrix rhs center index :=
    fun index => Finset.inf'_le _ (Finset.mem_univ index)
  have hcenter_row : ∀ row vertex, IsVertexRow (matrix row) vertex →
      (rhs row).lower ≤ ∑ column, vertex column * center column ∧
        ∑ column, vertex column * center column ≤ (rhs row).upper :=
    (tolerance_row_vertex_iff matrix rhs center proper_matrix).mp hcenter
  have hcenter_abs : ∀ row vertex, IsVertexRow (matrix row) vertex →
      |mid (rhs row) - ∑ column, vertex column * center column| ≤ rad (rhs row) := by
    intro row vertex hvertex
    have hbounds := hcenter_row row vertex hvertex
    have hlower := lower_eq_mid_sub_rad (rhs row)
    have hupper := upper_eq_mid_add_rad (rhs row)
    rw [abs_le]
    constructor <;> linarith [hbounds.1, hbounds.2]
  constructor
  · apply Finset.le_inf'
    intro index _
    apply div_nonneg
    · have hbounds := hcenter_abs index.1 (maskVertex (matrix index.1) index.2)
        (isVertexRow_maskVertex _ _)
      linarith
    · exact Finset.sum_nonneg (fun column _ => abs_nonneg _)
  · intro point hpoint
    rw [tolerance_row_vertex_iff matrix rhs point proper_matrix]
    intro row vertex hvertex
    obtain ⟨mask, hmask⟩ := exists_mask_eq_of_isVertexRow hvertex
    have hterm_row :
        boxRadius matrix rhs center ≤
          (rad (rhs row) -
            |mid (rhs row) -
              ∑ column, maskVertex (matrix row) mask column * center column|) /
            ∑ column, |maskVertex (matrix row) mask column| :=
      hterm (row, mask)
    have hcenter_abs_row := hcenter_abs row (maskVertex (matrix row) mask)
      (isVertexRow_maskVertex _ _)
    have hbounds := hcenter_row row (maskVertex (matrix row) mask)
      (isVertexRow_maskVertex _ _)
    rw [hmask] at hterm_row hcenter_abs_row hbounds
    have hsum_nonneg : 0 ≤ ∑ column, |vertex column| :=
      Finset.sum_nonneg (fun column _ => abs_nonneg _)
    have hradius_product : boxRadius matrix rhs center * ∑ column, |vertex column| ≤
        rad (rhs row) - |mid (rhs row) - ∑ column, vertex column * center column| := by
      rcases eq_or_lt_of_le hsum_nonneg with hzero | hpositive
      · rw [← hzero, mul_zero]
        linarith
      · have hcancel : ((rad (rhs row) -
            |mid (rhs row) - ∑ column, vertex column * center column|) /
            ∑ column, |vertex column|) * ∑ column, |vertex column| =
            rad (rhs row) -
              |mid (rhs row) - ∑ column, vertex column * center column| :=
          div_mul_cancel₀ _ (ne_of_gt hpositive)
        calc boxRadius matrix rhs center * ∑ column, |vertex column|
            ≤ ((rad (rhs row) -
                |mid (rhs row) - ∑ column, vertex column * center column|) /
                ∑ column, |vertex column|) * ∑ column, |vertex column| :=
              mul_le_mul_of_nonneg_right hterm_row hsum_nonneg
          _ = _ := hcancel
    have hdeviation : |∑ column, vertex column * (point column - center column)| ≤
        rad (rhs row) -
          |mid (rhs row) - ∑ column, vertex column * center column| :=
      le_trans (abs_sum_mul_sub_le center point _ vertex hpoint) hradius_product
    have hsplit : ∑ column, vertex column * point column =
        ∑ column, vertex column * center column +
          ∑ column, vertex column * (point column - center column) := by
      rw [← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl
      intro column _
      ring
    constructor
    · have hlow := le_add_abs_sub (∑ column, vertex column * center column)
        (mid (rhs row))
      have hbase := lower_eq_mid_sub_rad (rhs row)
      have hz := neg_abs_le
        (∑ column, vertex column * (point column - center column))
      rw [hsplit]
      linarith
    · have hup := sub_abs_sub_le (∑ column, vertex column * center column)
        (mid (rhs row))
      have hbase := upper_eq_mid_add_rad (rhs row)
      have hz := le_abs_self
        (∑ column, vertex column * (point column - center column))
      rw [hsplit]
      linarith

end ToleranceBoxRadius

end IntvalpyKernel
