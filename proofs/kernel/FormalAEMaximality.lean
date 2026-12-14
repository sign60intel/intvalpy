import kernel.FormalAEInnerEstimate
import kernel.KaucherStrictMonotonicity
import kernel.KaucherOrderedGroup

/-!
Post-Stage 6 algebraic core: theorem 11.4.2 of Shary's monograph, the
maximality criterion for inner estimates of AE solution sets.

The machine-checked statements work with an already-derived finite rational
characteristic matrix and right-hand side over Kaucher intervals. The main
result is

`MaximalInner A bc x ↔ ∀ k, columnMaximalityHolds A x k`

for a proper formal solution `x` of the dualization equation `A x = bc`. The
four column conditions are those of Shary section 11.4.2. Supporting results
include the join representation (11.15) in attained form, strict monotonicity
of the Kaucher product for zero-avoiding multipliers, and the constructive
extension of a column when a condition fails.

No claim is made about quantifier semantics beyond the characteristic
inclusion, solution-set enumeration, LP/FE solvers, binary64 or compiled
execution.
-/

namespace IntvalpyKernel

namespace FormalAEMaximality

open _root_.IntvalpyKernel.Interval
open BigOperators
open scoped BigOperators

set_option maxHeartbeats 800000


def PointInBox {n : Nat} (box : Fin n → Interval) (point : Fin n → ℚ) : Prop :=
  ∀ k, (box k).lower ≤ point k ∧ point k ≤ (box k).upper

def PointSolution {m n : Nat} (Ac : Fin m → Fin n → Interval)
    (bc : Fin m → Interval) (point : Fin n → ℚ) : Prop :=
  ∀ i, Included
    (FormalAECore.productAt Ac
      (fun k => ToleranceFunctional.pointInterval (point k)) i) (bc i)

def InnerEstimate {m n : Nat} (Ac : Fin m → Fin n → Interval)
    (bc : Fin m → Interval) (box : Fin n → Interval) : Prop :=
  ∀ point, PointInBox box point → PointSolution Ac bc point

def BoxIncluded {n : Nat} (inner outer : Fin n → Interval) : Prop :=
  ∀ k, Included (inner k) (outer k)

def MaximalInner {m n : Nat} (Ac : Fin m → Fin n → Interval)
    (bc : Fin m → Interval) (box : Fin n → Interval) : Prop :=
  InnerEstimate Ac bc box ∧
    ∀ other, InnerEstimate Ac bc other → BoxIncluded box other → other = box

lemma innerEstimate_of_formal_solution {m n : Nat}
    (Ac : Fin m → Fin n → Interval) (bc : Fin m → Interval)
    (x : Fin n → Interval)
    (hformal : ∀ i, FormalAECore.rowFormal Ac x bc i) :
    InnerEstimate Ac bc x := by
  intro point hpoint
  exact FormalAEInnerEstimate.formal_solution_inner_estimate
    Ac bc x hformal point hpoint

lemma krMul_zero_right (interval : Interval) :
    krMul interval zeroInterval = zeroInterval := by
  rcases interval with ⟨l, u⟩
  ext <;> simp [krMul, zeroInterval, Interval.posPart, Interval.negPart]

lemma krMul_point_lower (left : Interval) (value : ℚ) :
    (krMul left (ToleranceFunctional.pointInterval value)).lower =
      (if 0 ≤ value then left.lower * value else left.upper * value) := by
  rcases left with ⟨ll, lu⟩
  simp only [krMul, ToleranceFunctional.pointInterval,
    Interval.posPart_eq_ite, Interval.negPart_eq_ite, max_def]
  split_ifs <;> nlinarith

lemma lower_eq_min3 (left v : Interval) (hproper : v.IsProper)
    (hvl : v.lower ≤ 0) (hvu : 0 ≤ v.upper) :
    (krMul left v).lower =
      min (min ((krMul left (ToleranceFunctional.pointInterval v.lower)).lower)
             ((krMul left (ToleranceFunctional.pointInterval 0)).lower))
          ((krMul left (ToleranceFunctional.pointInterval v.upper)).lower) := by
  rcases left with ⟨ll, lu⟩
  rcases v with ⟨vl, vu⟩
  change vl ≤ vu at hproper
  change vl ≤ 0 at hvl
  change 0 ≤ vu at hvu
  rw [krMul_point_lower, krMul_point_lower, krMul_point_lower]
  simp only [krMul, Interval.posPart_eq_ite, Interval.negPart_eq_ite,
    max_def, min_def]
  split_ifs <;> nlinarith

lemma exists_lower_min_attained (left v : Interval) (hproper : v.IsProper) :
    ∃ t, v.lower ≤ t ∧ t ≤ v.upper ∧
      (krMul left (ToleranceFunctional.pointInterval t)).lower ≤
        (krMul left v).lower := by
  rcases left with ⟨ll, lu⟩
  rcases v with ⟨vl, vu⟩
  change vl ≤ vu at hproper
  by_cases hvl : 0 ≤ vl
  · by_cases hll : 0 ≤ ll
    · refine ⟨vl, le_rfl, hproper, ?_⟩
      simp only [krMul, ToleranceFunctional.pointInterval,
        Interval.posPart_eq_ite, Interval.negPart_eq_ite, max_def]
      split_ifs <;> nlinarith
    · refine ⟨vu, hproper, le_rfl, ?_⟩
      simp only [krMul, ToleranceFunctional.pointInterval,
        Interval.posPart_eq_ite, Interval.negPart_eq_ite, max_def]
      split_ifs <;> nlinarith
  · by_cases hvu : 0 ≤ vu
    · have hvl' : vl ≤ 0 := le_of_lt (lt_of_not_ge hvl)
      have heq := lower_eq_min3 ⟨ll, lu⟩ ⟨vl, vu⟩ hproper hvl' hvu
      rcases min_cases
          (min ((krMul ⟨ll, lu⟩ (ToleranceFunctional.pointInterval vl)).lower)
            ((krMul ⟨ll, lu⟩ (ToleranceFunctional.pointInterval 0)).lower))
          ((krMul ⟨ll, lu⟩ (ToleranceFunctional.pointInterval vu)).lower) with
        ⟨h1, _⟩ | ⟨h1, _⟩
      · rcases min_cases
            ((krMul ⟨ll, lu⟩ (ToleranceFunctional.pointInterval vl)).lower)
            ((krMul ⟨ll, lu⟩ (ToleranceFunctional.pointInterval 0)).lower) with
          ⟨h2, _⟩ | ⟨h2, _⟩
        · exact ⟨vl, le_rfl, hproper, by rw [heq, h1, h2]⟩
        · exact ⟨0, hvl', hvu, by rw [heq, h1, h2]⟩
      · exact ⟨vu, hproper, le_rfl, by rw [heq, h1]⟩
    · by_cases hlu : 0 ≤ lu
      · refine ⟨vl, le_rfl, hproper, ?_⟩
        simp only [krMul, ToleranceFunctional.pointInterval,
          Interval.posPart_eq_ite, Interval.negPart_eq_ite, max_def]
        split_ifs <;> nlinarith
      · refine ⟨vu, hproper, le_rfl, ?_⟩
        simp only [krMul, ToleranceFunctional.pointInterval,
          Interval.posPart_eq_ite, Interval.negPart_eq_ite, max_def]
        split_ifs <;> nlinarith

lemma exists_lower_min (left v : Interval) (hproper : v.IsProper) :
    ∃ t, v.lower ≤ t ∧ t ≤ v.upper ∧
      (krMul left v).lower =
        (krMul left (ToleranceFunctional.pointInterval t)).lower ∧
      ∀ s, v.lower ≤ s → s ≤ v.upper →
        (krMul left (ToleranceFunctional.pointInterval t)).lower ≤
          (krMul left (ToleranceFunctional.pointInterval s)).lower := by
  obtain ⟨t, ht1, ht2, htle⟩ := exists_lower_min_attained left v hproper
  have hge : ∀ s, v.lower ≤ s → s ≤ v.upper →
      (krMul left v).lower ≤
        (krMul left (ToleranceFunctional.pointInterval s)).lower := by
    intro s hs1 hs2
    exact FormalAEInnerEstimate.krMul_lower_mono
      (FormalAEInnerEstimate.included_pointInterval ⟨hs1, hs2⟩)
  have heq : (krMul left v).lower =
      (krMul left (ToleranceFunctional.pointInterval t)).lower :=
    le_antisymm (hge t ht1 ht2) htle
  exact ⟨t, ht1, ht2, heq,
    fun s hs1 hs2 => by simpa [heq] using hge s hs1 hs2⟩

lemma exists_lower_min_row {m n : Nat} (A : Fin m → Fin n → Interval)
    (v : Fin n → Interval) (hproper : ∀ k, (v k).IsProper) (i : Fin m) :
    ∃ point, (∀ k, (v k).lower ≤ point k ∧ point k ≤ (v k).upper) ∧
      (FormalAECore.productAt A v i).lower =
        (FormalAECore.productAt A
          (FormalAEInnerEstimate.PointVector point) i).lower ∧
      ∀ s, (∀ k, (v k).lower ≤ s k ∧ s k ≤ (v k).upper) →
        (FormalAECore.productAt A
          (FormalAEInnerEstimate.PointVector point) i).lower ≤
          (FormalAECore.productAt A
            (FormalAEInnerEstimate.PointVector s) i).lower := by
  choose point h1 h2 h3 h4 using
    fun k => exists_lower_min (A i k) (v k) (hproper k)
  refine ⟨point, fun k => ⟨h1 k, h2 k⟩, ?_, ?_⟩
  · show (∑ k, (krMul (A i k) (v k)).lower) =
      ∑ k, (krMul (A i k)
        (ToleranceFunctional.pointInterval (point k))).lower
    apply Finset.sum_congr rfl
    intro k _
    exact h3 k
  · intro s hs
    show (∑ k, (krMul (A i k)
        (ToleranceFunctional.pointInterval (point k))).lower) ≤
      ∑ k, (krMul (A i k)
        (ToleranceFunctional.pointInterval (s k))).lower
    apply Finset.sum_le_sum
    intro k _
    exact h4 k (s k) (hs k).1 (hs k).2

lemma krMul_point_upper (left : Interval) (value : ℚ) :
    (krMul left (ToleranceFunctional.pointInterval value)).upper =
      (if 0 ≤ value then left.upper * value else left.lower * value) := by
  rcases left with ⟨ll, lu⟩
  simp only [krMul, ToleranceFunctional.pointInterval,
    Interval.posPart_eq_ite, Interval.negPart_eq_ite, max_def]
  split_ifs <;> nlinarith

lemma upper_eq_max3 (left v : Interval) (hproper : v.IsProper)
    (hvl : v.lower ≤ 0) (hvu : 0 ≤ v.upper) :
    (krMul left v).upper =
      max (max ((krMul left (ToleranceFunctional.pointInterval v.lower)).upper)
             ((krMul left (ToleranceFunctional.pointInterval 0)).upper))
          ((krMul left (ToleranceFunctional.pointInterval v.upper)).upper) := by
  rcases left with ⟨ll, lu⟩
  rcases v with ⟨vl, vu⟩
  change vl ≤ vu at hproper
  change vl ≤ 0 at hvl
  change 0 ≤ vu at hvu
  rw [krMul_point_upper, krMul_point_upper, krMul_point_upper]
  simp only [krMul, Interval.posPart_eq_ite, Interval.negPart_eq_ite,
    max_def]
  split_ifs <;> nlinarith

lemma exists_upper_max_attained (left v : Interval) (hproper : v.IsProper) :
    ∃ t, v.lower ≤ t ∧ t ≤ v.upper ∧
      (krMul left v).upper ≤
        (krMul left (ToleranceFunctional.pointInterval t)).upper := by
  rcases left with ⟨ll, lu⟩
  rcases v with ⟨vl, vu⟩
  change vl ≤ vu at hproper
  by_cases hvl : 0 ≤ vl
  · by_cases hlu : 0 ≤ lu
    · refine ⟨vu, hproper, le_rfl, ?_⟩
      simp only [krMul, ToleranceFunctional.pointInterval,
        Interval.posPart_eq_ite, Interval.negPart_eq_ite, max_def]
      split_ifs <;> nlinarith
    · refine ⟨vl, le_rfl, hproper, ?_⟩
      simp only [krMul, ToleranceFunctional.pointInterval,
        Interval.posPart_eq_ite, Interval.negPart_eq_ite, max_def]
      split_ifs <;> nlinarith
  · by_cases hvu : 0 ≤ vu
    · have hvl' : vl ≤ 0 := le_of_lt (lt_of_not_ge hvl)
      have heq := upper_eq_max3 ⟨ll, lu⟩ ⟨vl, vu⟩ hproper hvl' hvu
      rcases max_cases
          (max ((krMul ⟨ll, lu⟩ (ToleranceFunctional.pointInterval vl)).upper)
            ((krMul ⟨ll, lu⟩ (ToleranceFunctional.pointInterval 0)).upper))
          ((krMul ⟨ll, lu⟩ (ToleranceFunctional.pointInterval vu)).upper) with
        ⟨h1, _⟩ | ⟨h1, _⟩
      · rcases max_cases
            ((krMul ⟨ll, lu⟩ (ToleranceFunctional.pointInterval vl)).upper)
            ((krMul ⟨ll, lu⟩ (ToleranceFunctional.pointInterval 0)).upper) with
          ⟨h2, _⟩ | ⟨h2, _⟩
        · exact ⟨vl, le_rfl, hproper, by rw [heq, h1, h2]⟩
        · exact ⟨0, hvl', hvu, by rw [heq, h1, h2]⟩
      · exact ⟨vu, hproper, le_rfl, by rw [heq, h1]⟩
    · by_cases hll : 0 ≤ ll
      · refine ⟨vu, hproper, le_rfl, ?_⟩
        simp only [krMul, ToleranceFunctional.pointInterval,
          Interval.posPart_eq_ite, Interval.negPart_eq_ite, max_def]
        split_ifs <;> nlinarith
      · refine ⟨vl, le_rfl, hproper, ?_⟩
        simp only [krMul, ToleranceFunctional.pointInterval,
          Interval.posPart_eq_ite, Interval.negPart_eq_ite, max_def]
        split_ifs <;> nlinarith

lemma exists_upper_max (left v : Interval) (hproper : v.IsProper) :
    ∃ t, v.lower ≤ t ∧ t ≤ v.upper ∧
      (krMul left v).upper =
        (krMul left (ToleranceFunctional.pointInterval t)).upper ∧
      ∀ s, v.lower ≤ s → s ≤ v.upper →
        (krMul left (ToleranceFunctional.pointInterval s)).upper ≤
          (krMul left (ToleranceFunctional.pointInterval t)).upper := by
  obtain ⟨t, ht1, ht2, htle⟩ := exists_upper_max_attained left v hproper
  have hle : ∀ s, v.lower ≤ s → s ≤ v.upper →
      (krMul left (ToleranceFunctional.pointInterval s)).upper ≤
        (krMul left v).upper := by
    intro s hs1 hs2
    exact (FormalAEInnerEstimate.included_krMul_of_right
      (FormalAEInnerEstimate.included_pointInterval ⟨hs1, hs2⟩)).2
  have heq : (krMul left v).upper =
      (krMul left (ToleranceFunctional.pointInterval t)).upper :=
    le_antisymm htle (hle t ht1 ht2)
  exact ⟨t, ht1, ht2, heq,
    fun s hs1 hs2 => by simpa [heq] using hle s hs1 hs2⟩

lemma exists_upper_max_row {m n : Nat} (A : Fin m → Fin n → Interval)
    (v : Fin n → Interval) (hproper : ∀ k, (v k).IsProper) (i : Fin m) :
    ∃ point, (∀ k, (v k).lower ≤ point k ∧ point k ≤ (v k).upper) ∧
      (FormalAECore.productAt A v i).upper =
        (FormalAECore.productAt A
          (FormalAEInnerEstimate.PointVector point) i).upper ∧
      ∀ s, (∀ k, (v k).lower ≤ s k ∧ s k ≤ (v k).upper) →
        (FormalAECore.productAt A
          (FormalAEInnerEstimate.PointVector s) i).upper ≤
          (FormalAECore.productAt A
            (FormalAEInnerEstimate.PointVector point) i).upper := by
  choose point h1 h2 h3 h4 using
    fun k => exists_upper_max (A i k) (v k) (hproper k)
  refine ⟨point, fun k => ⟨h1 k, h2 k⟩, ?_, ?_⟩
  · show (∑ k, (krMul (A i k) (v k)).upper) =
      ∑ k, (krMul (A i k)
        (ToleranceFunctional.pointInterval (point k))).upper
    apply Finset.sum_congr rfl
    intro k _
    exact h3 k
  · intro s hs
    show (∑ k, (krMul (A i k)
        (ToleranceFunctional.pointInterval (s k))).upper) ≤
      ∑ k, (krMul (A i k)
        (ToleranceFunctional.pointInterval (point k))).upper
    apply Finset.sum_le_sum
    intro k _
    exact h4 k (s k) (hs k).1 (hs k).2

lemma exists_point_not_included {m n : Nat} (A : Fin m → Fin n → Interval)
    (v : Fin n → Interval) (hproper : ∀ k, (v k).IsProper)
    (b : Fin m → Interval) (i : Fin m)
    (hnot : ¬ Included (FormalAECore.productAt A v i) (b i)) :
    ∃ point, (∀ k, (v k).lower ≤ point k ∧ point k ≤ (v k).upper) ∧
      ¬ Included (FormalAECore.productAt A
        (FormalAEInnerEstimate.PointVector point) i) (b i) := by
  unfold Included at hnot
  rw [not_and_or] at hnot
  rcases hnot with hlow | hup
  · have hlt : (FormalAECore.productAt A v i).lower < (b i).lower :=
      lt_of_not_ge hlow
    obtain ⟨point, hmem, heq, _⟩ := exists_lower_min_row A v hproper i
    refine ⟨point, hmem, ?_⟩
    unfold Included
    intro hinc
    linarith [hinc.1, hlt, heq]
  · have hlt : (b i).upper < (FormalAECore.productAt A v i).upper :=
      lt_of_not_ge hup
    obtain ⟨point, hmem, heq, _⟩ := exists_upper_max_row A v hproper i
    refine ⟨point, hmem, ?_⟩
    unfold Included
    intro hinc
    linarith [hinc.2, hlt, heq]

lemma endpoint_strict_of_included_ne {a b : Interval}
    (hincluded : Included a b) (hne : a ≠ b) :
    b.lower < a.lower ∨ a.upper < b.upper := by
  rcases hincluded with ⟨hlo, hup⟩
  by_cases h1 : b.lower < a.lower
  · exact Or.inl h1
  · right
    have heql : b.lower = a.lower := le_antisymm hlo (le_of_not_gt h1)
    by_contra h4
    have hequ : a.upper = b.upper := le_antisymm hup (le_of_not_gt h4)
    exact hne (by ext <;> linarith)

lemma productAt_box_strict_of_term {m n : Nat} (A : Fin m → Fin n → Interval)
    {x y : Fin n → Interval} (hxy : ∀ k, Included (x k) (y k))
    {k : Fin n} (hne : x k ≠ y k) {i : Fin m}
    (hzero : avoidsZero (A i k)) :
    Included (FormalAECore.productAt A x i)
        (FormalAECore.productAt A y i) ∧
      FormalAECore.productAt A x i ≠ FormalAECore.productAt A y i := by
  have hterm : ∀ j, Included (krMul (A i j) (x j)) (krMul (A i j) (y j)) :=
    fun j => FormalAEInnerEstimate.included_krMul_of_right (hxy j)
  have hterm_strict :
      Included (krMul (A i k) (x k)) (krMul (A i k) (y k)) ∧
        krMul (A i k) (x k) ≠ krMul (A i k) (y k) :=
    KaucherStrictMonotonicity.krMul_strict_right_of_included
      hzero (hxy k) hne
  constructor
  · constructor
    · show (∑ j, (krMul (A i j) (y j)).lower) ≤
        ∑ j, (krMul (A i j) (x j)).lower
      exact Finset.sum_le_sum (fun j _ => (hterm j).1)
    · show (∑ j, (krMul (A i j) (x j)).upper) ≤
        ∑ j, (krMul (A i j) (y j)).upper
      exact Finset.sum_le_sum (fun j _ => (hterm j).2)
  · intro heq
    have hlower := congrArg Interval.lower heq
    have hupper := congrArg Interval.upper heq
    simp only [FormalAECore.productAt] at hlower hupper
    rcases endpoint_strict_of_included_ne hterm_strict.1 hterm_strict.2 with
      hstrict | hstrict
    · have : (∑ j, (krMul (A i j) (y j)).lower) <
          ∑ j, (krMul (A i j) (x j)).lower :=
        Finset.sum_lt_sum (fun j _ => (hterm j).1)
          ⟨k, Finset.mem_univ k, hstrict⟩
      linarith
    · have : (∑ j, (krMul (A i j) (x j)).upper) <
          ∑ j, (krMul (A i j) (y j)).upper :=
        Finset.sum_lt_sum (fun j _ => (hterm j).2)
          ⟨k, Finset.mem_univ k, hstrict⟩
      linarith

lemma Included_antisymm {a b : Interval} (hab : Included a b)
    (hba : Included b a) : a = b := by
  rcases hab with ⟨h1, h2⟩
  rcases hba with ⟨h3, h4⟩
  ext
  · exact le_antisymm h3 h1
  · exact le_antisymm h2 h4

lemma not_inner_of_zeroFree_extension {m n : Nat}
    (Ac : Fin m → Fin n → Interval) (bc : Fin m → Interval)
    (x y : Fin n → Interval)
    (hformal : ∀ i, FormalAECore.rowFormal Ac x bc i)
    (hproper : ∀ j, (x j).IsProper)
    (hxy : ∀ k, Included (x k) (y k))
    {k : Fin n} (hne : x k ≠ y k)
    (hzero : ∃ i, avoidsZero (Ac i k)) :
    ¬ InnerEstimate Ac bc y := by
  obtain ⟨i, hi_zero⟩ := hzero
  have hstrict := productAt_box_strict_of_term Ac hxy hne hi_zero
  have heqbc : FormalAECore.productAt Ac x i = bc i := by
    ext
    · exact (hformal i).1
    · exact (hformal i).2
  have hnot : ¬ Included (FormalAECore.productAt Ac y i) (bc i) := by
    intro hinc
    rw [heqbc] at hstrict
    exact hstrict.2 (Included_antisymm hstrict.1 hinc)
  have hyproper : ∀ j, (y j).IsProper := by
    intro j
    have hxj : (x j).IsProper := hproper j
    have h1 := (hxy j).1
    have h2 := (hxy j).2
    change (y j).lower ≤ (y j).upper
    change (x j).lower ≤ (x j).upper at hxj
    change (y j).lower ≤ (x j).lower at h1
    change (x j).upper ≤ (y j).upper at h2
    linarith
  intro hinner
  obtain ⟨point, hmem, hpt⟩ :=
    exists_point_not_included Ac y hyproper bc i hnot
  exact hpt (hinner point hmem i)

lemma krMul_eq_zero_imp_eq_zero {a y : Interval}
    (ha : FormalAECore.zeroProperSubset a)
    (hy : Included zeroInterval y) :
    krMul a y = zeroInterval → y = zeroInterval := by
  intro heq
  rcases a with ⟨al, au⟩
  rcases y with ⟨yl, yu⟩
  unfold FormalAECore.zeroProperSubset at ha
  rcases hy with ⟨hyl, hyu⟩
  change yl ≤ 0 at hyl
  change 0 ≤ yu at hyu
  have hlow := congrArg Interval.lower heq
  have hup := congrArg Interval.upper heq
  simp only [krMul, zeroInterval] at hlow hup
  have hpos_yl : Interval.posPart yl = 0 := by
    unfold Interval.posPart
    rw [max_eq_right hyl]
  have hneg_yu : Interval.negPart yu = 0 := by
    unfold Interval.negPart
    rw [max_eq_left hyu]
    ring
  have hneg_yl : Interval.negPart yl = -yl := by
    unfold Interval.negPart
    rw [max_eq_right hyl]
    ring
  have hpos_yu : Interval.posPart yu = yu := by
    unfold Interval.posPart
    rw [max_eq_left hyu]
  rw [hpos_yl, hneg_yu, hneg_yl, hpos_yu] at hlow hup
  simp only [mul_zero, zero_mul, sub_zero, zero_sub, max_self] at hlow hup
  have hmax_upper :
      max (Interval.posPart au * yu) (Interval.negPart al * -yl) = 0 := by
    linarith
  have hmax_lower :
      max (Interval.posPart au * -yl) (Interval.negPart al * yu) = 0 := by
    linarith
  have h1 : Interval.posPart au * -yl = 0 := by
    have hle := le_trans (le_max_left _ _) (le_of_eq hmax_lower)
    have hge : 0 ≤ Interval.posPart au * -yl :=
      mul_nonneg (FormalAEInnerEstimate.posPart_nonneg au) (by linarith)
    linarith
  have h2 : Interval.negPart al * yu = 0 := by
    have hle := le_trans (le_max_right _ _) (le_of_eq hmax_lower)
    have hge : 0 ≤ Interval.negPart al * yu :=
      mul_nonneg (FormalAEInnerEstimate.negPart_nonneg al) hyu
    linarith
  have h3 : Interval.posPart au * yu = 0 := by
    have hle := le_trans (le_max_left _ _) (le_of_eq hmax_upper)
    have hge : 0 ≤ Interval.posPart au * yu :=
      mul_nonneg (FormalAEInnerEstimate.posPart_nonneg au) hyu
    linarith
  have h4 : Interval.negPart al * -yl = 0 := by
    have hle := le_trans (le_max_right _ _) (le_of_eq hmax_upper)
    have hge : 0 ≤ Interval.negPart al * -yl :=
      mul_nonneg (FormalAEInnerEstimate.negPart_nonneg al) (by linarith)
    linarith
  rcases ha.2.2 with hneg | hpos
  · have hnal : Interval.negPart al = -al := by
      unfold Interval.negPart
      rw [max_eq_right (le_of_lt hneg)]
      ring
    rw [hnal] at h2 h4
    have hyu0 : yu = 0 := by nlinarith
    have hyl0 : yl = 0 := by nlinarith
    ext <;> assumption
  · have hpau : Interval.posPart au = au := by
      rw [Interval.posPart_eq_ite]; simp [le_of_lt hpos]
    rw [hpau] at h1 h3
    have hyl0 : yl = 0 := by nlinarith
    have hyu0 : yu = 0 := by nlinarith
    ext <;> assumption

lemma krMul_ne_zero_of_zeroProperSubset {a y : Interval}
    (ha : FormalAECore.zeroProperSubset a)
    (hy : Included zeroInterval y) (hne : zeroInterval ≠ y) :
    krMul a y ≠ zeroInterval := by
  intro heq
  exact hne (krMul_eq_zero_imp_eq_zero ha hy heq).symm

lemma krMul_point_left (value : ℚ) (hvalue : 0 ≤ value) (x : Interval) :
    krMul ⟨value, value⟩ x = ⟨value * x.lower, value * x.upper⟩ := by
  ext
  · simp only [krMul, Interval.posPart, Interval.negPart,
      max_eq_left hvalue, sub_self, zero_mul]
    rw [max_eq_left (mul_nonneg hvalue (le_max_right _ _)),
      max_eq_left (mul_nonneg hvalue (sub_nonneg.mpr (le_max_left _ _)))]
    ring
  · simp only [krMul, Interval.posPart, Interval.negPart,
      max_eq_left hvalue, sub_self, zero_mul]
    rw [max_eq_left (mul_nonneg hvalue (le_max_right _ _)),
      max_eq_left (mul_nonneg hvalue (sub_nonneg.mpr (le_max_left _ _)))]
    ring

lemma max_pair_injective {P N p q py qy : ℚ}
    (hP : 0 ≤ P) (hN : 0 ≤ N) (hp : 0 ≤ p) (hq : 0 ≤ q)
    (hpy : p ≤ py) (hqy : q ≤ qy) (hK : 0 < max P N)
    (hdom : min P N * max p q ≤ max P N * min p q)
    (h1 : max (P * p) (N * q) = max (P * py) (N * qy))
    (h2 : max (P * q) (N * p) = max (P * qy) (N * py)) :
    p = py ∧ q = qy := by
  simp only [max_def, min_def] at hdom h1 h2 hK
  constructor <;> split_ifs at hdom h1 h2 hK <;> nlinarith

lemma krMul_lower_eq_of_contains {a z : Interval}
    (hzl : z.lower ≤ 0) (hzu : 0 ≤ z.upper) :
    (krMul a z).lower =
      - max (Interval.posPart a.upper * -z.lower)
          (Interval.negPart a.lower * z.upper) := by
  rcases a with ⟨al, au⟩
  rcases z with ⟨zl, zu⟩
  change zl ≤ 0 at hzl
  change 0 ≤ zu at hzu
  have hpzl : Interval.posPart zl = 0 := by
    unfold Interval.posPart; rw [max_eq_right hzl]
  have hnzu : Interval.negPart zu = 0 := by
    unfold Interval.negPart; rw [max_eq_left hzu]; ring
  have hnzl : Interval.negPart zl = -zl := by
    unfold Interval.negPart; rw [max_eq_right hzl]; ring
  have hpzu : Interval.posPart zu = zu := by
    unfold Interval.posPart; rw [max_eq_left hzu]
  simp only [krMul]
  rw [hpzl, hnzu, hnzl, hpzu]
  simp only [mul_zero, zero_mul, sub_zero, zero_sub, max_self]

lemma krMul_upper_eq_of_contains {a z : Interval}
    (hzl : z.lower ≤ 0) (hzu : 0 ≤ z.upper) :
    (krMul a z).upper =
      max (Interval.posPart a.upper * z.upper)
          (Interval.negPart a.lower * -z.lower) := by
  rcases a with ⟨al, au⟩
  rcases z with ⟨zl, zu⟩
  change zl ≤ 0 at hzl
  change 0 ≤ zu at hzu
  have hpzl : Interval.posPart zl = 0 := by
    unfold Interval.posPart; rw [max_eq_right hzl]
  have hnzu : Interval.negPart zu = 0 := by
    unfold Interval.negPart; rw [max_eq_left hzu]; ring
  have hnzl : Interval.negPart zl = -zl := by
    unfold Interval.negPart; rw [max_eq_right hzl]; ring
  have hpzu : Interval.posPart zu = zu := by
    unfold Interval.posPart; rw [max_eq_left hzu]
  simp only [krMul]
  rw [hpzl, hnzu, hnzl, hpzu]
  simp only [mul_zero, zero_mul, sub_zero, zero_sub, max_self]

lemma relativeNarrowness_eq_neg_ratio {z : Interval}
    (hz : FormalAECore.zeroProperSubset z) :
    FormalAECore.relativeNarrowness z =
      - min (-z.lower) z.upper / max (-z.lower) z.upper := by
  rcases z with ⟨zl, zu⟩
  unfold FormalAECore.zeroProperSubset at hz
  rcases hz with ⟨hzl, hzu, _⟩
  change zl ≤ 0 at hzl
  change 0 ≤ zu at hzu
  unfold FormalAECore.relativeNarrowness
  rw [abs_of_nonpos hzl, abs_of_nonneg hzu]
  by_cases h : -zl ≤ zu
  · rw [if_pos h, min_def, max_def]
    simp [h]
    try ring
  · have h' : zu ≤ -zl := le_of_lt (lt_of_not_ge h)
    rw [if_neg h, min_def, max_def]
    simp [h, h']
    try ring

lemma krMul_eq_of_chi_ge {a x y : Interval}
    (ha : FormalAECore.zeroProperSubset a)
    (hx : FormalAECore.zeroProperSubset x)
    (hxy : Included x y)
    (hchi : FormalAECore.relativeNarrowness a ≥
      FormalAECore.relativeNarrowness x) :
    krMul a x = krMul a y → x = y := by
  intro heq
  rcases a with ⟨al, au⟩
  rcases x with ⟨xl, xu⟩
  rcases y with ⟨yl, yu⟩
  unfold FormalAECore.zeroProperSubset at ha hx
  rcases ha with ⟨hal, hau, hasign⟩
  rcases hx with ⟨hxl, hxu, hxsign⟩
  change xl ≤ 0 at hxl
  change 0 ≤ xu at hxu
  rcases hxy with ⟨hyxl, hxyu⟩
  change yl ≤ xl at hyxl
  change xu ≤ yu at hxyu
  have hyl : yl ≤ 0 := le_trans hyxl hxl
  have hyu : 0 ≤ yu := le_trans hxu hxyu
  have hP : 0 ≤ Interval.posPart au := FormalAEInnerEstimate.posPart_nonneg au
  have hN : 0 ≤ Interval.negPart al := FormalAEInnerEstimate.negPart_nonneg al
  have hp : 0 ≤ -xl := by linarith
  have hq : 0 ≤ xu := hxu
  have hpy : -xl ≤ -yl := by linarith
  have hqy : xu ≤ yu := hxyu
  have hK : 0 < max (Interval.posPart au) (Interval.negPart al) := by
    rcases hasign with hneg | hpos
    · have hpos' : 0 < Interval.negPart al := by
        unfold Interval.negPart
        rw [max_eq_right (le_of_lt hneg)]
        linarith
      exact lt_of_lt_of_le hpos' (le_max_right _ _)
    · have hpos' : 0 < Interval.posPart au := by
        unfold Interval.posPart
        rw [max_eq_left (le_of_lt hpos)]
        exact hpos
      exact lt_of_lt_of_le hpos' (le_max_left _ _)
  have hmaxX : 0 < max (-xl) xu := by
    rcases hxsign with h | h
    · have : 0 < -xl := by linarith
      exact lt_of_lt_of_le this (le_max_left _ _)
    · exact lt_of_lt_of_le h (le_max_right _ _)
  have hP' : Interval.posPart au = au := by
    unfold Interval.posPart
    rw [max_eq_left hau]
  have hN' : Interval.negPart al = -al := by
    unfold Interval.negPart
    rw [max_eq_right hal]
    ring
  have hchi_a := relativeNarrowness_eq_neg_ratio ⟨hal, hau, hasign⟩
  have hchi_x := relativeNarrowness_eq_neg_ratio ⟨hxl, hxu, hxsign⟩
  have hchi := hchi
  rw [hchi_a, hchi_x] at hchi
  simp only at hchi
  have hchiPN :
      -min (Interval.posPart au) (Interval.negPart al) /
          max (Interval.posPart au) (Interval.negPart al) ≥
        -min (-xl) xu / max (-xl) xu := by
    have e1 : min (Interval.posPart au) (Interval.negPart al) = min (-al) au := by
      rw [hP', hN', min_comm]
    have e2 : max (Interval.posPart au) (Interval.negPart al) = max (-al) au := by
      rw [hP', hN', max_comm]
    rw [e1, e2]
    exact hchi
  have hstep :
      (-min (-xl) xu) * max (Interval.posPart au) (Interval.negPart al) ≤
        (-min (Interval.posPart au) (Interval.negPart al)) * max (-xl) xu := by
    have h1 : -min (-xl) xu ≤
        (-min (Interval.posPart au) (Interval.negPart al) /
          max (Interval.posPart au) (Interval.negPart al)) * max (-xl) xu := by
      have hmul := mul_le_mul_of_nonneg_right hchiPN (le_of_lt hmaxX)
      rwa [div_mul_cancel₀] at hmul
      exact ne_of_gt hmaxX
    have h2 := mul_le_mul_of_nonneg_right h1 (le_of_lt hK)
    have h3 : ((-min (Interval.posPart au) (Interval.negPart al) /
          max (Interval.posPart au) (Interval.negPart al)) * max (-xl) xu) *
          max (Interval.posPart au) (Interval.negPart al) =
        (-min (Interval.posPart au) (Interval.negPart al)) * max (-xl) xu := by
      rw [mul_assoc, mul_comm (max (-xl) xu), ← mul_assoc,
        div_mul_cancel₀ _ (ne_of_gt hK)]
    rwa [h3] at h2
  have hdom :
      min (Interval.posPart au) (Interval.negPart al) * max (-xl) xu ≤
        max (Interval.posPart au) (Interval.negPart al) * min (-xl) xu := by
    nlinarith [hstep]
  have hlow := congrArg Interval.lower heq
  have hup := congrArg Interval.upper heq
  rw [krMul_lower_eq_of_contains hxl hxu,
      krMul_lower_eq_of_contains hyl hyu] at hlow
  rw [krMul_upper_eq_of_contains hxl hxu,
      krMul_upper_eq_of_contains hyl hyu] at hup
  simp only at hlow hup
  rw [hP', hN'] at hlow hup
  have h1 :
      max (Interval.posPart au * -xl) (Interval.negPart al * xu) =
        max (Interval.posPart au * -yl) (Interval.negPart al * yu) := by
    rw [hP', hN']
    linarith
  have h2 :
      max (Interval.posPart au * xu) (Interval.negPart al * -xl) =
        max (Interval.posPart au * yu) (Interval.negPart al * -yl) := by
    rw [hP', hN']
    linarith
  obtain ⟨hp_eq, hq_eq⟩ :=
    max_pair_injective hP hN hp hq hpy hqy hK hdom h1 h2
  ext
  · linarith
  · linarith

lemma krMul_ne_of_chi_ge {a x y : Interval}
    (ha : FormalAECore.zeroProperSubset a)
    (hx : FormalAECore.zeroProperSubset x)
    (hxy : Included x y)
    (hchi : FormalAECore.relativeNarrowness a ≥
      FormalAECore.relativeNarrowness x)
    (hne : x ≠ y) :
    krMul a x ≠ krMul a y := by
  intro heq
  exact hne (krMul_eq_of_chi_ge ha hx hxy hchi heq)

lemma krMul_eq_zero_of_properSubsetOfZero_of_contains {b y : Interval}
    (hb : FormalAECore.properSubsetOfZero b)
    (hy : FormalAECore.containsZero y) (hyp : y.IsProper) :
    krMul b y = zeroInterval := by
  rcases b with ⟨bl, bu⟩
  rcases y with ⟨yl, yu⟩
  unfold FormalAECore.containsZero at hy
  unfold FormalAECore.properSubsetOfZero at hb
  simp only at hy hb
  change yl ≤ yu at hyp
  have hyl : yl ≤ 0 := by
    have hmin : min yl yu = yl := by rw [min_def]; simp [hyp]
    rw [hmin] at hy
    exact hy.1
  have hyu : 0 ≤ yu := by
    have hmax : max yl yu = yu := by rw [max_def]; simp [hyp]
    rw [hmax] at hy
    exact hy.2
  have hpbu : Interval.posPart bu = 0 := by
    unfold Interval.posPart; rw [max_eq_right hb.2.1]
  have hnbl : Interval.negPart bl = 0 := by
    unfold Interval.negPart; rw [max_eq_left hb.1]; ring
  ext
  · rw [krMul_lower_eq_of_contains hyl hyu]
    simp [hpbu, hnbl, zeroInterval]
  · rw [krMul_upper_eq_of_contains hyl hyu]
    simp [hpbu, hnbl, zeroInterval]

lemma krMul_ne_zero_of_properSubsetOfZero {b x : Interval}
    (hb : FormalAECore.properSubsetOfZero b)
    (hx : x.IsProper) (hx0 : ¬ FormalAECore.containsZero x) :
    krMul b x ≠ zeroInterval := by
  intro h
  rcases b with ⟨bl, bu⟩
  rcases x with ⟨xl, xu⟩
  unfold FormalAECore.properSubsetOfZero at hb
  unfold FormalAECore.containsZero at hx0
  change xl ≤ xu at hx
  have h_b : bu < bl := by
    rcases hb.2.2 with h' | h' <;> linarith [hb.1, hb.2.1]
  have h_x : 0 < xl * xu := by
    have hmin : min xl xu = xl := by rw [min_def]; simp [hx]
    have hmax : max xl xu = xu := by rw [max_def]; simp [hx]
    rw [hmin, hmax] at hx0
    by_cases h' : xl ≤ 0
    · have hxu : xu < 0 := by
        by_contra hc
        exact hx0 ⟨h', not_lt.mp hc⟩
      nlinarith
    · have hxl : 0 < xl := lt_of_not_ge h'
      nlinarith
  have hlow := congrArg Interval.lower h
  have hup := congrArg Interval.upper h
  simp only [krMul, zeroInterval, Interval.posPart_eq_ite,
    Interval.negPart_eq_ite, max_def] at hlow hup
  split_ifs at hlow hup <;> nlinarith

lemma krMul_ne_of_contains_zero {a b x y : Interval}
    (ha : FormalAECore.zeroProperSubset a)
    (hb : FormalAECore.properSubsetOfZero b)
    (hx : x.IsProper) (hx0 : ¬ FormalAECore.containsZero x)
    (hxy : Included x y) (hy0 : FormalAECore.containsZero y) :
    krMul b x ≠ krMul b y := by
  have hyp : y.IsProper := by
    rcases hxy with ⟨h1, h2⟩
    change y.lower ≤ x.lower at h1
    change x.upper ≤ y.upper at h2
    change y.lower ≤ y.upper
    change x.lower ≤ x.upper at hx
    linarith
  have hyzero : krMul b y = zeroInterval :=
    krMul_eq_zero_of_properSubsetOfZero_of_contains hb hy0 hyp
  have hxne : krMul b x ≠ zeroInterval :=
    krMul_ne_zero_of_properSubsetOfZero hb hx hx0
  intro h
  exact hxne (by rw [h, hyzero])

lemma krMul_of_properSubsetOfZero_positive {b z : Interval}
    (hb : FormalAECore.properSubsetOfZero b)
    (hz : 0 ≤ z.lower) (hzp : z.IsProper) :
    krMul b z = ⟨z.lower * b.lower, z.lower * b.upper⟩ := by
  rcases b with ⟨bl, bu⟩
  rcases z with ⟨zl, zu⟩
  unfold FormalAECore.properSubsetOfZero at hb
  change zl ≤ zu at hzp
  have hzu : 0 ≤ zu := le_trans hz hzp
  have hpzl : Interval.posPart zl = zl := by
    unfold Interval.posPart; rw [max_eq_left hz]
  have hnzu : Interval.negPart zu = 0 := by
    unfold Interval.negPart; rw [max_eq_left hzu]; ring
  have hnzl : Interval.negPart zl = 0 := by
    unfold Interval.negPart; rw [max_eq_left hz]; ring
  have hpzu : Interval.posPart zu = zu := by
    unfold Interval.posPart; rw [max_eq_left hzu]
  have hpbl : Interval.posPart bl = bl := by
    unfold Interval.posPart; rw [max_eq_left hb.1]
  have hnbu : Interval.negPart bu = -bu := by
    unfold Interval.negPart; rw [max_eq_right hb.2.1]; ring
  have hpbu : Interval.posPart bu = 0 := by
    unfold Interval.posPart; rw [max_eq_right hb.2.1]
  have hnbl : Interval.negPart bl = 0 := by
    unfold Interval.negPart; rw [max_eq_left hb.1]; ring
  ext
  · simp only [krMul]
    rw [hpzl, hnzu, hnzl, hpzu, hpbl, hnbu, hpbu, hnbl]
    simp only [mul_zero, zero_mul, sub_zero, zero_sub, max_self]
    rw [max_eq_left (mul_nonneg hb.1 hz)]
    ring
  · simp only [krMul]
    rw [hpzl, hnzu, hnzl, hpzu, hpbl, hnbu, hpbu, hnbl]
    simp only [mul_zero, zero_mul, sub_zero, zero_sub, max_self]
    rw [max_eq_right (mul_nonneg (neg_nonneg.mpr hb.2.1) hz)]
    ring

lemma krMul_of_contains_positive {a z : Interval}
    (hz : 0 ≤ z.lower) (hzp : z.IsProper) :
    krMul a z =
      ⟨Interval.posPart a.lower * z.lower -
          Interval.negPart a.lower * z.upper,
       Interval.posPart a.upper * z.upper -
          Interval.negPart a.upper * z.lower⟩ := by
  rcases a with ⟨al, au⟩
  rcases z with ⟨zl, zu⟩
  change zl ≤ zu at hzp
  have hzu : 0 ≤ zu := le_trans hz hzp
  have hpzl : Interval.posPart zl = zl := by
    unfold Interval.posPart; rw [max_eq_left hz]
  have hnzu : Interval.negPart zu = 0 := by
    unfold Interval.negPart; rw [max_eq_left hzu]; ring
  have hnzl : Interval.negPart zl = 0 := by
    unfold Interval.negPart; rw [max_eq_left hz]; ring
  have hpzu : Interval.posPart zu = zu := by
    unfold Interval.posPart; rw [max_eq_left hzu]
  ext
  · simp only [krMul]
    rw [hpzl, hnzu, hnzl, hpzu]
    simp only [mul_zero, zero_mul, sub_zero, zero_sub, max_self]
    rw [max_eq_left (mul_nonneg (FormalAEInnerEstimate.posPart_nonneg al) hz),
      max_eq_right (mul_nonneg (FormalAEInnerEstimate.negPart_nonneg al) hzu)]
  · simp only [krMul]
    rw [hpzl, hnzu, hnzl, hpzu]
    simp only [mul_zero, zero_mul, sub_zero, zero_sub, max_self]
    rw [max_eq_left (mul_nonneg (FormalAEInnerEstimate.posPart_nonneg au) hzu),
      max_eq_right (mul_nonneg (FormalAEInnerEstimate.negPart_nonneg au) hz)]

lemma krMul_injective_of_positive {a b x y : Interval}
    (ha : FormalAECore.zeroProperSubset a)
    (hb : FormalAECore.properSubsetOfZero b)
    (hx : x.IsProper) (hxy : Included x y)
    (hxpos : 0 < x.lower) (hypos : 0 < y.lower) :
    krMul a x = krMul a y → krMul b x = krMul b y → x = y := by
  intro h1 h2
  rcases a with ⟨al, au⟩
  rcases b with ⟨bl, bu⟩
  rcases x with ⟨xl, xu⟩
  rcases y with ⟨yl, yu⟩
  have hx' : (⟨xl, xu⟩ : Interval).IsProper := hx
  change xl ≤ xu at hx
  rcases hxy with ⟨hyl, hxu_yu⟩
  change yl ≤ xl at hyl
  change xu ≤ yu at hxu_yu
  have hxpos' : 0 < xl := hxpos
  have hypos' : 0 < yl := hypos
  have hyp : (⟨yl, yu⟩ : Interval).IsProper := by
    change yl ≤ yu
    linarith
  have hxl : xl = yl := by
    rw [krMul_of_properSubsetOfZero_positive hb (le_of_lt hxpos') hx',
      krMul_of_properSubsetOfZero_positive hb (le_of_lt hypos') hyp] at h2
    have hb' := hb
    unfold FormalAECore.properSubsetOfZero at hb'
    rcases hb'.2.2 with h | h
    · have hcongr := congrArg Interval.lower h2
      simp only [Interval.lower] at hcongr
      nlinarith
    · have hcongr := congrArg Interval.upper h2
      simp only [Interval.upper] at hcongr
      nlinarith
  have hxu : xu = yu := by
    rw [krMul_of_contains_positive (le_of_lt hxpos') hx',
      krMul_of_contains_positive (le_of_lt hypos') hyp] at h1
    have ha' := ha
    unfold FormalAECore.zeroProperSubset at ha'
    have hlow := congrArg Interval.lower h1
    have hup := congrArg Interval.upper h1
    simp only [Interval.lower, Interval.upper] at hlow hup
    rw [hxl] at hlow hup
    have hneg : Interval.negPart al * (xu - yu) = 0 := by linarith
    have hpos : Interval.posPart au * (xu - yu) = 0 := by linarith
    rcases ha'.2.2 with h | h
    · have hN : 0 < Interval.negPart al := by
        unfold Interval.negPart
        rw [max_eq_right (le_of_lt h)]
        linarith
      nlinarith
    · have hP : 0 < Interval.posPart au := by
        unfold Interval.posPart
        rw [max_eq_left (le_of_lt h)]
        exact h
      nlinarith
  ext
  · exact hxl
  · exact hxu

lemma krMul_of_properSubsetOfZero_negative {b z : Interval}
    (hb : FormalAECore.properSubsetOfZero b)
    (hz : z.upper < 0) (hzp : z.IsProper) :
    krMul b z = ⟨b.upper * z.upper, b.lower * z.upper⟩ := by
  rcases b with ⟨bl, bu⟩
  rcases z with ⟨zl, zu⟩
  unfold FormalAECore.properSubsetOfZero at hb
  change zl ≤ zu at hzp
  have hzl : zl < 0 := lt_of_le_of_lt hzp hz
  have hpzl : Interval.posPart zl = 0 := by
    unfold Interval.posPart; rw [max_eq_right (le_of_lt hzl)]
  have hnzu : Interval.negPart zu = -zu := by
    unfold Interval.negPart; rw [max_eq_right (le_of_lt hz)]; ring
  have hnzl : Interval.negPart zl = -zl := by
    unfold Interval.negPart; rw [max_eq_right (le_of_lt hzl)]; ring
  have hpzu : Interval.posPart zu = 0 := by
    unfold Interval.posPart; rw [max_eq_right (le_of_lt hz)]
  have hpbl : Interval.posPart bl = bl := by
    unfold Interval.posPart; rw [max_eq_left hb.1]
  have hnbu : Interval.negPart bu = -bu := by
    unfold Interval.negPart; rw [max_eq_right hb.2.1]; ring
  have hpbu : Interval.posPart bu = 0 := by
    unfold Interval.posPart; rw [max_eq_right hb.2.1]
  have hnbl : Interval.negPart bl = 0 := by
    unfold Interval.negPart; rw [max_eq_left hb.1]; ring
  ext
  · simp only [krMul]
    rw [hpzl, hnzu, hnzl, hpzu, hpbl, hnbu, hpbu, hnbl]
    simp only [mul_zero, zero_mul, sub_zero, zero_sub, max_self]
    rw [max_eq_right (mul_nonneg (neg_nonneg.mpr hb.2.1)
      (neg_nonneg.mpr (le_of_lt hz)))]
    ring
  · simp only [krMul]
    rw [hpzl, hnzu, hnzl, hpzu, hpbl, hnbu, hpbu, hnbl]
    simp only [mul_zero, zero_mul, sub_zero, zero_sub, max_self]
    rw [max_eq_left (mul_nonneg hb.1 (neg_nonneg.mpr (le_of_lt hz)))]
    ring

lemma krMul_of_contains_negative {a z : Interval}
    (hzu : z.upper ≤ 0) (hzp : z.IsProper) :
    krMul a z =
      ⟨Interval.negPart a.upper * -z.upper -
          Interval.posPart a.upper * -z.lower,
       Interval.negPart a.lower * -z.lower -
          Interval.posPart a.lower * -z.upper⟩ := by
  rcases a with ⟨al, au⟩
  rcases z with ⟨zl, zu⟩
  change zl ≤ zu at hzp
  have hzl : zl ≤ 0 := le_trans hzp hzu
  have hpzl : Interval.posPart zl = 0 := by
    unfold Interval.posPart; rw [max_eq_right hzl]
  have hnzu : Interval.negPart zu = -zu := by
    unfold Interval.negPart; rw [max_eq_right hzu]; ring
  have hnzl : Interval.negPart zl = -zl := by
    unfold Interval.negPart; rw [max_eq_right hzl]; ring
  have hpzu : Interval.posPart zu = 0 := by
    unfold Interval.posPart; rw [max_eq_right hzu]
  ext
  · simp only [krMul]
    rw [hpzl, hnzu, hnzl, hpzu]
    simp only [mul_zero, zero_mul, sub_zero, zero_sub, max_self]
    rw [max_eq_right (mul_nonneg (FormalAEInnerEstimate.negPart_nonneg au) (by linarith)),
      max_eq_left (mul_nonneg (FormalAEInnerEstimate.posPart_nonneg au) (by linarith))]
  · simp only [krMul]
    rw [hpzl, hnzu, hnzl, hpzu]
    simp only [mul_zero, zero_mul, sub_zero, zero_sub, max_self]
    rw [max_eq_right (mul_nonneg (FormalAEInnerEstimate.negPart_nonneg al) (by linarith)),
      max_eq_left (mul_nonneg (FormalAEInnerEstimate.posPart_nonneg al) (by linarith))]

lemma krMul_injective_of_negative {a b x y : Interval}
    (ha : FormalAECore.zeroProperSubset a)
    (hb : FormalAECore.properSubsetOfZero b)
    (hx : x.IsProper) (hxy : Included x y)
    (hxneg : x.upper < 0) (hyneg : y.upper < 0) :
    krMul a x = krMul a y → krMul b x = krMul b y → x = y := by
  intro h1 h2
  rcases a with ⟨al, au⟩
  rcases b with ⟨bl, bu⟩
  rcases x with ⟨xl, xu⟩
  rcases y with ⟨yl, yu⟩
  have hx' : (⟨xl, xu⟩ : Interval).IsProper := hx
  change xl ≤ xu at hx
  rcases hxy with ⟨hyl, hxu_yu⟩
  change yl ≤ xl at hyl
  change xu ≤ yu at hxu_yu
  have hxneg' : xu < 0 := hxneg
  have hyneg' : yu < 0 := hyneg
  have hyp : (⟨yl, yu⟩ : Interval).IsProper := by
    change yl ≤ yu
    linarith
  have hxu : xu = yu := by
    rw [krMul_of_properSubsetOfZero_negative hb hxneg' hx',
      krMul_of_properSubsetOfZero_negative hb hyneg' hyp] at h2
    have hb' := hb
    unfold FormalAECore.properSubsetOfZero at hb'
    rcases hb'.2.2 with h | h
    · have hcongr := congrArg Interval.upper h2
      simp only [Interval.upper] at hcongr
      nlinarith
    · have hcongr := congrArg Interval.lower h2
      simp only [Interval.lower] at hcongr
      nlinarith
  have hxl : xl = yl := by
    rw [krMul_of_contains_negative (le_of_lt hxneg') hx',
      krMul_of_contains_negative (le_of_lt hyneg') hyp] at h1
    have ha' := ha
    unfold FormalAECore.zeroProperSubset at ha'
    have hlow := congrArg Interval.lower h1
    have hup := congrArg Interval.upper h1
    simp only [Interval.lower, Interval.upper] at hlow hup
    rw [hxu] at hlow hup
    have hneg : Interval.negPart al * (xl - yl) = 0 := by linarith
    have hpos : Interval.posPart au * (xl - yl) = 0 := by linarith
    rcases ha'.2.2 with h | h
    · have hN : 0 < Interval.negPart al := by
        unfold Interval.negPart
        rw [max_eq_right (le_of_lt h)]
        linarith
      nlinarith
    · have hP : 0 < Interval.posPart au := by
        unfold Interval.posPart
        rw [max_eq_left (le_of_lt h)]
        exact h
      nlinarith
  ext
  · exact hxl
  · exact hxu

lemma sign_of_not_contains {x : Interval}
    (hx0 : ¬ FormalAECore.containsZero x) :
    0 < x.lower ∨ x.upper < 0 := by
  by_cases h : x.lower ≤ 0
  · right
    by_contra hc
    have hxu : 0 ≤ x.upper := not_lt.mp hc
    exact hx0 ⟨le_trans (min_le_left _ _) h,
      le_trans hxu (le_max_right _ _)⟩
  · left
    exact lt_of_not_ge h

lemma krMul_opposite_strict {a b x y : Interval}
    (ha : FormalAECore.zeroProperSubset a)
    (hb : FormalAECore.properSubsetOfZero b)
    (hx : x.IsProper)
    (hx0 : ¬ FormalAECore.containsZero x)
    (hxy : Included x y)
    (hne : x ≠ y) :
    krMul a x ≠ krMul a y ∨ krMul b x ≠ krMul b y := by
  by_contra h
  push_neg at h
  obtain ⟨h1, h2⟩ := h
  have hyp : y.IsProper := by
    rcases hxy with ⟨hyl, hxu_yu⟩
    change y.lower ≤ x.lower at hyl
    change x.upper ≤ y.upper at hxu_yu
    change x.lower ≤ x.upper at hx
    change y.lower ≤ y.upper
    linarith
  by_cases hy0 : FormalAECore.containsZero y
  · exact krMul_ne_of_contains_zero ha hb hx hx0 hxy hy0 h2
  · rcases sign_of_not_contains hx0 with hpos | hneg
    · have hypos : 0 < y.lower := by
        rcases sign_of_not_contains hy0 with h | h
        · exact h
        · exfalso
          rcases hxy with ⟨_, h2'⟩
          change x.upper ≤ y.upper at h2'
          change x.lower ≤ x.upper at hx
          linarith
      exact hne (krMul_injective_of_positive ha hb hx hxy hpos hypos h1 h2)
    · have hyneg : y.upper < 0 := by
        rcases sign_of_not_contains hy0 with h | h
        · exfalso
          rcases hxy with ⟨h1', _⟩
          change y.lower ≤ x.lower at h1'
          change x.lower ≤ x.upper at hx
          linarith
        · exact h
      exact hne (krMul_injective_of_negative ha hb hx hxy hneg hyneg h1 h2)

lemma avoidsZero_of_not_containsZero {value : Interval}
    (h : ¬ FormalAECore.containsZero value) : avoidsZero value := by
  have h' : 0 < min value.lower value.upper ∨
      max value.lower value.upper < 0 := by
    by_cases h1 : 0 < min value.lower value.upper
    · exact Or.inl h1
    · right
      by_contra h2
      exact h ⟨le_of_not_gt h1, le_of_not_gt h2⟩
  rcases h' with hmin | hmax
  · left
    exact ⟨lt_of_lt_of_le hmin (min_le_left _ _),
      lt_of_lt_of_le hmin (min_le_right _ _)⟩
  · right
    exact ⟨lt_of_le_of_lt (le_max_left _ _) hmax,
      lt_of_le_of_lt (le_max_right _ _) hmax⟩

lemma productAt_box_strict_of_term_ne {m n : Nat}
    (A : Fin m → Fin n → Interval)
    {x y : Fin n → Interval} (hxy : ∀ k, Included (x k) (y k))
    {k : Fin n} {i : Fin m}
    (hterm_ne : krMul (A i k) (x k) ≠ krMul (A i k) (y k)) :
    Included (FormalAECore.productAt A x i)
        (FormalAECore.productAt A y i) ∧
      FormalAECore.productAt A x i ≠ FormalAECore.productAt A y i := by
  have hterm : ∀ j, Included (krMul (A i j) (x j)) (krMul (A i j) (y j)) :=
    fun j => FormalAEInnerEstimate.included_krMul_of_right (hxy j)
  constructor
  · constructor
    · show (∑ j, (krMul (A i j) (y j)).lower) ≤
        ∑ j, (krMul (A i j) (x j)).lower
      exact Finset.sum_le_sum (fun j _ => (hterm j).1)
    · show (∑ j, (krMul (A i j) (x j)).upper) ≤
        ∑ j, (krMul (A i j) (y j)).upper
      exact Finset.sum_le_sum (fun j _ => (hterm j).2)
  · intro heq
    have hlower := congrArg Interval.lower heq
    have hupper := congrArg Interval.upper heq
    simp only [FormalAECore.productAt] at hlower hupper
    have hterm_strict :
        Included (krMul (A i k) (x k)) (krMul (A i k) (y k)) ∧
          krMul (A i k) (x k) ≠ krMul (A i k) (y k) :=
      ⟨hterm k, hterm_ne⟩
    rcases endpoint_strict_of_included_ne hterm_strict.1 hterm_strict.2 with
      hstrict | hstrict
    · have hlt : (∑ j, (krMul (A i j) (y j)).lower) <
          ∑ j, (krMul (A i j) (x j)).lower :=
        Finset.sum_lt_sum (fun j _ => (hterm j).1)
          ⟨k, Finset.mem_univ k, hstrict⟩
      linarith
    · have hlt : (∑ j, (krMul (A i j) (x j)).upper) <
          ∑ j, (krMul (A i j) (y j)).upper :=
        Finset.sum_lt_sum (fun j _ => (hterm j).2)
          ⟨k, Finset.mem_univ k, hstrict⟩
      linarith

lemma maximal_of_column_criterion {m n : Nat}
    (Ac : FormalAECore.Matrix m n) (bc : FormalAECore.Vector m)
    (x : FormalAECore.Vector n)
    (hformal : ∀ i, FormalAECore.rowFormal Ac x bc i)
    (hproper : FormalAECore.solutionProper x)
    (hcrit : ∀ k, FormalAECore.columnMaximalityHolds Ac x k) :
    MaximalInner Ac bc x := by
  constructor
  · exact innerEstimate_of_formal_solution Ac bc x hformal
  · intro y hyinner hxy
    by_contra hne
    obtain ⟨k, hk⟩ : ∃ k, x k ≠ y k := by
      by_contra h
      push_neg at h
      exact hne (funext h).symm
    have hrow : ∃ i, krMul (Ac i k) (x k) ≠ krMul (Ac i k) (y k) := by
      rcases hcrit k with hi | hii | hiii | hiv
      · obtain ⟨i, hi0⟩ := hi
        exact ⟨i, KaucherStrictMonotonicity.krMul_strict_right
          (avoidsZero_of_not_containsZero hi0) hk⟩
      · obtain ⟨hxk, hx0, ⟨i, hi_a⟩, ⟨j, hj_b⟩⟩ := hii
        rcases krMul_opposite_strict hi_a hj_b hxk hx0 (hxy k) hk with h | h
        · exact ⟨i, h⟩
        · exact ⟨j, h⟩
      · obtain ⟨hxk, hxzero, ⟨i, hi_a⟩⟩ := hiii
        refine ⟨i, ?_⟩
        rw [hxzero, krMul_zero_right]
        exact (krMul_ne_zero_of_zeroProperSubset hi_a
          (by simpa [hxzero] using hxy k)
          (by intro h; exact hk (by rw [hxzero, h]))).symm
      · obtain ⟨hxk, hzx, ⟨i, hi_a, hchi⟩⟩ := hiv
        exact ⟨i, krMul_ne_of_chi_ge hi_a hzx (hxy k) hchi hk⟩
    obtain ⟨i, hi⟩ := hrow
    have hstrict := productAt_box_strict_of_term_ne Ac hxy hi
    have heqbc : FormalAECore.productAt Ac x i = bc i := by
      ext
      · exact (hformal i).1
      · exact (hformal i).2
    have hnot : ¬ Included (FormalAECore.productAt Ac y i) (bc i) := by
      intro hinc
      rw [heqbc] at hstrict
      exact hstrict.2 (Included_antisymm hstrict.1 hinc)
    have hyproper : ∀ j, (y j).IsProper := by
      intro j
      have h1 := (hxy j).1
      have h2 := (hxy j).2
      have hp := hproper j
      change (x j).lower ≤ (x j).upper at hp
      change (y j).lower ≤ (x j).lower at h1
      change (x j).upper ≤ (y j).upper at h2
      change (y j).lower ≤ (y j).upper
      linarith
    obtain ⟨point, hmem, hpt⟩ :=
      exists_point_not_included Ac y hyproper bc i hnot
    exact hpt (hyinner point hmem i)

lemma krMul_eq_of_productAt_eq {m n : Nat}
    (A : Fin m → Fin n → Interval)
    {x y : Fin n → Interval} (i : Fin m) {k : Fin n}
    (hother : ∀ j, j ≠ k → x j = y j)
    (heq : FormalAECore.productAt A x i = FormalAECore.productAt A y i) :
    krMul (A i k) (x k) = krMul (A i k) (y k) := by
  have hlow := congrArg Interval.lower heq
  have hup := congrArg Interval.upper heq
  simp only [FormalAECore.productAt] at hlow hup
  have hlow_other :
      ∑ j ∈ Finset.univ.erase k, (krMul (A i j) (x j)).lower =
        ∑ j ∈ Finset.univ.erase k, (krMul (A i j) (y j)).lower := by
    apply Finset.sum_congr rfl
    intro j hj
    rw [hother j (Finset.ne_of_mem_erase hj)]
  have hup_other :
      ∑ j ∈ Finset.univ.erase k, (krMul (A i j) (x j)).upper =
        ∑ j ∈ Finset.univ.erase k, (krMul (A i j) (y j)).upper := by
    apply Finset.sum_congr rfl
    intro j hj
    rw [hother j (Finset.ne_of_mem_erase hj)]
  have hsplit_x_low :=
    Finset.add_sum_erase Finset.univ
      (fun j => (krMul (A i j) (x j)).lower) (Finset.mem_univ k)
  have hsplit_y_low :=
    Finset.add_sum_erase Finset.univ
      (fun j => (krMul (A i j) (y j)).lower) (Finset.mem_univ k)
  have hsplit_x_up :=
    Finset.add_sum_erase Finset.univ
      (fun j => (krMul (A i j) (x j)).upper) (Finset.mem_univ k)
  have hsplit_y_up :=
    Finset.add_sum_erase Finset.univ
      (fun j => (krMul (A i j) (y j)).upper) (Finset.mem_univ k)
  rw [← hsplit_x_low, ← hsplit_y_low] at hlow
  rw [← hsplit_x_up, ← hsplit_y_up] at hup
  ext
  · linarith
  · linarith

lemma krMul_eq_extend_down_of_contains {a x : Interval}
    (hx : x.IsProper) (hxpos : 0 < x.lower)
    (ha : a.lower ≤ 0 ∧ 0 ≤ a.upper) :
    krMul a ⟨x.lower / 2, x.upper⟩ = krMul a x := by
  have hyl : 0 ≤ (⟨x.lower / 2, x.upper⟩ : Interval).lower := by
    change 0 ≤ x.lower / 2
    linarith
  have hyp : (⟨x.lower / 2, x.upper⟩ : Interval).IsProper := by
    change x.lower / 2 ≤ x.upper
    change x.lower ≤ x.upper at hx
    linarith
  rw [krMul_of_contains_positive hyl hyp,
    krMul_of_contains_positive (le_of_lt hxpos) hx]
  have hp : Interval.posPart a.lower = 0 := by
    unfold Interval.posPart; rw [max_eq_right ha.1]
  have hn : Interval.negPart a.upper = 0 := by
    unfold Interval.negPart; rw [max_eq_left ha.2]; ring
  rw [hp, hn]
  ring

lemma krMul_eq_extend_up_of_subsetZero {a x : Interval}
    (hx : x.IsProper) (hxpos : 0 < x.lower)
    (ha : 0 ≤ a.lower ∧ a.upper ≤ 0) :
    krMul a ⟨x.lower, x.upper + 1⟩ = krMul a x := by
  have hyp : (⟨x.lower, x.upper + 1⟩ : Interval).IsProper := by
    change x.lower ≤ x.upper + 1
    change x.lower ≤ x.upper at hx
    linarith
  rw [krMul_of_contains_positive
      (z := (⟨x.lower, x.upper + 1⟩ : Interval))
      (by change 0 ≤ x.lower; linarith) hyp,
    krMul_of_contains_positive (le_of_lt hxpos) hx]
  have hn : Interval.negPart a.lower = 0 := by
    unfold Interval.negPart; rw [max_eq_left ha.1]; ring
  have hp : Interval.posPart a.upper = 0 := by
    unfold Interval.posPart; rw [max_eq_right ha.2]
  rw [hn, hp]
  ring

lemma krMul_eq_extend_down_of_subsetZero {a x : Interval}
    (hx : x.IsProper) (hxneg : x.upper < 0)
    (ha : 0 ≤ a.lower ∧ a.upper ≤ 0) :
    krMul a ⟨x.lower - 1, x.upper⟩ = krMul a x := by
  have hyu : (⟨x.lower - 1, x.upper⟩ : Interval).upper ≤ 0 := by
    change x.upper ≤ 0
    linarith
  have hyp : (⟨x.lower - 1, x.upper⟩ : Interval).IsProper := by
    change x.lower - 1 ≤ x.upper
    change x.lower ≤ x.upper at hx
    linarith
  rw [krMul_of_contains_negative
      (z := (⟨x.lower - 1, x.upper⟩ : Interval)) hyu hyp,
    krMul_of_contains_negative (le_of_lt hxneg) hx]
  have hpau : Interval.posPart a.upper = 0 := by
    unfold Interval.posPart; rw [max_eq_right ha.2]
  have hnal : Interval.negPart a.lower = 0 := by
    unfold Interval.negPart; rw [max_eq_left ha.1]; ring
  rw [hpau, hnal]
  ring

lemma krMul_eq_extend_up_of_contains {a x : Interval}
    (hx : x.IsProper) (hxneg : x.upper < 0)
    (ha : a.lower ≤ 0 ∧ 0 ≤ a.upper) :
    krMul a ⟨x.lower, x.upper / 2⟩ = krMul a x := by
  have hyu : (⟨x.lower, x.upper / 2⟩ : Interval).upper ≤ 0 := by
    change x.upper / 2 ≤ 0
    linarith
  have hyp : (⟨x.lower, x.upper / 2⟩ : Interval).IsProper := by
    change x.lower ≤ x.upper / 2
    change x.lower ≤ x.upper at hx
    linarith
  rw [krMul_of_contains_negative hyu hyp,
    krMul_of_contains_negative (le_of_lt hxneg) hx]
  have hpau : Interval.negPart a.upper = 0 := by
    unfold Interval.negPart; rw [max_eq_left ha.2]; ring
  have hpal : Interval.posPart a.lower = 0 := by
    unfold Interval.posPart; rw [max_eq_right ha.1]
  rw [hpau, hpal]
  ring

lemma krMul_eq_extend_of_singleton {a : Interval}
    (ha : 0 ≤ a.lower ∧ a.upper ≤ 0) :
    krMul a ⟨0, 1⟩ = krMul a zeroInterval := by
  have hy : (⟨0, 1⟩ : Interval).IsProper := by
    change (0 : ℚ) ≤ 1
    norm_num
  rw [krMul_of_contains_positive (le_refl (0 : ℚ)) hy, krMul_zero_right]
  have hn : Interval.negPart a.lower = 0 := by
    unfold Interval.negPart; rw [max_eq_left ha.1]; ring
  have hp : Interval.posPart a.upper = 0 := by
    unfold Interval.posPart; rw [max_eq_right ha.2]
  ext <;> simp [hn, hp, zeroInterval]



lemma products_lt_of_ratio {P N p q : ℚ}
    (hP : 0 ≤ P) (hN : 0 ≤ N) (hp : 0 ≤ p) (hq : 0 ≤ q)
    (hqpos : 0 < q)
    (hchi : p / q < min P N / max P N) :
    P * p < N * q ∧ N * p < P * q := by
  have hmin_nonneg : 0 ≤ min P N := le_min hP hN
  have hquot_nonneg : 0 ≤ p / q := div_nonneg hp hq
  have hmax_ge : 0 ≤ max P N := le_trans hP (le_max_left P N)
  have hmax_ne : max P N ≠ 0 := by
    intro hzero
    have hminzero : min P N = 0 := by
      have hle : min P N ≤ max P N := min_le_max
      rw [hzero] at hle
      exact le_antisymm hle hmin_nonneg
    rw [hzero, hminzero] at hchi
    simp only [zero_div] at hchi
    linarith
  have hmaxpos : 0 < max P N :=
    lt_of_le_of_ne hmax_ge (Ne.symm hmax_ne)
  have hcross : p * max P N < min P N * q :=
    (div_lt_div_iff₀ hqpos hmaxpos).mp hchi
  rcases le_total P N with hPN | hNP
  · have hmin : min P N = P := min_eq_left hPN
    have hmax : max P N = N := max_eq_right hPN
    rw [hmin, hmax] at hcross
    constructor
    · have h1 : P * p ≤ N * p := mul_le_mul_of_nonneg_right hPN hp
      have h2 : P * q ≤ N * q := mul_le_mul_of_nonneg_right hPN hq
      nlinarith
    · nlinarith
  · have hmin : min P N = N := min_eq_right hNP
    have hmax : max P N = P := max_eq_left hNP
    rw [hmin, hmax] at hcross
    constructor
    · nlinarith
    · have h1 : N * p ≤ P * p := mul_le_mul_of_nonneg_right hNP hp
      have h2 : N * q ≤ P * q := mul_le_mul_of_nonneg_right hNP hq
      nlinarith


lemma chi_lt_implies_interior {a x : Interval}
    (ha : FormalAECore.zeroProperSubset a)
    (hx : FormalAECore.zeroProperSubset x)
    (hchi : FormalAECore.relativeNarrowness a <
      FormalAECore.relativeNarrowness x) :
    0 < a.upper ∧ 0 < -a.lower := by
  rcases a with ⟨al, au⟩
  rcases x with ⟨xl, xu⟩
  unfold FormalAECore.zeroProperSubset at ha hx
  have hxnonpos : -min (-xl) xu / max (-xl) xu ≤ 0 := by
    have h1 : 0 ≤ min (-xl) xu := le_min (by linarith [hx.1]) hx.2.1
    have h2 : 0 ≤ max (-xl) xu :=
      le_trans (by linarith [hx.1]) (le_max_left _ _)
    exact div_nonpos_of_nonpos_of_nonneg (by linarith) h2
  have hchi' := hchi
  rw [relativeNarrowness_eq_neg_ratio ⟨ha.1, ha.2.1, ha.2.2⟩,
    relativeNarrowness_eq_neg_ratio ⟨hx.1, hx.2.1, hx.2.2⟩] at hchi'
  constructor
  · by_contra hc
    push_neg at hc
    have hmax : max (-al) au = -al := max_eq_left (by linarith)
    have hmin : min (-al) au = au := min_eq_right (by linarith)
    rw [hmax, hmin] at hchi'
    have hnonneg : 0 ≤ -au / -al := div_nonneg (by linarith) (by linarith)
    nlinarith
  · by_contra hc
    push_neg at hc
    have hal0 : -al = 0 := le_antisymm hc (by linarith)
    have hmax : max (-al) au = au := by
      rw [hal0]; exact max_eq_right ha.2.1
    have hmin : min (-al) au = 0 := by
      rw [hal0]; exact min_eq_left ha.2.1
    rw [hmax, hmin] at hchi'
    simp only [neg_zero, zero_div] at hchi'
    exact (not_lt_of_ge hxnonpos) hchi'


lemma relativeNarrowness_eq_neg_ratio_explicit {z : Interval}
    (hz : FormalAECore.zeroProperSubset z) :
    FormalAECore.relativeNarrowness z =
      - (min (-z.lower) z.upper / max (-z.lower) z.upper) := by
  rw [relativeNarrowness_eq_neg_ratio hz]
  ring

lemma exists_extend_down_of_chi_lt {a x : Interval}
    (hx : FormalAECore.zeroProperSubset x)
    (hxp : x.IsProper)
    (ha : FormalAECore.zeroProperSubset a)
    (hchi : FormalAECore.relativeNarrowness a <
      FormalAECore.relativeNarrowness x)
    (hpq : -x.lower ≤ x.upper) :
    ∃ y, Included x y ∧ x ≠ y ∧ krMul a y = krMul a x := by
  rcases a with ⟨al, au⟩
  rcases x with ⟨xl, xu⟩
  have hxsub : FormalAECore.zeroProperSubset ⟨xl, xu⟩ := hx
  have hasub : FormalAECore.zeroProperSubset ⟨al, au⟩ := ha
  unfold FormalAECore.zeroProperSubset at hx ha
  obtain ⟨hau, hnal⟩ :=
    chi_lt_implies_interior hasub hxsub hchi
  have hqpos : 0 < xu := by
    rcases hx.2.2 with h | h
    · linarith
    · exact h
  have hp : 0 ≤ -xl := by linarith [hx.1]
  have hq : 0 ≤ xu := hx.2.1
  have hprod_ratio : (-xl) / xu < min au (-al) / max au (-al) := by
    have h := hchi
    rw [relativeNarrowness_eq_neg_ratio_explicit hxsub,
      relativeNarrowness_eq_neg_ratio_explicit hasub] at h
    have hminX : min (-xl) xu = -xl := min_eq_left hpq
    have hmaxX : max (-xl) xu = xu := max_eq_right hpq
    rw [hminX, hmaxX] at h
    have h' : (-xl) / xu < min (-al) au / max (-al) au := by linarith
    simpa [min_comm, max_comm] using h'
  have hprod := products_lt_of_ratio (le_of_lt hau) (le_of_lt hnal) hp hq
    hqpos hprod_ratio
  set delta : ℚ := min (1/2)
    (min (((-al) * xu - au * -xl) / (2 * au))
      ((au * xu - (-al) * -xl) / (2 * -al))) with hdelta
  have hdelta_pos : 0 < delta := by
    rw [hdelta]
    apply lt_min
    · norm_num
    · apply lt_min
      · apply div_pos <;> linarith [hprod.1]
      · apply div_pos <;> linarith [hprod.2]
  have hdelta1 : delta ≤ ((-al) * xu - au * -xl) / (2 * au) := by
    rw [hdelta]
    exact le_trans (min_le_right _ _) (min_le_left _ _)
  have hdelta2 : delta ≤ (au * xu - (-al) * -xl) / (2 * -al) := by
    rw [hdelta]
    exact le_trans (min_le_right _ _) (min_le_right _ _)
  have hP' : Interval.posPart au = au := by
    unfold Interval.posPart; rw [max_eq_left (le_of_lt hau)]
  have hN' : Interval.negPart al = -al := by
    unfold Interval.negPart; rw [max_eq_right ha.1]; ring
  refine ⟨⟨xl - delta, xu⟩, ?_, ?_, ?_⟩
  · constructor
    · change xl - delta ≤ xl
      linarith
    · change xu ≤ xu
      exact le_rfl
  · intro h
    have hlow := congrArg Interval.lower h
    simp at hlow
    linarith
  · have hy1 : xl - delta ≤ 0 := by linarith
    have hy2 : 0 ≤ xu := hx.2.1
    ext
    · rw [krMul_lower_eq_of_contains hy1 hy2,
        krMul_lower_eq_of_contains hx.1 hx.2.1, hP', hN']
      have h1 : au * -(xl - delta) ≤ -al * xu := by
        have h2au : (0 : ℚ) < 2 * au := by linarith
        have hmul := mul_le_mul_of_nonneg_left hdelta1 (le_of_lt h2au)
        have hcancel : (2 * au) *
            (((-al) * xu - au * -xl) / (2 * au)) =
              (-al) * xu - au * -xl := by
          have hne : (2 * au) ≠ 0 := by linarith
          field_simp
        rw [hcancel] at hmul
        have hexp : au * -(xl - delta) = au * -xl + au * delta := by
          ring
        rw [hexp]
        nlinarith [hmul, hprod.1]
      have h2 : au * -xl ≤ -al * xu := by linarith [hprod.1]
      rw [max_eq_right h1, max_eq_right h2]
    · rw [krMul_upper_eq_of_contains hy1 hy2,
        krMul_upper_eq_of_contains hx.1 hx.2.1, hP', hN']
      have h3 : -al * -(xl - delta) ≤ au * xu := by
        have h2n : (0 : ℚ) < 2 * -al := by linarith
        have hmul := mul_le_mul_of_nonneg_left hdelta2 (le_of_lt h2n)
        have hcancel : (2 * -al) *
            ((au * xu - (-al) * -xl) / (2 * -al)) =
              au * xu - (-al) * -xl := by
          have hne : (2 * -al) ≠ 0 := by linarith
          have halne : al ≠ 0 := by linarith
          field_simp
        rw [hcancel] at hmul
        have hexp : (-al) * -(xl - delta) =
            (-al) * -xl + (-al) * delta := by ring
        rw [hexp]
        nlinarith [hmul, hprod.2]
      have h4 : -al * -xl ≤ au * xu := by linarith [hprod.2]
      rw [max_eq_left h3, max_eq_left h4]

lemma exists_extend_up_of_chi_lt {a x : Interval}
    (hx : FormalAECore.zeroProperSubset x)
    (hxp : x.IsProper)
    (ha : FormalAECore.zeroProperSubset a)
    (hchi : FormalAECore.relativeNarrowness a <
      FormalAECore.relativeNarrowness x)
    (hqp : x.upper ≤ -x.lower) :
    ∃ y, Included x y ∧ x ≠ y ∧ krMul a y = krMul a x := by
  rcases a with ⟨al, au⟩
  rcases x with ⟨xl, xu⟩
  have hxsub : FormalAECore.zeroProperSubset ⟨xl, xu⟩ := hx
  have hasub : FormalAECore.zeroProperSubset ⟨al, au⟩ := ha
  unfold FormalAECore.zeroProperSubset at hx ha
  obtain ⟨hau, hnal⟩ :=
    chi_lt_implies_interior hasub hxsub hchi
  have hppos : 0 < -xl := by
    rcases hx.2.2 with h | h
    · linarith
    · linarith
  have hp : 0 ≤ -xl := le_of_lt hppos
  have hq : 0 ≤ xu := hx.2.1
  have hprod_ratio : xu / -xl < min au (-al) / max au (-al) := by
    have h := hchi
    rw [relativeNarrowness_eq_neg_ratio_explicit hxsub,
      relativeNarrowness_eq_neg_ratio_explicit hasub] at h
    have hminX : min (-xl) xu = xu := min_eq_right hqp
    have hmaxX : max (-xl) xu = -xl := max_eq_left hqp
    rw [hminX, hmaxX] at h
    have h' : xu / -xl < min (-al) au / max (-al) au := by linarith
    simpa [min_comm, max_comm] using h'
  have hprod := products_lt_of_ratio (le_of_lt hau) (le_of_lt hnal) hq hp
    hppos hprod_ratio
  set delta : ℚ := min (1/2)
    (min ((au * -xl - (-al) * xu) / (2 * -al))
      (((-al) * -xl - au * xu) / (2 * au))) with hdelta
  have hdelta_pos : 0 < delta := by
    rw [hdelta]
    apply lt_min
    · norm_num
    · apply lt_min
      · apply div_pos <;> linarith [hprod.2]
      · apply div_pos <;> linarith [hprod.1]
  have hdelta1 : delta ≤ (au * -xl - (-al) * xu) / (2 * -al) := by
    rw [hdelta]
    exact le_trans (min_le_right _ _) (min_le_left _ _)
  have hdelta2 : delta ≤ ((-al) * -xl - au * xu) / (2 * au) := by
    rw [hdelta]
    exact le_trans (min_le_right _ _) (min_le_right _ _)
  have hP' : Interval.posPart au = au := by
    unfold Interval.posPart; rw [max_eq_left (le_of_lt hau)]
  have hN' : Interval.negPart al = -al := by
    unfold Interval.negPart; rw [max_eq_right ha.1]; ring
  refine ⟨⟨xl, xu + delta⟩, ?_, ?_, ?_⟩
  · constructor
    · change xl ≤ xl
      exact le_rfl
    · change xu ≤ xu + delta
      linarith
  · intro h
    have hup := congrArg Interval.upper h
    simp at hup
    linarith
  · have hy1 : xl ≤ 0 := hx.1
    have hy2 : 0 ≤ xu + delta := by linarith
    ext
    · rw [krMul_lower_eq_of_contains hy1 hy2,
        krMul_lower_eq_of_contains hx.1 hx.2.1, hP', hN']
      have h1 : -al * (xu + delta) ≤ au * -xl := by
        have h2n : (0 : ℚ) < 2 * -al := by linarith
        have hmul := mul_le_mul_of_nonneg_left hdelta1 (le_of_lt h2n)
        have hcancel : (2 * -al) *
            ((au * -xl - (-al) * xu) / (2 * -al)) =
              au * -xl - (-al) * xu := by
          have hne : (2 * -al) ≠ 0 := by linarith
          have halne : al ≠ 0 := by linarith
          field_simp
        rw [hcancel] at hmul
        have hexp : (-al) * (xu + delta) = (-al) * xu + (-al) * delta := by
          ring
        rw [hexp]
        nlinarith [hmul, hprod.2]
      have h2 : -al * xu ≤ au * -xl := by linarith [hprod.2]
      rw [max_eq_left h1, max_eq_left h2]
    · rw [krMul_upper_eq_of_contains hy1 hy2,
        krMul_upper_eq_of_contains hx.1 hx.2.1, hP', hN']
      simp only
      have h3 : au * (xu + delta) ≤ -al * -xl := by
        have h2a : (0 : ℚ) < 2 * au := by linarith
        have hmul := mul_le_mul_of_nonneg_left hdelta2 (le_of_lt h2a)
        have hcancel : (2 * au) *
            (((-al) * -xl - au * xu) / (2 * au)) =
              (-al) * -xl - au * xu := by
          have hne : (2 * au) ≠ 0 := by linarith
          field_simp
        rw [hcancel] at hmul
        have hexp : au * (xu + delta) = au * xu + au * delta := by
          ring
        rw [hexp]
        nlinarith [hmul, hprod.1]
      have h4 : au * xu ≤ -al * -xl := by linarith [hprod.1]
      rw [max_eq_right h3, max_eq_right h4]

lemma krMul_eq_extend_down_of_bounds {a x : Interval}
    (ha : FormalAECore.zeroProperSubset a)
    (hx : FormalAECore.zeroProperSubset x)
    {delta : ℚ} (hdelta : 0 ≤ delta)
    (h1 : Interval.posPart a.upper * (-x.lower + delta) ≤
      Interval.negPart a.lower * x.upper)
    (h2 : Interval.negPart a.lower * (-x.lower + delta) ≤
      Interval.posPart a.upper * x.upper) :
    krMul a ⟨x.lower - delta, x.upper⟩ = krMul a x := by
  rcases a with ⟨al, au⟩
  rcases x with ⟨xl, xu⟩
  unfold FormalAECore.zeroProperSubset at ha hx
  have hy1 : xl - delta ≤ 0 := by linarith [hx.1]
  have hy2 : 0 ≤ xu := hx.2.1
  have hP' : Interval.posPart au = au := by
    unfold Interval.posPart; rw [max_eq_left ha.2.1]
  have hN' : Interval.negPart al = -al := by
    unfold Interval.negPart; rw [max_eq_right ha.1]; ring
  rw [hP', hN'] at h1 h2
  ext
  · rw [krMul_lower_eq_of_contains hy1 hy2,
      krMul_lower_eq_of_contains hx.1 hx.2.1]
    simp only
    rw [hP', hN']
    have h1' : au * -(xl - delta) ≤ -al * xu := by linarith
    have h1'' : au * -xl ≤ -al * xu := by nlinarith
    have hmax1 : max (au * -(xl - delta)) (-al * xu) = -al * xu :=
      max_eq_right h1'
    have hmax2 : max (au * -xl) (-al * xu) = -al * xu :=
      max_eq_right h1''
    rw [hmax1, hmax2]
  · rw [krMul_upper_eq_of_contains hy1 hy2,
      krMul_upper_eq_of_contains hx.1 hx.2.1]
    simp only
    rw [hP', hN']
    have h2' : -al * -(xl - delta) ≤ au * xu := by linarith
    have h2'' : -al * -xl ≤ au * xu := by nlinarith
    have hmax3 : max (au * xu) (-al * -(xl - delta)) = au * xu :=
      max_eq_left h2'
    have hmax4 : max (au * xu) (-al * -xl) = au * xu :=
      max_eq_left h2''
    rw [hmax3, hmax4]

lemma ratio_lt_of_chi_lt {a x : Interval}
    (ha : FormalAECore.zeroProperSubset a)
    (hx : FormalAECore.zeroProperSubset x)
    (hchi : FormalAECore.relativeNarrowness a <
      FormalAECore.relativeNarrowness x)
    (hpq : -x.lower ≤ x.upper) :
    (-x.lower) / x.upper <
      min a.upper (-a.lower) / max a.upper (-a.lower) := by
  have h := hchi
  rw [relativeNarrowness_eq_neg_ratio_explicit hx,
    relativeNarrowness_eq_neg_ratio_explicit ha] at h
  have hminX : min (-x.lower) x.upper = -x.lower := min_eq_left hpq
  have hmaxX : max (-x.lower) x.upper = x.upper := max_eq_right hpq
  rw [hminX, hmaxX] at h
  have h' : (-x.lower) / x.upper <
      min (-a.lower) a.upper / max (-a.lower) a.upper := by linarith
  simpa [min_comm, max_comm] using h'

open Classical in
lemma column_inf_gt {m : Nat} [Nonempty (Fin m)]
    (A : Fin m → Interval) (x : Interval)
    (hx : FormalAECore.zeroProperSubset x) (hxp : x.IsProper)
    (hpq : -x.lower ≤ x.upper)
    (hchi_fail : ∀ l, FormalAECore.zeroProperSubset (A l) →
      FormalAECore.relativeNarrowness (A l) <
        FormalAECore.relativeNarrowness x) :
    -x.lower < Finset.univ.inf'
      ⟨Classical.arbitrary (Fin m), Finset.mem_univ _⟩
      (fun l => if FormalAECore.zeroProperSubset (A l) then
        min ((-(A l).lower) * x.upper / (A l).upper)
            ((A l).upper * x.upper / (-(A l).lower))
        else -x.lower + 1) := by
  classical
  rw [Finset.lt_inf'_iff (s := (Finset.univ : Finset (Fin m)))
    (H := ⟨Classical.arbitrary (Fin m), Finset.mem_univ _⟩)
    (f := fun l => if FormalAECore.zeroProperSubset (A l) then
      min ((-(A l).lower) * x.upper / (A l).upper)
          ((A l).upper * x.upper / (-(A l).lower))
      else -x.lower + 1)
    (a := -x.lower)]
  intro l _
  by_cases h : FormalAECore.zeroProperSubset (A l)
  · rw [if_pos h]
    have hint := chi_lt_implies_interior h hx (hchi_fail l h)
    have hratio := ratio_lt_of_chi_lt h hx (hchi_fail l h) hpq
    have hqpos : 0 < x.upper := by
      rcases hx.2.2 with h' | h'
      · linarith
      · exact h'
    have hprod := products_lt_of_ratio (le_of_lt hint.1) (le_of_lt hint.2)
      (by linarith [hx.1]) hx.2.1 hqpos hratio
    apply lt_min
    · rw [lt_div_iff₀ hint.1]
      nlinarith [hprod.1]
    · rw [lt_div_iff₀ hint.2]
      nlinarith [hprod.2]
  · rw [if_neg h]
    linarith

lemma krMul_zero_left (interval : Interval) :
    krMul zeroInterval interval = zeroInterval := by
  rcases interval with ⟨l, u⟩
  ext <;> simp [krMul, zeroInterval, Interval.posPart, Interval.negPart]

lemma eq_zero_or_subsetZero_of_contains {a : Interval}
    (hc : FormalAECore.containsZero a)
    (hn : ¬ FormalAECore.zeroProperSubset a) :
    a = zeroInterval ∨ FormalAECore.properSubsetOfZero a := by
  rcases a with ⟨al, au⟩
  unfold FormalAECore.containsZero at hc
  simp only at hc
  rcases hc with ⟨hmin, hmax⟩
  by_cases hproper : al ≤ au
  · left
    have hmin' : al ≤ 0 := by rw [min_eq_left hproper] at hmin; exact hmin
    have hmax' : 0 ≤ au := by rw [max_eq_right hproper] at hmax; exact hmax
    unfold FormalAECore.zeroProperSubset at hn
    have hnot : ¬ (al < 0 ∨ 0 < au) := by
      intro hsign
      exact hn ⟨hmin', hmax', hsign⟩
    have hal : al = 0 := le_antisymm hmin' (not_lt.mp (fun h => hnot (Or.inl h)))
    have hau : au = 0 := le_antisymm (not_lt.mp (fun h => hnot (Or.inr h))) hmax'
    ext <;> simp [zeroInterval, hal, hau]
  · right
    have hlt : au < al := lt_of_not_ge hproper
    have hmin' : au ≤ 0 := by rw [min_eq_right (le_of_lt hlt)] at hmin; exact hmin
    have hmax' : 0 ≤ al := by rw [max_eq_left (le_of_lt hlt)] at hmax; exact hmax
    unfold FormalAECore.properSubsetOfZero
    have hdis : 0 < al ∨ au < 0 := by
      rcases lt_or_ge 0 al with h | h
      · exact Or.inl h
      · right; linarith
    exact ⟨hmax', hmin', hdis⟩

open Classical in
lemma exists_extension_down_of_chi_column {m n : Nat} [Nonempty (Fin m)]
    (A : Fin m → Fin n → Interval) (k : Fin n)
    (x : Fin n → Interval)
    (hxproper : ∀ j, (x j).IsProper)
    (hx0 : FormalAECore.zeroProperSubset (x k))
    (hcontain : ∀ l, FormalAECore.containsZero (A l k))
    (hpq : -(x k).lower ≤ (x k).upper)
    (hchi_fail : ∀ l, FormalAECore.zeroProperSubset (A l k) →
      FormalAECore.relativeNarrowness (A l k) <
        FormalAECore.relativeNarrowness (x k)) :
    ∃ y, Included (x k) y ∧ x k ≠ y ∧
      ∀ l, krMul (A l k) y = krMul (A l k) (x k) := by
  classical
  have hxkproper : (x k).IsProper := hxproper k
  set p : ℚ := -(x k).lower with hp_def
  set q : ℚ := (x k).upper with hq_def
  set T : Fin m → ℚ := (fun l =>
    if FormalAECore.zeroProperSubset (A l k) then
      min ((-(A l k).lower) * q / (A l k).upper)
          ((A l k).upper * q / (-(A l k).lower))
    else p + 1) with hT_def
  set Tinf : ℚ := Finset.univ.inf'
    ⟨Classical.arbitrary (Fin m), Finset.mem_univ _⟩ T with hTinf_def
  have hT_gt : p < Tinf := by
    rw [hTinf_def]
    have h := column_inf_gt (fun l => A l k) (x k) hx0 hxkproper hpq hchi_fail
    simpa [hT_def, hp_def, hq_def] using h
  have hTinf_le : ∀ l, Tinf ≤ T l := by
    intro l
    rw [hTinf_def]
    exact Finset.inf'_le _ (Finset.mem_univ l)
  have hdelta_pos : 0 < (Tinf - p) / 2 := by linarith
  have hxcontains : FormalAECore.containsZero (x k) :=
    ⟨le_trans (min_le_left _ _) hx0.1,
      le_trans hx0.2.1 (le_max_right _ _)⟩
  refine ⟨⟨(x k).lower - (Tinf - p) / 2, (x k).upper⟩, ?_, ?_, ?_⟩
  · constructor
    · change (x k).lower - (Tinf - p) / 2 ≤ (x k).lower
      linarith
    · change (x k).upper ≤ (x k).upper
      exact le_rfl
  · intro h
    have hlow := congrArg Interval.lower h
    simp at hlow
    linarith
  · intro l
    by_cases h : FormalAECore.zeroProperSubset (A l k)
    · have hTl : T l = min ((-(A l k).lower) * q / (A l k).upper)
          ((A l k).upper * q / (-(A l k).lower)) := by
        rw [hT_def]
        simp [h]
      have hpdelta : p + (Tinf - p) / 2 < T l := by
        have := hTinf_le l
        linarith
      rw [hTl] at hpdelta
      have hint := chi_lt_implies_interior h hx0 (hchi_fail l h)
      have hb1 : Interval.posPart (A l k).upper *
            (-(x k).lower + (Tinf - p) / 2) ≤
          Interval.negPart (A l k).lower * (x k).upper := by
        have hle : p + (Tinf - p) / 2 ≤
            (-(A l k).lower) * q / (A l k).upper :=
          le_of_lt (lt_of_lt_of_le hpdelta (min_le_left _ _))
        rw [le_div_iff₀ hint.1] at hle
        have hP' : Interval.posPart (A l k).upper = (A l k).upper := by
          unfold Interval.posPart
          rw [max_eq_left (le_of_lt hint.1)]
        have hN' : Interval.negPart (A l k).lower = -(A l k).lower := by
          unfold Interval.negPart
          have hle : (A l k).lower ≤ 0 := by linarith [hint.2]
          rw [max_eq_right hle]
          ring
        rw [hP', hN']
        rw [hp_def, hq_def] at hle
        nlinarith
      have hb2 : Interval.negPart (A l k).lower *
            (-(x k).lower + (Tinf - p) / 2) ≤
          Interval.posPart (A l k).upper * (x k).upper := by
        have hle : p + (Tinf - p) / 2 ≤
            (A l k).upper * q / (-(A l k).lower) :=
          le_of_lt (lt_of_lt_of_le hpdelta (min_le_right _ _))
        rw [le_div_iff₀ hint.2] at hle
        have hP' : Interval.posPart (A l k).upper = (A l k).upper := by
          unfold Interval.posPart
          rw [max_eq_left (le_of_lt hint.1)]
        have hN' : Interval.negPart (A l k).lower = -(A l k).lower := by
          unfold Interval.negPart
          have hle : (A l k).lower ≤ 0 := by linarith [hint.2]
          rw [max_eq_right hle]
          ring
        rw [hP', hN']
        rw [hp_def, hq_def] at hle
        nlinarith
      have hext := krMul_eq_extend_down_of_bounds h hx0
        (le_of_lt hdelta_pos) hb1 hb2
      simpa [hp_def, hq_def] using hext
    · have hz := eq_zero_or_subsetZero_of_contains (hcontain l) h
      rcases hz with hz | hb
      · rw [hz]
        simp [krMul_zero_left]
      · have hycontains : FormalAECore.containsZero
            (⟨(x k).lower - (Tinf - p) / 2, (x k).upper⟩ : Interval) := by
          unfold FormalAECore.containsZero
          exact ⟨le_trans (min_le_left _ _) (by linarith [hx0.1, hdelta_pos]),
            le_trans hx0.2.1 (le_max_right _ _)⟩
        have hyproper :
            (⟨(x k).lower - (Tinf - p) / 2, (x k).upper⟩ : Interval).IsProper := by
          change (x k).lower - (Tinf - p) / 2 ≤ (x k).upper
          have h1 : (x k).lower ≤ (x k).upper := hxkproper
          linarith
        rw [krMul_eq_zero_of_properSubsetOfZero_of_contains hb hycontains hyproper,
          krMul_eq_zero_of_properSubsetOfZero_of_contains hb hxcontains hxkproper]

lemma krMul_eq_extend_up_of_bounds {a x : Interval}
    (ha : FormalAECore.zeroProperSubset a)
    (hx : FormalAECore.zeroProperSubset x)
    {delta : ℚ} (hdelta : 0 ≤ delta)
    (h1 : Interval.negPart a.lower * (x.upper + delta) ≤
      Interval.posPart a.upper * -x.lower)
    (h2 : Interval.posPart a.upper * (x.upper + delta) ≤
      Interval.negPart a.lower * -x.lower) :
    krMul a ⟨x.lower, x.upper + delta⟩ = krMul a x := by
  rcases a with ⟨al, au⟩
  rcases x with ⟨xl, xu⟩
  unfold FormalAECore.zeroProperSubset at ha hx
  have hy2 : 0 ≤ xu + delta := by linarith [hx.2.1]
  have hP' : Interval.posPart au = au := by
    unfold Interval.posPart; rw [max_eq_left ha.2.1]
  have hN' : Interval.negPart al = -al := by
    unfold Interval.negPart; rw [max_eq_right ha.1]; ring
  rw [hP', hN'] at h1 h2
  ext
  · rw [krMul_lower_eq_of_contains
        (z := (⟨xl, xu + delta⟩ : Interval)) hx.1 hy2,
      krMul_lower_eq_of_contains hx.1 hx.2.1]
    simp only
    rw [hP', hN']
    have h1' : -al * (xu + delta) ≤ au * -xl := by linarith
    have h1'' : -al * xu ≤ au * -xl := by nlinarith
    have hmax1 : max (au * -xl) (-al * (xu + delta)) = au * -xl :=
      max_eq_left h1'
    have hmax2 : max (au * -xl) (-al * xu) = au * -xl :=
      max_eq_left h1''
    rw [hmax1, hmax2]
  · rw [krMul_upper_eq_of_contains
        (z := (⟨xl, xu + delta⟩ : Interval)) hx.1 hy2,
      krMul_upper_eq_of_contains hx.1 hx.2.1]
    simp only
    rw [hP', hN']
    have h2' : au * (xu + delta) ≤ -al * -xl := by linarith
    have h2'' : au * xu ≤ -al * -xl := by nlinarith
    have hmax3 : max (au * (xu + delta)) (-al * -xl) = -al * -xl :=
      max_eq_right h2'
    have hmax4 : max (au * xu) (-al * -xl) = -al * -xl :=
      max_eq_right h2''
    rw [hmax3, hmax4]

lemma ratio_lt_up_of_chi_lt {a x : Interval}
    (ha : FormalAECore.zeroProperSubset a)
    (hx : FormalAECore.zeroProperSubset x)
    (hchi : FormalAECore.relativeNarrowness a <
      FormalAECore.relativeNarrowness x)
    (hqp : x.upper ≤ -x.lower) :
    x.upper / -x.lower <
      min a.upper (-a.lower) / max a.upper (-a.lower) := by
  have h := hchi
  rw [relativeNarrowness_eq_neg_ratio_explicit hx,
    relativeNarrowness_eq_neg_ratio_explicit ha] at h
  have hminX : min (-x.lower) x.upper = x.upper := min_eq_right hqp
  have hmaxX : max (-x.lower) x.upper = -x.lower := max_eq_left hqp
  rw [hminX, hmaxX] at h
  have h' : x.upper / -x.lower <
      min (-a.lower) a.upper / max (-a.lower) a.upper := by linarith
  simpa [min_comm, max_comm] using h'

open Classical in
lemma column_inf_gt_up {m : Nat} [Nonempty (Fin m)]
    (A : Fin m → Interval) (x : Interval)
    (hx : FormalAECore.zeroProperSubset x) (hxp : x.IsProper)
    (hqp : x.upper ≤ -x.lower)
    (hchi_fail : ∀ l, FormalAECore.zeroProperSubset (A l) →
      FormalAECore.relativeNarrowness (A l) <
        FormalAECore.relativeNarrowness x) :
    x.upper < Finset.univ.inf'
      ⟨Classical.arbitrary (Fin m), Finset.mem_univ _⟩
      (fun l => if FormalAECore.zeroProperSubset (A l) then
        min ((A l).upper * -x.lower / (-(A l).lower))
            ((-(A l).lower) * -x.lower / (A l).upper)
        else x.upper + 1) := by
  classical
  rw [Finset.lt_inf'_iff (s := (Finset.univ : Finset (Fin m)))
    (H := ⟨Classical.arbitrary (Fin m), Finset.mem_univ _⟩)
    (f := fun l => if FormalAECore.zeroProperSubset (A l) then
      min ((A l).upper * -x.lower / (-(A l).lower))
          ((-(A l).lower) * -x.lower / (A l).upper)
      else x.upper + 1)
    (a := x.upper)]
  intro l _
  by_cases h : FormalAECore.zeroProperSubset (A l)
  · rw [if_pos h]
    have hint := chi_lt_implies_interior h hx (hchi_fail l h)
    have hratio := ratio_lt_up_of_chi_lt h hx (hchi_fail l h) hqp
    have hppos : 0 < -x.lower := by
      rcases hx.2.2 with h' | h'
      · linarith
      · linarith
    have hprod := products_lt_of_ratio (le_of_lt hint.1) (le_of_lt hint.2)
      hx.2.1 (le_of_lt hppos) hppos hratio
    apply lt_min
    · rw [lt_div_iff₀ hint.2]
      nlinarith [hprod.2]
    · rw [lt_div_iff₀ hint.1]
      nlinarith [hprod.1]
  · rw [if_neg h]
    linarith

open Classical in
lemma exists_extension_up_of_chi_column {m n : Nat} [Nonempty (Fin m)]
    (A : Fin m → Fin n → Interval) (k : Fin n)
    (x : Fin n → Interval)
    (hxproper : ∀ j, (x j).IsProper)
    (hx0 : FormalAECore.zeroProperSubset (x k))
    (hcontain : ∀ l, FormalAECore.containsZero (A l k))
    (hqp : (x k).upper ≤ -(x k).lower)
    (hchi_fail : ∀ l, FormalAECore.zeroProperSubset (A l k) →
      FormalAECore.relativeNarrowness (A l k) <
        FormalAECore.relativeNarrowness (x k)) :
    ∃ y, Included (x k) y ∧ x k ≠ y ∧
      ∀ l, krMul (A l k) y = krMul (A l k) (x k) := by
  classical
  have hxkproper : (x k).IsProper := hxproper k
  set p : ℚ := -(x k).lower with hp_def
  set q : ℚ := (x k).upper with hq_def
  set T : Fin m → ℚ := (fun l =>
    if FormalAECore.zeroProperSubset (A l k) then
      min ((A l k).upper * p / (-(A l k).lower))
          ((-(A l k).lower) * p / (A l k).upper)
    else q + 1) with hT_def
  set Tinf : ℚ := Finset.univ.inf'
    ⟨Classical.arbitrary (Fin m), Finset.mem_univ _⟩ T with hTinf_def
  have hT_gt : q < Tinf := by
    rw [hTinf_def]
    have h := column_inf_gt_up (fun l => A l k) (x k) hx0 hxkproper hqp hchi_fail
    simpa [hT_def, hp_def, hq_def] using h
  have hTinf_le : ∀ l, Tinf ≤ T l := by
    intro l
    rw [hTinf_def]
    exact Finset.inf'_le _ (Finset.mem_univ l)
  have hdelta_pos : 0 < (Tinf - q) / 2 := by linarith
  have hxcontains : FormalAECore.containsZero (x k) :=
    ⟨le_trans (min_le_left _ _) hx0.1,
      le_trans hx0.2.1 (le_max_right _ _)⟩
  refine ⟨⟨(x k).lower, (x k).upper + (Tinf - q) / 2⟩, ?_, ?_, ?_⟩
  · constructor
    · change (x k).lower ≤ (x k).lower
      exact le_rfl
    · change (x k).upper ≤ (x k).upper + (Tinf - q) / 2
      linarith
  · intro h
    have hup := congrArg Interval.upper h
    simp at hup
    linarith
  · intro l
    by_cases h : FormalAECore.zeroProperSubset (A l k)
    · have hTl : T l = min ((A l k).upper * p / (-(A l k).lower))
          ((-(A l k).lower) * p / (A l k).upper) := by
        rw [hT_def]
        simp [h]
      have hpdelta : q + (Tinf - q) / 2 < T l := by
        have := hTinf_le l
        linarith
      rw [hTl] at hpdelta
      have hint := chi_lt_implies_interior h hx0 (hchi_fail l h)
      have hb1 : Interval.negPart (A l k).lower *
            ((x k).upper + (Tinf - q) / 2) ≤
          Interval.posPart (A l k).upper * -(x k).lower := by
        have hle : q + (Tinf - q) / 2 ≤
            (A l k).upper * p / (-(A l k).lower) :=
          le_of_lt (lt_of_lt_of_le hpdelta (min_le_left _ _))
        rw [le_div_iff₀ hint.2] at hle
        have hP' : Interval.posPart (A l k).upper = (A l k).upper := by
          unfold Interval.posPart
          rw [max_eq_left (le_of_lt hint.1)]
        have hN' : Interval.negPart (A l k).lower = -(A l k).lower := by
          unfold Interval.negPart
          have hle' : (A l k).lower ≤ 0 := by linarith [hint.2]
          rw [max_eq_right hle']
          ring
        rw [hP', hN']
        rw [hp_def, hq_def] at hle
        nlinarith
      have hb2 : Interval.posPart (A l k).upper *
            ((x k).upper + (Tinf - q) / 2) ≤
          Interval.negPart (A l k).lower * -(x k).lower := by
        have hle : q + (Tinf - q) / 2 ≤
            (-(A l k).lower) * p / (A l k).upper :=
          le_of_lt (lt_of_lt_of_le hpdelta (min_le_right _ _))
        rw [le_div_iff₀ hint.1] at hle
        have hP' : Interval.posPart (A l k).upper = (A l k).upper := by
          unfold Interval.posPart
          rw [max_eq_left (le_of_lt hint.1)]
        have hN' : Interval.negPart (A l k).lower = -(A l k).lower := by
          unfold Interval.negPart
          have hle' : (A l k).lower ≤ 0 := by linarith [hint.2]
          rw [max_eq_right hle']
          ring
        rw [hP', hN']
        rw [hp_def, hq_def] at hle
        nlinarith
      have hext := krMul_eq_extend_up_of_bounds h hx0
        (le_of_lt hdelta_pos) hb1 hb2
      simpa [hp_def, hq_def] using hext
    · have hz := eq_zero_or_subsetZero_of_contains (hcontain l) h
      rcases hz with hz | hb
      · rw [hz]
        simp [krMul_zero_left]
      · have hycontains : FormalAECore.containsZero
            (⟨(x k).lower, (x k).upper + (Tinf - q) / 2⟩ : Interval) := by
          unfold FormalAECore.containsZero
          exact ⟨le_trans (min_le_left _ _) hx0.1,
            le_trans (by linarith [hx0.2.1, hdelta_pos])
              (le_max_right _ _)⟩
        have hyproper :
            (⟨(x k).lower, (x k).upper + (Tinf - q) / 2⟩ : Interval).IsProper := by
          change (x k).lower ≤ (x k).upper + (Tinf - q) / 2
          have h1 : (x k).lower ≤ (x k).upper := hxkproper
          linarith
        rw [krMul_eq_zero_of_properSubsetOfZero_of_contains hb hycontains hyproper,
          krMul_eq_zero_of_properSubsetOfZero_of_contains hb hxcontains hxkproper]

lemma contains_zero_of_not_subsetZero {a : Interval}
    (hc : FormalAECore.containsZero a)
    (hn : ¬ FormalAECore.properSubsetOfZero a) :
    a.lower ≤ 0 ∧ 0 ≤ a.upper := by
  rcases a with ⟨al, au⟩
  unfold FormalAECore.containsZero at hc
  by_cases hproper : al ≤ au
  · have hmin : min al au = al := min_eq_left hproper
    have hmax : max al au = au := max_eq_right hproper
    rw [hmin, hmax] at hc
    exact hc
  · exfalso
    apply hn
    have hlt : au < al := lt_of_not_ge hproper
    have hmin : min al au = au := min_eq_right (le_of_lt hlt)
    have hmax : max al au = al := max_eq_left (le_of_lt hlt)
    rw [hmin, hmax] at hc
    unfold FormalAECore.properSubsetOfZero
    have hdis : 0 < al ∨ au < 0 := by
      rcases lt_or_ge 0 al with h | h
      · exact Or.inl h
      · right; linarith [hc.1]
    exact ⟨hc.2, hc.1, hdis⟩

lemma exists_extension_positive {m : Nat} (A : Fin m → Interval) (x : Interval)
    (hx : x.IsProper) (hxpos : 0 < x.lower)
    (hcontain : ∀ l, FormalAECore.containsZero (A l))
    (hnot : ¬ ((∃ l, FormalAECore.zeroProperSubset (A l)) ∧
      (∃ r, FormalAECore.properSubsetOfZero (A r)))) :
    ∃ y, Included x y ∧ x ≠ y ∧ ∀ l, krMul (A l) y = krMul (A l) x := by
  by_cases hP : ∃ l, FormalAECore.zeroProperSubset (A l)
  · have hQ : ¬ ∃ r, FormalAECore.properSubsetOfZero (A r) := by
      intro hQ
      exact hnot ⟨hP, hQ⟩
    refine ⟨⟨x.lower / 2, x.upper⟩, ?_, ?_, ?_⟩
    · constructor
      · change x.lower / 2 ≤ x.lower
        linarith
      · change x.upper ≤ x.upper
        exact le_rfl
    · intro h
      have hlow := congrArg Interval.lower h
      simp at hlow
      linarith
    · intro l
      exact krMul_eq_extend_down_of_contains hx hxpos
        (contains_zero_of_not_subsetZero (hcontain l) (fun hc => hQ ⟨l, hc⟩))
  · refine ⟨⟨x.lower, x.upper + 1⟩, ?_, ?_, ?_⟩
    · constructor
      · change x.lower ≤ x.lower
        exact le_rfl
      · change x.upper ≤ x.upper + 1
        linarith
    · intro h
      have hup := congrArg Interval.upper h
      simp at hup
    · intro l
      have hz := eq_zero_or_subsetZero_of_contains (hcontain l) (fun hc => hP ⟨l, hc⟩)
      exact hz.elim
        (fun hz => by rw [hz]; simp only [krMul_zero_left])
        (fun hb => krMul_eq_extend_up_of_subsetZero hx hxpos ⟨hb.1, hb.2.1⟩)

lemma exists_extension_negative {m : Nat} (A : Fin m → Interval) (x : Interval)
    (hx : x.IsProper) (hxneg : x.upper < 0)
    (hcontain : ∀ l, FormalAECore.containsZero (A l))
    (hnot : ¬ ((∃ l, FormalAECore.zeroProperSubset (A l)) ∧
      (∃ r, FormalAECore.properSubsetOfZero (A r)))) :
    ∃ y, Included x y ∧ x ≠ y ∧ ∀ l, krMul (A l) y = krMul (A l) x := by
  by_cases hP : ∃ l, FormalAECore.zeroProperSubset (A l)
  · have hQ : ¬ ∃ r, FormalAECore.properSubsetOfZero (A r) := by
      intro hQ
      exact hnot ⟨hP, hQ⟩
    refine ⟨⟨x.lower, x.upper / 2⟩, ?_, ?_, ?_⟩
    · constructor
      · change x.lower ≤ x.lower
        exact le_rfl
      · change x.upper ≤ x.upper / 2
        linarith
    · intro h
      have hup := congrArg Interval.upper h
      simp at hup
      linarith
    · intro l
      exact krMul_eq_extend_up_of_contains hx hxneg
        (contains_zero_of_not_subsetZero (hcontain l) (fun hc => hQ ⟨l, hc⟩))
  · refine ⟨⟨x.lower - 1, x.upper⟩, ?_, ?_, ?_⟩
    · constructor
      · change x.lower - 1 ≤ x.lower
        linarith
      · change x.upper ≤ x.upper
        exact le_rfl
    · intro h
      have hlow := congrArg Interval.lower h
      simp at hlow
      linarith
    · intro l
      have hz := eq_zero_or_subsetZero_of_contains (hcontain l) (fun hc => hP ⟨l, hc⟩)
      exact hz.elim
        (fun hz => by rw [hz]; simp only [krMul_zero_left])
        (fun hb => krMul_eq_extend_down_of_subsetZero hx hxneg ⟨hb.1, hb.2.1⟩)

lemma exists_extension_zero {m : Nat} (A : Fin m → Interval)
    (hcontain : ∀ l, FormalAECore.containsZero (A l))
    (hnot : ¬ ∃ l, FormalAECore.zeroProperSubset (A l)) :
    ∃ y, Included zeroInterval y ∧ zeroInterval ≠ y ∧
      ∀ l, krMul (A l) y = krMul (A l) zeroInterval := by
  refine ⟨⟨0, 1⟩, ?_, ?_, ?_⟩
  · constructor
    · change (0 : ℚ) ≤ 0
      exact le_rfl
    · change (0 : ℚ) ≤ 1
      norm_num
  · intro h
    have hup := congrArg Interval.upper h
    simp only [zeroInterval, Interval.upper] at hup
    norm_num at hup
  · intro l
    have hz := eq_zero_or_subsetZero_of_contains (hcontain l) (fun hc => hnot ⟨l, hc⟩)
    exact hz.elim
      (fun hz => by rw [hz]; simp only [krMul_zero_left])
      (fun hb => krMul_eq_extend_of_singleton ⟨hb.1, hb.2.1⟩)

lemma Included_refl (interval : Interval) : Included interval interval :=
  ⟨le_rfl, le_rfl⟩

lemma productAt_eq_of_term_eq {m n : Nat}
    (A : Fin m → Fin n → Interval)
    {x y : Fin n → Interval} (i : Fin m)
    (h : ∀ j, krMul (A i j) (x j) = krMul (A i j) (y j)) :
    FormalAECore.productAt A x i = FormalAECore.productAt A y i := by
  have hlow : (FormalAECore.productAt A x i).lower =
      (FormalAECore.productAt A y i).lower := by
    show (∑ j, (krMul (A i j) (x j)).lower) =
      ∑ j, (krMul (A i j) (y j)).lower
    apply Finset.sum_congr rfl
    intro j _
    rw [h j]
  have hup : (FormalAECore.productAt A x i).upper =
      (FormalAECore.productAt A y i).upper := by
    show (∑ j, (krMul (A i j) (x j)).upper) =
      ∑ j, (krMul (A i j) (y j)).upper
    apply Finset.sum_congr rfl
    intro j _
    rw [h j]
  ext
  · exact hlow
  · exact hup

lemma not_maximal_of_column_extension {m n : Nat}
    (A : Fin m → Fin n → Interval) (bc : Fin m → Interval)
    (x : Fin n → Interval) (k : Fin n) (y : Interval)
    (hformal : ∀ i, FormalAECore.rowFormal A x bc i)
    (hxy : Included (x k) y) (hne : x k ≠ y)
    (hprod : ∀ l, krMul (A l k) y = krMul (A l k) (x k)) :
    ¬ MaximalInner A bc x := by
  intro hmax
  have hyformal : ∀ i, FormalAECore.rowFormal A (Function.update x k y) bc i := by
    intro i
    have hterm : ∀ j,
        krMul (A i j) ((Function.update x k y) j) = krMul (A i j) (x j) := by
      intro j
      by_cases hj : j = k
      · subst hj
        rw [Function.update_self]
        exact hprod i
      · rw [Function.update_of_ne hj]
    have heq := productAt_eq_of_term_eq A i hterm
    have hx := hformal i
    constructor
    · rw [heq]
      exact hx.1
    · rw [heq]
      exact hx.2
  have hyinner : InnerEstimate A bc (Function.update x k y) :=
    innerEstimate_of_formal_solution A bc _ hyformal
  have hxle : BoxIncluded x (Function.update x k y) := by
    intro j
    by_cases hj : j = k
    · subst hj
      rw [Function.update_self]
      exact hxy
    · rw [Function.update_of_ne hj]
      exact Included_refl (x j)
  have hext := hmax.2 (Function.update x k y) hyinner hxle
  have hk := congrFun hext k
  rw [Function.update_self] at hk
  exact hne hk.symm

lemma exists_extension_of_not_criterion {m n : Nat}
    (A : Fin m → Fin n → Interval) (x : Fin n → Interval)
    (hxproper : ∀ j, (x j).IsProper) (k : Fin n)
    (h : ¬ FormalAECore.columnMaximalityHolds A x k) :
    ∃ y, Included (x k) y ∧ x k ≠ y ∧
      ∀ l, krMul (A l k) y = krMul (A l k) (x k) := by
  have hi : ¬ FormalAECore.hasZeroFreeColumn A k := by
    intro hc; exact h (Or.inl hc)
  have hii : ¬ FormalAECore.hasOppositeColumn A x k := by
    intro hc; exact h (Or.inr (Or.inl hc))
  have hiii : ¬ FormalAECore.hasSingletonColumn A x k := by
    intro hc; exact h (Or.inr (Or.inr (Or.inl hc)))
  have hiv : ¬ FormalAECore.hasNarrownessColumn A x k := by
    intro hc; exact h (Or.inr (Or.inr (Or.inr hc)))
  have hxkproper : (x k).IsProper := hxproper k
  have hcontain : ∀ l, FormalAECore.containsZero (A l k) := by
    intro l
    by_contra hnc
    exact hi ⟨l, hnc⟩
  by_cases hm : Nonempty (Fin m)
  · haveI := hm
    by_cases hxc : FormalAECore.containsZero (x k)
    · by_cases hxzero : x k = zeroInterval
      · have hnosingle : ¬ ∃ l, FormalAECore.zeroProperSubset (A l k) := by
          intro hP
          exact hiii ⟨hxkproper, hxzero, hP⟩
        simpa [hxzero] using
          exists_extension_zero (fun l => A l k) hcontain hnosingle
      · have hx0 : FormalAECore.zeroProperSubset (x k) := by
          unfold FormalAECore.zeroProperSubset
          have hxl : (x k).lower ≤ 0 := by
            have := hxc.1
            rwa [min_eq_left hxkproper] at this
          have hxu : 0 ≤ (x k).upper := by
            have := hxc.2
            rwa [max_eq_right hxkproper] at this
          have hsign : (x k).lower < 0 ∨ 0 < (x k).upper := by
            by_contra hc
            push_neg at hc
            apply hxzero
            ext <;> simp [zeroInterval] <;> linarith
          exact ⟨hxl, hxu, hsign⟩
        have hnonarrow : ¬ ∃ l, FormalAECore.zeroProperSubset (A l k) ∧
            FormalAECore.relativeNarrowness (A l k) ≥
              FormalAECore.relativeNarrowness (x k) := by
          intro hP
          exact hiv ⟨hxkproper, hx0, hP⟩
        have hchi_fail : ∀ l, FormalAECore.zeroProperSubset (A l k) →
            FormalAECore.relativeNarrowness (A l k) <
              FormalAECore.relativeNarrowness (x k) := by
          intro l hl
          by_contra hge
          push_neg at hge
          exact hnonarrow ⟨l, hl, hge⟩
        by_cases hpq : -(x k).lower ≤ (x k).upper
        · exact exists_extension_down_of_chi_column A k x hxproper hx0
            hcontain hpq hchi_fail
        · have hqp : (x k).upper ≤ -(x k).lower :=
            le_of_lt (lt_of_not_ge hpq)
          exact exists_extension_up_of_chi_column A k x hxproper hx0
            hcontain hqp hchi_fail
    · have hpair : ¬ ((∃ l, FormalAECore.zeroProperSubset (A l k)) ∧
          (∃ r, FormalAECore.properSubsetOfZero (A r k))) := by
        intro hp
        exact hii ⟨hxkproper, hxc, hp⟩
      by_cases hpos : 0 < (x k).lower
      · exact exists_extension_positive (fun l => A l k) (x k)
          hxkproper hpos hcontain hpair
      · have hneg : (x k).upper < 0 := by
          by_contra hc
          push_neg at hc
          apply hxc
          unfold FormalAECore.containsZero
          have hmin : min (x k).lower (x k).upper = (x k).lower :=
            min_eq_left hxkproper
          have hmax : max (x k).lower (x k).upper = (x k).upper :=
            max_eq_right hxkproper
          exact ⟨by rw [hmin]; linarith, by rw [hmax]; linarith⟩
        exact exists_extension_negative (fun l => A l k) (x k)
          hxkproper hneg hcontain hpair
  · haveI : IsEmpty (Fin m) := not_nonempty_iff.mp hm
    refine ⟨⟨(x k).lower - 1, (x k).upper⟩, ?_, ?_, ?_⟩
    · constructor
      · change (x k).lower - 1 ≤ (x k).lower
        linarith
      · change (x k).upper ≤ (x k).upper
        exact le_rfl
    · intro h'
      have hlow := congrArg Interval.lower h'
      simp at hlow
      linarith
    · intro l
      exact isEmptyElim l

theorem maximal_iff_criterion {m n : Nat}
    (A : Fin m → Fin n → Interval) (bc : Fin m → Interval)
    (x : Fin n → Interval)
    (hformal : ∀ i, FormalAECore.rowFormal A x bc i)
    (hproper : FormalAECore.solutionProper x) :
    MaximalInner A bc x ↔
      ∀ k, FormalAECore.columnMaximalityHolds A x k := by
  constructor
  · intro hmax k
    by_contra h
    obtain ⟨y, hxy, hne, hprod⟩ :=
      exists_extension_of_not_criterion A x hproper k h
    exact not_maximal_of_column_extension A bc x k y hformal hxy hne hprod hmax
  · intro hcrit
    exact maximal_of_column_criterion A bc x hformal hproper hcrit

end FormalAEMaximality

end IntvalpyKernel
