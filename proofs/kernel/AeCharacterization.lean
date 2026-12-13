import kernel.Basic
import kernel.IntervalNormCore
import kernel.ToleranceFunctional
import kernel.BranchAndBoundBounds

/-!
Book §5.2: exact range of an interval row times a point vector.

For a proper rational interval row `a` and a point `x`, the interval product
`Σ_j a_j x_j` evaluated with the endpoint formula is exactly the set of
values `Σ_j â_j x_j` over all `â_j ∈ a_j`.  This is the core of the
Oettli/Oettli-Prager-type characterizations of AE solution sets (theorem
5.2.2 of the book): the interval matrix product at a point vector is exact.
-/

namespace IntvalpyKernel

namespace AeCharacterization

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalNormCore (mag)
open _root_.IntvalpyKernel.ToleranceFunctional
  (pointInterval standardLower_pointInterval standardUpper_pointInterval)
open _root_.IntvalpyKernel.BranchAndBoundBounds
  (lowerVertex upperVertex lowerVertex_member upperVertex_member
    lowerVertex_attains upperVertex_attains mul_bounds)

set_option maxHeartbeats 800000

/-- Endpointwise interval row times a point vector. -/
def rowSum {n : Nat} (row : Fin n → Interval) (point : Fin n → ℚ) : Interval where
  lower := ∑ column, (irMul (row column) (pointInterval (point column))).lower
  upper := ∑ column, (irMul (row column) (pointInterval (point column))).upper

lemma rowSum_lower_eq {n : Nat} (row : Fin n → Interval) (point : Fin n → ℚ) :
    (rowSum row point).lower =
      ∑ column, min (point column * (row column).lower)
        (point column * (row column).upper) := by
  show (∑ column, (irMul (row column) (pointInterval (point column))).lower) = _
  apply Finset.sum_congr rfl
  intro column _
  show standardLower (row column) (pointInterval (point column)) = _
  rw [standardLower_pointInterval]
  simp only [mul_comm]

lemma rowSum_upper_eq {n : Nat} (row : Fin n → Interval) (point : Fin n → ℚ) :
    (rowSum row point).upper =
      ∑ column, max (point column * (row column).lower)
        (point column * (row column).upper) := by
  show (∑ column, (irMul (row column) (pointInterval (point column))).upper) = _
  apply Finset.sum_congr rfl
  intro column _
  show standardUpper (row column) (pointInterval (point column)) = _
  rw [standardUpper_pointInterval]
  simp only [mul_comm]

lemma linear_sum_bounds_holds {n : Nat} (box : Fin n → Interval)
    (coefficient point : Fin n → ℚ)
    (member : ∀ index, (box index).lower ≤ point index ∧
      point index ≤ (box index).upper) :
    ∑ index, min (coefficient index * (box index).lower)
        (coefficient index * (box index).upper) ≤
      ∑ index, coefficient index * point index ∧
    ∑ index, coefficient index * point index ≤
      ∑ index, max (coefficient index * (box index).lower)
        (coefficient index * (box index).upper) := by
  constructor
  · apply Finset.sum_le_sum
    intro index _
    exact (mul_bounds _ _ _ _ (member index).1 (member index).2).1
  · apply Finset.sum_le_sum
    intro index _
    exact (mul_bounds _ _ _ _ (member index).1 (member index).2).2

lemma convex_member {n : Nat} {box : Fin n → Interval} {left right : Fin n → ℚ}
    {weight : ℚ} (hweight_nonneg : 0 ≤ weight) (hweight_le : weight ≤ 1)
    (hleft : ∀ index, (box index).lower ≤ left index ∧ left index ≤ (box index).upper)
    (hright : ∀ index, (box index).lower ≤ right index ∧ right index ≤ (box index).upper) :
    ∀ index,
      (box index).lower ≤
        (1 - weight) * left index + weight * right index ∧
      (1 - weight) * left index + weight * right index ≤ (box index).upper := by
  intro index
  have hleft' := hleft index
  have hright' := hright index
  have hcomplement : 0 ≤ 1 - weight := by linarith
  constructor
  · have h1 : (1 - weight) * (box index).lower ≤ (1 - weight) * left index :=
      mul_le_mul_of_nonneg_left hleft'.1 hcomplement
    have h2 : weight * (box index).lower ≤ weight * right index :=
      mul_le_mul_of_nonneg_left hright'.1 hweight_nonneg
    nlinarith
  · have h1 : (1 - weight) * left index ≤ (1 - weight) * (box index).upper :=
      mul_le_mul_of_nonneg_left hleft'.2 hcomplement
    have h2 : weight * right index ≤ weight * (box index).upper :=
      mul_le_mul_of_nonneg_left hright'.2 hweight_nonneg
    linarith

/-- Exact range: every value of the interval row product is attained by some
point row inside the interval row. -/
theorem rowSum_mem_iff {n : Nat} (row : Fin n → Interval) (point : Fin n → ℚ)
    (proper : ∀ column, (row column).IsProper) (value : ℚ) :
    (∃ entry : Fin n → ℚ,
        (∀ column, (row column).lower ≤ entry column ∧
          entry column ≤ (row column).upper) ∧
        ∑ column, entry column * point column = value) ↔
      (rowSum row point).lower ≤ value ∧ value ≤ (rowSum row point).upper := by
  constructor
  · rintro ⟨entry, hmember, rfl⟩
    have hbounds := linear_sum_bounds_holds row point entry hmember
    rw [rowSum_lower_eq, rowSum_upper_eq]
    constructor
    · calc ∑ column, min (point column * (row column).lower)
            (point column * (row column).upper)
          ≤ ∑ column, point column * entry column := hbounds.1
        _ = ∑ column, entry column * point column := by
            apply Finset.sum_congr rfl
            intro column _
            ring
    · calc ∑ column, entry column * point column
          = ∑ column, point column * entry column := by
            apply Finset.sum_congr rfl
            intro column _
            ring
        _ ≤ ∑ column, max (point column * (row column).lower)
            (point column * (row column).upper) := hbounds.2
  · rintro ⟨hlower, hupper⟩
    have hmin : ∀ index, (row index).lower ≤ lowerVertex row point index ∧
        lowerVertex row point index ≤ (row index).upper :=
      lowerVertex_member row point proper
    have hmax : ∀ index, (row index).lower ≤ upperVertex row point index ∧
        upperVertex row point index ≤ (row index).upper :=
      upperVertex_member row point proper
    have hmin_value : ∑ column, lowerVertex row point column * point column =
        ∑ column, min (point column * (row column).lower)
          (point column * (row column).upper) := by
      rw [← lowerVertex_attains row point proper]
      apply Finset.sum_congr rfl
      intro column _
      ring
    have hmax_value : ∑ column, upperVertex row point column * point column =
        ∑ column, max (point column * (row column).lower)
          (point column * (row column).upper) := by
      rw [← upperVertex_attains row point proper]
      apply Finset.sum_congr rfl
      intro column _
      ring
    rw [rowSum_lower_eq] at hlower
    rw [rowSum_upper_eq] at hupper
    rw [← hmin_value] at hlower
    rw [← hmax_value] at hupper
    have horder : ∑ column, lowerVertex row point column * point column ≤
        ∑ column, upperVertex row point column * point column := by
      rw [hmin_value, hmax_value]
      exact Finset.sum_le_sum (fun column _ => min_le_max)
    by_cases hdegenerate : ∑ column, upperVertex row point column * point column =
        ∑ column, lowerVertex row point column * point column
    · refine ⟨lowerVertex row point, hmin, ?_⟩
      linarith
    · have hgap : 0 < ∑ column, upperVertex row point column * point column -
          ∑ column, lowerVertex row point column * point column :=
        sub_pos.mpr (lt_of_le_of_ne horder (fun h => hdegenerate h.symm))
      set weight : ℚ := (value - ∑ column, lowerVertex row point column * point column) /
        (∑ column, upperVertex row point column * point column -
          ∑ column, lowerVertex row point column * point column) with hweight_def
      have hweight_nonneg : 0 ≤ weight := div_nonneg (by linarith) (le_of_lt hgap)
      have hweight_le : weight ≤ 1 := by
        rw [hweight_def, div_le_one (by linarith)]
        linarith
      refine ⟨fun column => (1 - weight) * lowerVertex row point column +
          weight * upperVertex row point column, ?_, ?_⟩
      · exact convex_member hweight_nonneg hweight_le hmin hmax
      · calc ∑ column, ((1 - weight) * lowerVertex row point column +
              weight * upperVertex row point column) * point column
            = (1 - weight) * (∑ column, lowerVertex row point column * point column) +
                weight * (∑ column, upperVertex row point column * point column) := by
                rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
                apply Finset.sum_congr rfl
                intro column _
                ring
          _ = value := by
                rw [hweight_def]
                field_simp
                ring

/-- Entrywise membership of a point matrix in an interval matrix. -/
def MatrixMember {m n : Nat} (outer : Fin m → Fin n → Interval)
    (inner : Fin m → Fin n → ℚ) : Prop :=
  ∀ row column, (outer row column).lower ≤ inner row column ∧
    inner row column ≤ (outer row column).upper

/-- Entrywise membership of a point vector in an interval vector. -/
def VectorMember {m : Nat} (outer : Fin m → Interval) (inner : Fin m → ℚ) : Prop :=
  ∀ row, (outer row).lower ≤ inner row ∧ inner row ≤ (outer row).upper

lemma rowSum_bounds_of {n : Nat} {row : Fin n → Interval} {point entry : Fin n → ℚ}
    (hmember : ∀ column, (row column).lower ≤ entry column ∧
      entry column ≤ (row column).upper) :
    (rowSum row point).lower ≤ ∑ column, entry column * point column ∧
      ∑ column, entry column * point column ≤ (rowSum row point).upper := by
  have hbounds := linear_sum_bounds_holds row point entry hmember
  rw [rowSum_lower_eq, rowSum_upper_eq]
  constructor
  · calc ∑ column, min (point column * (row column).lower)
          (point column * (row column).upper)
        ≤ ∑ column, point column * entry column := hbounds.1
      _ = ∑ column, entry column * point column := by
          apply Finset.sum_congr rfl
          intro column _
          ring
  · calc ∑ column, entry column * point column
        = ∑ column, point column * entry column := by
          apply Finset.sum_congr rfl
          intro column _
          ring
      _ ≤ ∑ column, max (point column * (row column).lower)
          (point column * (row column).upper) := hbounds.2

lemma rowSum_proper {n : Nat} (row : Fin n → Interval) (point : Fin n → ℚ) :
    (rowSum row point).IsProper := by
  show (rowSum row point).lower ≤ (rowSum row point).upper
  rw [rowSum_lower_eq, rowSum_upper_eq]
  exact Finset.sum_le_sum (fun column _ => min_le_max)
/-- The one-row form of theorem 5.2.2: the quantified AE membership predicate
for a single equation is equivalent to the interval inclusion of the row
products. -/
theorem ae_row_characterization {n : Nat}
    (aAll aExist : Fin n → Interval) (bAll bExist : Interval)
    (point : Fin n → ℚ)
    (properAll : ∀ column, (aAll column).IsProper)
    (properExist : ∀ column, (aExist column).IsProper)
    (properBAll : bAll.IsProper) (properBExist : bExist.IsProper) :
    (∀ (am : Fin n → ℚ) (bm : ℚ),
        (∀ column, (aAll column).lower ≤ am column ∧
          am column ≤ (aAll column).upper) →
        bAll.lower ≤ bm → bm ≤ bAll.upper →
        ∃ (ae : Fin n → ℚ) (be : ℚ),
          (∀ column, (aExist column).lower ≤ ae column ∧
            ae column ≤ (aExist column).upper) ∧
          bExist.lower ≤ be ∧ be ≤ bExist.upper ∧
          (∑ column, (am column + ae column) * point column) = bm + be) ↔
      Included (sub (rowSum aAll point) bAll) (sub bExist (rowSum aExist point)) := by
  have hall_member := rowSum_mem_iff aAll point properAll
  have hexist_member := rowSum_mem_iff aExist point properExist
  have hBAll : bAll.lower ≤ bAll.upper := properBAll
  have hBExist : bExist.lower ≤ bExist.upper := properBExist
  constructor
  · intro hpredicate
    constructor
    · -- lower endpoint
      show bExist.lower - (rowSum aExist point).upper ≤
        (rowSum aAll point).lower - bAll.upper
      have hindex : (rowSum aAll point).lower ≤ (rowSum aAll point).lower ∧
          (rowSum aAll point).lower ≤ (rowSum aAll point).upper :=
        ⟨le_rfl, rowSum_proper aAll point⟩
      obtain ⟨am, ham, ham_value⟩ := (hall_member _).mpr hindex
      obtain ⟨ae, be, hae, hbe_low, hbe_up, hequal⟩ :=
        hpredicate am bAll.upper ham hBAll le_rfl
      have hexist := rowSum_bounds_of (row := aExist) (point := point) hae
      have hsplit : ∑ column, (am column + ae column) * point column =
          ∑ column, am column * point column +
            ∑ column, ae column * point column := by
        rw [← Finset.sum_add_distrib]
        apply Finset.sum_congr rfl
        intro column _
        ring
      have htarget : (rowSum aAll point).lower - bAll.upper =
          be - ∑ column, ae column * point column := by linarith
      rw [htarget]
      linarith [hexist.2]
    · -- upper endpoint
      show (rowSum aAll point).upper - bAll.lower ≤
        bExist.upper - (rowSum aExist point).lower
      have hindex : (rowSum aAll point).lower ≤ (rowSum aAll point).upper ∧
          (rowSum aAll point).upper ≤ (rowSum aAll point).upper :=
        ⟨rowSum_proper aAll point, le_rfl⟩
      obtain ⟨am, ham, ham_value⟩ := (hall_member _).mpr hindex
      obtain ⟨ae, be, hae, hbe_low, hbe_up, hequal⟩ :=
        hpredicate am bAll.lower ham le_rfl hBAll
      have hexist := rowSum_bounds_of (row := aExist) (point := point) hae
      have hsplit : ∑ column, (am column + ae column) * point column =
          ∑ column, am column * point column +
            ∑ column, ae column * point column := by
        rw [← Finset.sum_add_distrib]
        apply Finset.sum_congr rfl
        intro column _
        ring
      have htarget : (rowSum aAll point).upper - bAll.lower =
          be - ∑ column, ae column * point column := by linarith
      rw [htarget]
      linarith [hexist.1]
  · intro hinclusion am bm ham hbm_low hbm_up
    have hsum_bounds := rowSum_bounds_of (row := aAll) (point := point) ham
    have hz_low : (sub (rowSum aAll point) bAll).lower ≤
        ∑ column, am column * point column - bm := by
      show (rowSum aAll point).lower - bAll.upper ≤ _
      linarith [hsum_bounds.1, hbm_up]
    have hz_up : ∑ column, am column * point column - bm ≤
        (sub (rowSum aAll point) bAll).upper := by
      show _ ≤ (rowSum aAll point).upper - bAll.lower
      linarith [hsum_bounds.2, hbm_low]
    set z : ℚ := ∑ column, am column * point column - bm with hz_def
    have hz_bounds : bExist.lower - (rowSum aExist point).upper ≤ z ∧
        z ≤ bExist.upper - (rowSum aExist point).lower :=
      ⟨le_trans hinclusion.1 hz_low, le_trans hz_up hinclusion.2⟩
    set w : ℚ := max (rowSum aExist point).lower (bExist.lower - z) with hw_def
    have hw_exists : (rowSum aExist point).lower ≤ w ∧
        w ≤ (rowSum aExist point).upper := by
      constructor
      · exact le_max_left _ _
      · apply max_le
        · exact rowSum_proper aExist point
        · linarith [hz_bounds.1]
    have hw_bounds : w ≤ bExist.upper - z := by
      apply max_le
      · linarith [hz_bounds.2]
      · linarith [hBExist]
    obtain ⟨ae, hae, hae_value⟩ := (hexist_member w).mpr hw_exists
    refine ⟨ae, z + w, hae, ?_, ?_, ?_⟩
    · have hw_low : bExist.lower - z ≤ w := le_max_right _ _
      linarith
    · linarith
    · calc ∑ column, (am column + ae column) * point column
          = (∑ column, am column * point column) + ∑ column, ae column * point column := by
            rw [← Finset.sum_add_distrib]
            apply Finset.sum_congr rfl
            intro column _
            ring
        _ = bm + (z + w) := by
            rw [hae_value, hz_def]
            ring

/-- Book theorem 5.2.2: a point lies in the AE solution set exactly when
`A∀ x − b∀ ⊆ b∃ − A∃ x`. -/
theorem ae_characterization {m n : Nat}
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
      ∀ row, Included (sub (rowSum (aAll row) point) (bAll row))
        (sub (bExist row) (rowSum (aExist row) point)) := by
  constructor
  · intro hpredicate row
    apply (ae_row_characterization (aAll row) (aExist row) (bAll row) (bExist row)
      point (properAll row) (properExist row) (properRhsAll row)
      (properRhsExist row)).mp
    intro am bm ham hbm_low hbm_up
    have hmatrix_member :
        MatrixMember aAll
          (fun index column =>
            if index = row then am column else (aAll index column).lower) := by
      intro index column
      by_cases hindex : index = row
      · subst hindex
        simpa using ham column
      · simp only [ite_eq_right hindex]
        exact ⟨le_rfl, properAll index column⟩
    have hvector_member :
        VectorMember bAll
          (fun index => if index = row then bm else (bAll index).lower) := by
      intro index
      by_cases hindex : index = row
      · subst hindex
        simpa using And.intro hbm_low hbm_up
      · simp only [ite_eq_right hindex]
        exact ⟨le_rfl, properRhsAll index⟩
    obtain ⟨ae, be, hae, hbe, hequal⟩ :=
      hpredicate _ _ hmatrix_member hvector_member
    have hequal_row :
        ∑ column, (am column + ae row column) * point column = bm + be row := by
      simpa using hequal row
    exact ⟨ae row, be row, hae row, (hbe row).1, (hbe row).2, hequal_row⟩
  · intro hinclusion am bm ham hbm
    have hrow : ∀ row, ∃ (ae : Fin n → ℚ) (be : ℚ),
        (∀ column, (aExist row column).lower ≤ ae column ∧
          ae column ≤ (aExist row column).upper) ∧
        (bExist row).lower ≤ be ∧ be ≤ (bExist row).upper ∧
        (∑ column, (am row column + ae column) * point column) = bm row + be := by
      intro row
      exact (ae_row_characterization (aAll row) (aExist row) (bAll row)
        (bExist row) point (properAll row) (properExist row)
        (properRhsAll row) (properRhsExist row)).mpr (hinclusion row)
        (am row) (bm row) (ham row) (hbm row).1 (hbm row).2
    choose ae be hrest using hrow
    exact ⟨ae, be, fun row => (hrest row).1,
      fun row => ⟨(hrest row).2.1, (hrest row).2.2.1⟩,
      fun row => (hrest row).2.2.2⟩

end AeCharacterization

end IntvalpyKernel
