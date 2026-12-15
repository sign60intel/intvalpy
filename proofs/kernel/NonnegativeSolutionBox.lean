import kernel.BeckCharacterization

/-!
Book theorem 11.6.1: for a nonnegative interval matrix the united solution
set is closed under taking boxes between two of its points.

If `A` is nonnegative (`0 ≤ A i j .lower`) and `y`, `z` are points of the
united solution set with `y ≤ w ≤ z`, then `w` is a point of the united
solution set as well.
-/

namespace IntvalpyKernel

namespace NonnegativeSolutionBox

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.AeCharacterization
  (VectorMember rowSum rowSum_proper rowSum_mem_iff)
open _root_.IntvalpyKernel.BeckCharacterization
  (matrixProduct UnitedMember unitedMember_iff_intersection)

set_option maxHeartbeats 800000

lemma matrixProduct_lower_mono {m n : Nat} (A : Fin m → Fin n → Interval)
    (hproper : ∀ i j, (A i j).IsProper)
    (hnonneg : ∀ i j, 0 ≤ (A i j).lower) {y w : Fin n → ℚ}
    (h : ∀ j, y j ≤ w j) (i : Fin m) :
    (matrixProduct A y i).lower ≤ (matrixProduct A w i).lower := by
  show (∑ j, (Interval.irMul (A i j) ⟨y j, y j⟩).lower) ≤
    ∑ j, (Interval.irMul (A i j) ⟨w j, w j⟩).lower
  apply Finset.sum_le_sum
  intro j _
  have hlower : 0 ≤ (A i j).lower := hnonneg i j
  have hupper : 0 ≤ (A i j).upper := le_trans hlower (hproper i j)
  have hleft : (A i j).lower * y j ≤ (A i j).lower * w j :=
    mul_le_mul_of_nonneg_left (h j) hlower
  have hright : (A i j).upper * y j ≤ (A i j).upper * w j :=
    mul_le_mul_of_nonneg_left (h j) hupper
  change Interval.standardLower (A i j) ⟨y j, y j⟩ ≤
    Interval.standardLower (A i j) ⟨w j, w j⟩
  exact min_le_min (min_le_min hleft hleft) (min_le_min hright hright)

lemma matrixProduct_upper_mono {m n : Nat} (A : Fin m → Fin n → Interval)
    (hproper : ∀ i j, (A i j).IsProper)
    (hnonneg : ∀ i j, 0 ≤ (A i j).lower) {y w : Fin n → ℚ}
    (h : ∀ j, y j ≤ w j) (i : Fin m) :
    (matrixProduct A y i).upper ≤ (matrixProduct A w i).upper := by
  show (∑ j, (Interval.irMul (A i j) ⟨y j, y j⟩).upper) ≤
    ∑ j, (Interval.irMul (A i j) ⟨w j, w j⟩).upper
  apply Finset.sum_le_sum
  intro j _
  have hlower : 0 ≤ (A i j).lower := hnonneg i j
  have hupper : 0 ≤ (A i j).upper := le_trans hlower (hproper i j)
  have hleft : (A i j).lower * y j ≤ (A i j).lower * w j :=
    mul_le_mul_of_nonneg_left (h j) hlower
  have hright : (A i j).upper * y j ≤ (A i j).upper * w j :=
    mul_le_mul_of_nonneg_left (h j) hupper
  change Interval.standardUpper (A i j) ⟨y j, y j⟩ ≤
    Interval.standardUpper (A i j) ⟨w j, w j⟩
  exact max_le_max (max_le_max hleft hleft) (max_le_max hright hright)

/-- Theorem 11.6.1: for a nonnegative interval matrix, the whole box between
two solution points is contained in the united solution set. -/
theorem nonnegative_box_member {m n : Nat}
    (A : Fin m → Fin n → Interval) (b : Fin m → Interval)
    (y z w : Fin n → ℚ)
    (hA : ∀ i j, (A i j).IsProper) (hnonneg : ∀ i j, 0 ≤ (A i j).lower)
    (hb : ∀ i, (b i).IsProper)
    (hy : UnitedMember A b y) (hz : UnitedMember A b z)
    (hyw : ∀ j, y j ≤ w j) (hwz : ∀ j, w j ≤ z j) :
    UnitedMember A b w := by
  have hymeet := (unitedMember_iff_intersection A b y hA).mp hy
  have hzmeet := (unitedMember_iff_intersection A b z hA).mp hz
  obtain ⟨byValue, hby, hbyProduct⟩ := hymeet
  obtain ⟨bzValue, hbz, hbzProduct⟩ := hzmeet
  have hwMeet : ∃ bm : Fin m → ℚ,
      VectorMember b bm ∧ VectorMember (matrixProduct A w) bm := by
    refine ⟨fun i => max (b i).lower (matrixProduct A w i).lower, ?_, ?_⟩
    · intro i
      constructor
      · exact le_max_left _ _
      · apply max_le (hb i)
        have hlow := matrixProduct_lower_mono A hA hnonneg hwz i
        linarith [hbz i, hbzProduct i]
    · intro i
      constructor
      · apply le_trans ?_ (le_max_right _ _)
        have hlow := matrixProduct_lower_mono A hA hnonneg hyw i
        linarith [hby i, hbyProduct i]
      · apply max_le
        · have hup := matrixProduct_upper_mono A hA hnonneg hyw i
          linarith [hby i, hbyProduct i]
        · exact rowSum_proper (A i) w
  exact (unitedMember_iff_intersection A b w hA).mpr hwMeet

end NonnegativeSolutionBox

end IntvalpyKernel
