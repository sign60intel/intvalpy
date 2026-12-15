import kernel.AeCharacterization

/-!
Book theorem 7.1.1: Bekker's characterization of the united solution set.

For an interval matrix `A`, an interval right-hand side `b` and a point `x`,
the point belongs to the united solution set exactly when the interval matrix
product meets the right-hand side, `A x ∩ b ≠ ∅`, and exactly when
`0 ∈ A x − b`.
-/

namespace IntvalpyKernel

namespace BeckCharacterization

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.AeCharacterization
  (MatrixMember VectorMember rowSum rowSum_proper rowSum_mem_iff rowSum_bounds_of)

set_option maxHeartbeats 800000

/-- Interval matrix product at a point, as an interval vector. -/
def matrixProduct {m n : Nat} (A : Fin m → Fin n → Interval)
    (x : Fin n → ℚ) : Fin m → Interval :=
  fun i => rowSum (A i) x

/-- Membership in the united solution set: some point matrix and right-hand
side inside the interval data solve the point system. -/
def UnitedMember {m n : Nat} (A : Fin m → Fin n → Interval)
    (b : Fin m → Interval) (x : Fin n → ℚ) : Prop :=
  ∃ (Am : Fin m → Fin n → ℚ) (bm : Fin m → ℚ),
    MatrixMember A Am ∧ VectorMember b bm ∧
      ∀ i, ∑ j, Am i j * x j = bm i

/-- `0` lies in `P − B` exactly when the two proper intervals meet. -/
lemma zero_mem_sub_iff {P B : Interval} (hP : P.IsProper)
    (hB : B.IsProper) :
    (sub P B).lower ≤ 0 ∧ 0 ≤ (sub P B).upper ↔
      ∃ value : ℚ, P.lower ≤ value ∧ value ≤ P.upper ∧
        B.lower ≤ value ∧ value ≤ B.upper := by
  constructor
  · rintro ⟨hlow, hup⟩
    have hproperP : P.lower ≤ P.upper := hP
    have hproperB : B.lower ≤ B.upper := hB
    change P.lower - B.upper ≤ 0 at hlow
    change 0 ≤ P.upper - B.lower at hup
    have hcross : P.lower ≤ B.upper := by linarith
    have hcross' : B.lower ≤ P.upper := by linarith
    refine ⟨max P.lower B.lower, le_max_left _ _, ?_, le_max_right _ _, ?_⟩
    · exact max_le hproperP hcross'
    · exact max_le hcross hproperB
  · rintro ⟨value, hPl, hPu, hBl, hBu⟩
    constructor
    · show P.lower - B.upper ≤ 0
      linarith
    · show 0 ≤ P.upper - B.lower
      linarith

/-- Theorem 7.1.1, first form: `x` is in the united solution set exactly when
the interval matrix product meets the right-hand side. -/
theorem unitedMember_iff_intersection {m n : Nat}
    (A : Fin m → Fin n → Interval) (b : Fin m → Interval)
    (x : Fin n → ℚ) (hA : ∀ i j, (A i j).IsProper) :
    UnitedMember A b x ↔
      ∃ bm : Fin m → ℚ,
        VectorMember b bm ∧ VectorMember (matrixProduct A x) bm := by
  constructor
  · rintro ⟨Am, bm, hAm, hbm, heq⟩
    refine ⟨bm, hbm, ?_⟩
    intro i
    have hbounds := rowSum_bounds_of
      (row := A i) (point := x) (entry := Am i) (hAm i)
    rw [heq i] at hbounds
    exact hbounds
  · rintro ⟨bm, hbm, hproduct⟩
    have hchoice : ∀ i, ∃ entry : Fin n → ℚ,
        (∀ column, (A i column).lower ≤ entry column ∧
          entry column ≤ (A i column).upper) ∧
        ∑ column, entry column * x column = bm i :=
      fun i =>
        (rowSum_mem_iff (A i) x (hA i) (bm i)).mpr (hproduct i)
    choose Am hAm hvalue using hchoice
    exact ⟨Am, bm, hAm, hbm, hvalue⟩

/-- Theorem 7.1.1, second form: meeting the right-hand side is the same as
`0 ∈ A x − b`. -/
theorem intersection_iff_zero_membership {m n : Nat}
    (A : Fin m → Fin n → Interval) (b : Fin m → Interval)
    (x : Fin n → ℚ) (hb : ∀ i, (b i).IsProper) :
    (∃ bm : Fin m → ℚ,
        VectorMember b bm ∧ VectorMember (matrixProduct A x) bm) ↔
      ∀ i, (sub (matrixProduct A x i) (b i)).lower ≤ 0 ∧
        0 ≤ (sub (matrixProduct A x i) (b i)).upper := by
  constructor
  · rintro ⟨bm, hbm, hproduct⟩ i
    have hleft := hproduct i
    have hright := hbm i
    constructor
    · show (matrixProduct A x i).lower - (b i).upper ≤ 0
      linarith [hleft.1, hright.2]
    · show 0 ≤ (matrixProduct A x i).upper - (b i).lower
      linarith [hleft.2, hright.1]
  · intro hzero
    have hchoice : ∀ i, ∃ value : ℚ,
        (matrixProduct A x i).lower ≤ value ∧
          value ≤ (matrixProduct A x i).upper ∧
          (b i).lower ≤ value ∧ value ≤ (b i).upper :=
      fun i => (zero_mem_sub_iff (rowSum_proper (A i) x) (hb i)).mp
        (hzero i)
    choose bm hrest using hchoice
    exact ⟨bm,
      fun i => ⟨(hrest i).2.2.1, (hrest i).2.2.2⟩,
      fun i => ⟨(hrest i).1, (hrest i).2.1⟩⟩

/-- Theorem 7.1.1 (Bekker): the three membership forms are equivalent. -/
theorem beck_characterization {m n : Nat}
    (A : Fin m → Fin n → Interval) (b : Fin m → Interval)
    (x : Fin n → ℚ) (hA : ∀ i j, (A i j).IsProper)
    (hb : ∀ i, (b i).IsProper) :
    UnitedMember A b x ↔
      (∃ bm : Fin m → ℚ,
        VectorMember b bm ∧ VectorMember (matrixProduct A x) bm) ∧
      ((∃ bm : Fin m → ℚ,
        VectorMember b bm ∧ VectorMember (matrixProduct A x) bm) ↔
          ∀ i, (sub (matrixProduct A x i) (b i)).lower ≤ 0 ∧
            0 ≤ (sub (matrixProduct A x i) (b i)).upper) := by
  constructor
  · intro hmember
    have hmeet := (unitedMember_iff_intersection A b x hA).mp hmember
    exact ⟨hmeet, intersection_iff_zero_membership A b x hb⟩
  · rintro ⟨hmeet, _⟩
    exact (unitedMember_iff_intersection A b x hA).mpr hmeet

end BeckCharacterization

end IntvalpyKernel
