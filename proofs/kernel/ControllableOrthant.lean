import kernel.ControllableSet

/-!
Book §5.4: theorem 5.4.3, emptiness of the controllable set on the orthants of
a row of the interval matrix.

Let the interval matrix `A` and the interval right-hand side `b` satisfy, for
some row `k`,

  min{ χ(a_kj) | a_kj ≠ 0 } > χ(b_k) ≥ 0,

where `χ` is Rachek's relative narrowness (`narrowness`).  Theorem 5.4.3 then
states that `Ξctl(A, b)` has empty intersection with the orthants
`(sgn a_k1, …, sgn a_kn)` and `(−sgn a_k1, …, −sgn a_kn)`.

This file machine-checks the one-row core of that argument over finite
rational data: if a point `t` has all row products `a_kj · t_j` on one side of
zero (nonnegative, respectively nonpositive), and `b_k ⊆ Σ_j a_kj · t_j`,
then the narrowness condition above is contradicted.  The proof uses

  χ(a · t) = χ(a)                (book (1.42), for t ≠ 0),
  χ(Σ p_j) ≥ min χ(p_j)          (book (1.45), for p_j on one side of zero),
  p ⊇ q, χ(q) ≥ 0 ⟹ χ(p) ≤ χ(q)  (book (1.46)).

The NP-hardness of deciding emptiness, the full matrix formulation with the
`Ξctl(A, b)` intersection, orthant enumeration and any binary64/compiled
execution are not claimed.
-/

namespace IntvalpyKernel

namespace ControllableOrthant

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalNormCore (mag)
open _root_.IntvalpyKernel.ToleranceFunctional (pointInterval)
open _root_.IntvalpyKernel.ToleranceInconsistency
  (narrowness width sumIntervals sumIntervals_empty sumIntervals_insert
    sumIntervals_proper narrowness_zeroInterval narrowness_neg
    narrowness_inclusion narrowness_mul_pointInterval narrowness_eq_one_sub
    mag_pos mag_add_le irMul_pointInterval_eq mag_irMul_pointInterval
    width_add width_sumIntervals zeroInterval_add add_zeroInterval proper_add
    neg_zeroInterval neg_neg)
open _root_.IntvalpyKernel.AeCharacterization (rowSum rowSum_proper)

set_option maxHeartbeats 800000

lemma narrowness_nonpos_of_zero_mem {interval : Interval}
    (mem : interval.lower ≤ 0 ∧ 0 ≤ interval.upper) :
    narrowness interval ≤ 0 := by
  unfold narrowness
  split_ifs with hcase
  · exact div_nonpos_of_nonpos_of_nonneg mem.1 mem.2
  · exact div_nonpos_of_nonneg_of_nonpos mem.2 mem.1

/-- Book (1.46) in the form used by theorem 5.4.3: if `inner ⊆ outer` and
`χ(inner) ≥ 0`, then `χ(outer) ≤ χ(inner)`. -/
lemma narrowness_le_of_included_of_chi_nonneg (inner outer : Interval)
    (proper_inner : inner.IsProper) (proper_outer : outer.IsProper)
    (included : Included inner outer)
    (nonnegative_chi : 0 ≤ narrowness inner) :
    narrowness outer ≤ narrowness inner := by
  by_cases havoids : avoidsZero inner
  · exact narrowness_inclusion inner outer proper_inner proper_outer included
      havoids
  · have hmem : inner.lower ≤ 0 ∧ 0 ≤ inner.upper := by
      have hproper : inner.lower ≤ inner.upper := proper_inner
      constructor
      · by_contra hcontra
        have hpos : 0 < inner.lower := lt_of_not_ge hcontra
        exact havoids (Or.inl ⟨hpos, lt_of_lt_of_le hpos hproper⟩)
      · by_contra hcontra
        have hneg : inner.upper < 0 := lt_of_not_ge hcontra
        exact havoids (Or.inr ⟨lt_of_le_of_lt hproper hneg, hneg⟩)
    have houter_mem : outer.lower ≤ 0 ∧ 0 ≤ outer.upper :=
      ⟨le_trans included.1 hmem.1, le_trans hmem.2 included.2⟩
    have hinner_nonpos := narrowness_nonpos_of_zero_mem hmem
    have hinner_zero : narrowness inner = 0 :=
      le_antisymm hinner_nonpos nonnegative_chi
    have houter_nonpos := narrowness_nonpos_of_zero_mem houter_mem
    linarith

/-- Magnitude of a nonnegative proper interval is its upper endpoint. -/
lemma mag_eq_upper_of_nonnegative {interval : Interval}
    (proper : interval.IsProper) (nonnegative : 0 ≤ interval.lower) :
    mag interval = interval.upper := by
  have hupper : 0 ≤ interval.upper := le_trans nonnegative proper
  unfold mag
  rw [abs_of_nonneg nonnegative, abs_of_nonneg hupper, max_eq_right proper]

/-- Magnitude is additive on nonnegative proper intervals. -/
lemma mag_add_of_nonnegative (left right : Interval)
    (proper_left : left.IsProper) (proper_right : right.IsProper)
    (nonneg_left : 0 ≤ left.lower) (nonneg_right : 0 ≤ right.lower) :
    mag (add left right) = mag left + mag right := by
  have hproper := proper_add left right proper_left proper_right
  have hnonneg : 0 ≤ (add left right).lower := by
    show 0 ≤ left.lower + right.lower
    linarith
  rw [mag_eq_upper_of_nonnegative hproper hnonneg,
    mag_eq_upper_of_nonnegative proper_left nonneg_left,
    mag_eq_upper_of_nonnegative proper_right nonneg_right]
  rfl

/-- Magnitude is additive on a finite family of nonnegative proper intervals. -/
lemma mag_sumIntervals_of_nonnegative {ι : Type} [DecidableEq ι]
    (s : Finset ι) (family : ι → Interval)
    (proper : ∀ i ∈ s, (family i).IsProper)
    (nonnegative : ∀ i ∈ s, 0 ≤ (family i).lower) :
    mag (sumIntervals s family) = ∑ i ∈ s, mag (family i) := by
  have hproper := sumIntervals_proper s family proper
  have hnonneg : 0 ≤ (sumIntervals s family).lower :=
    Finset.sum_nonneg (fun i hi => nonnegative i hi)
  rw [mag_eq_upper_of_nonnegative hproper hnonneg]
  apply Finset.sum_congr rfl
  intro i hi
  rw [mag_eq_upper_of_nonnegative (proper i hi) (nonnegative i hi)]

/-- Book (1.45) for two nonnegative intervals, in strict form. -/
lemma narrowness_add_gt_of_nonnegative (left right : Interval) (bound : ℚ)
    (proper_left : left.IsProper) (proper_right : right.IsProper)
    (nonneg_left : 0 ≤ left.lower) (nonneg_right : 0 ≤ right.lower)
    (nonzero_left : left ≠ zeroInterval) (nonzero_right : right ≠ zeroInterval)
    (nonzero_sum : add left right ≠ zeroInterval)
    (left_bound : bound < narrowness left)
    (right_bound : bound < narrowness right) :
    bound < narrowness (add left right) := by
  have hproper_sum := proper_add left right proper_left proper_right
  have hmag_left : 0 < mag left := mag_pos left nonzero_left
  have hmag_right : 0 < mag right := mag_pos right nonzero_right
  rw [narrowness_eq_one_sub _ hproper_sum nonzero_sum,
    narrowness_eq_one_sub _ proper_left nonzero_left,
    narrowness_eq_one_sub _ proper_right nonzero_right,
    mag_add_of_nonnegative left right proper_left proper_right nonneg_left
      nonneg_right, width_add] at *
  have hleft : width left / mag left < 1 - bound := by linarith
  have hright : width right / mag right < 1 - bound := by linarith
  have hleft' : width left < (1 - bound) * mag left := by
    have := mul_lt_mul_of_pos_right hleft hmag_left
    rwa [div_mul_cancel₀ (width left) (ne_of_gt hmag_left)] at this
  have hright' : width right < (1 - bound) * mag right := by
    have := mul_lt_mul_of_pos_right hright hmag_right
    rwa [div_mul_cancel₀ (width right) (ne_of_gt hmag_right)] at this
  have hsum_pos : 0 < mag left + mag right := by linarith
  have hsum : width left + width right <
      (1 - bound) * (mag left + mag right) := by
    have expand : (1 - bound) * (mag left + mag right) =
        (1 - bound) * mag left + (1 - bound) * mag right := by ring
    rw [expand]
    linarith
  have hratio : (width left + width right) / (mag left + mag right) <
      1 - bound := by
    rw [div_lt_iff₀ hsum_pos]
    linarith
  linarith

/-- Book (1.45) for a finite family of nonnegative intervals: the narrowness
of the sum is larger than any bound valid for every nonzero term. -/
lemma narrowness_sumIntervals_gt_of_nonnegative {ι : Type} [DecidableEq ι]
    (s : Finset ι) (family : ι → Interval) (bound : ℚ)
    (proper : ∀ i ∈ s, (family i).IsProper)
    (nonnegative : ∀ i ∈ s, 0 ≤ (family i).lower)
    (nonzero_sum : sumIntervals s family ≠ zeroInterval)
    (bound_holds : ∀ i ∈ s, family i ≠ zeroInterval →
      bound < narrowness (family i)) :
    bound < narrowness (sumIntervals s family) := by
  induction s using Finset.induction with
  | empty =>
      rw [sumIntervals_empty] at nonzero_sum
      exact absurd rfl nonzero_sum
  | insert element rest absent ih =>
      rw [sumIntervals_insert rest element absent]
      have proper_element := proper element (Finset.mem_insert_self _ _)
      have proper_rest : ∀ i ∈ rest, (family i).IsProper :=
        fun i hi => proper i (Finset.mem_insert_of_mem hi)
      have nonneg_element := nonnegative element (Finset.mem_insert_self _ _)
      have nonneg_rest : ∀ i ∈ rest, 0 ≤ (family i).lower :=
        fun i hi => nonnegative i (Finset.mem_insert_of_mem hi)
      have proper_rest_sum := sumIntervals_proper rest family proper_rest
      by_cases helement : family element = zeroInterval
      · rw [helement, zeroInterval_add]
        apply ih proper_rest nonneg_rest
        · intro hzero
          apply nonzero_sum
          rw [sumIntervals_insert rest element absent, helement, hzero,
            zeroInterval_add]
        · intro i hi
          exact bound_holds i (Finset.mem_insert_of_mem hi)
      · by_cases hrest : sumIntervals rest family = zeroInterval
        · rw [hrest, add_zeroInterval]
          exact bound_holds element (Finset.mem_insert_self _ _) helement
        · have hrest_nonneg : 0 ≤ (sumIntervals rest family).lower :=
            Finset.sum_nonneg (fun i hi => nonnegative i
              (Finset.mem_insert_of_mem hi))
          have nonzero_add :
              add (family element) (sumIntervals rest family) ≠ zeroInterval := by
            rwa [sumIntervals_insert rest element absent] at nonzero_sum
          have left_bound := bound_holds element
            (Finset.mem_insert_self _ _) helement
          have right_bound : bound < narrowness (sumIntervals rest family) :=
            ih proper_rest nonneg_rest hrest
              (fun i hi => bound_holds i (Finset.mem_insert_of_mem hi))
          exact narrowness_add_gt_of_nonnegative (family element)
            (sumIntervals rest family) bound proper_element proper_rest_sum
            nonneg_element hrest_nonneg helement hrest nonzero_add
            left_bound right_bound

/-- Theorem 5.4.3, one-row core: a point whose row products are all
nonnegative cannot satisfy `b ⊆ a · x` under the narrowness condition. -/
theorem controllable_orthant_empty {n : Nat} (row : Fin n → Interval)
    (b : Interval) (proper_row : ∀ column, (row column).IsProper)
    (proper_b : b.IsProper) (nonzero_b : b ≠ zeroInterval)
    (nonnegative_chi : 0 ≤ narrowness b)
    (narrowing : ∀ column, row column ≠ zeroInterval →
      narrowness b < narrowness (row column)) :
    ¬ ∃ point : Fin n → ℚ,
      (∀ column,
        0 ≤ (irMul (row column) (pointInterval (point column))).lower) ∧
      Included b (rowSum row point) := by
  rintro ⟨point, products_nonnegative, member⟩
  have proper_products : ∀ column ∈ Finset.univ,
      (irMul (row column) (pointInterval (point column))).IsProper := by
    intro column _
    rw [irMul_pointInterval_eq]
    show min ((row column).lower * point column)
        ((row column).upper * point column) ≤
      max ((row column).lower * point column)
        ((row column).upper * point column)
    exact min_le_max
  have nonnegative_products : ∀ column ∈ Finset.univ,
      0 ≤ (irMul (row column) (pointInterval (point column))).lower :=
    fun column _ => products_nonnegative column
  have sum_eq : sumIntervals Finset.univ
      (fun column => irMul (row column) (pointInterval (point column))) =
      rowSum row point := by
    ext <;> simp [sumIntervals, rowSum]
  have nonzero_sum : sumIntervals Finset.univ
      (fun column => irMul (row column) (pointInterval (point column))) ≠
      zeroInterval := by
    rw [sum_eq]
    intro hzero
    have included := member
    rw [hzero] at included
    have hlower : 0 ≤ b.lower := by
      simpa [zeroInterval] using included.1
    have hupper : b.upper ≤ 0 := by
      simpa [zeroInterval] using included.2
    have hproper : b.lower ≤ b.upper := proper_b
    apply nonzero_b
    ext <;> simp [zeroInterval] <;> linarith
  have chi_le : narrowness (rowSum row point) ≤ narrowness b :=
    narrowness_le_of_included_of_chi_nonneg b (rowSum row point) proper_b
      (rowSum_proper row point) member nonnegative_chi
  have chi_ge : narrowness b < narrowness (rowSum row point) := by
    rw [← sum_eq]
    apply narrowness_sumIntervals_gt_of_nonnegative Finset.univ _ (narrowness b)
      proper_products nonnegative_products nonzero_sum
    intro column _ hnonzero
    have row_nonzero : row column ≠ zeroInterval := by
      intro hrow
      apply hnonzero
      rw [irMul_pointInterval_eq, hrow]
      ext <;> simp [zeroInterval]
    have point_nonzero : point column ≠ 0 := by
      intro hpoint
      apply hnonzero
      rw [irMul_pointInterval_eq, hpoint]
      ext <;> simp [zeroInterval]
    rw [narrowness_mul_pointInterval (row column) (point column)
      (proper_row column) row_nonzero point_nonzero]
    exact narrowing column row_nonzero
  linarith

lemma proper_neg {interval : Interval} (proper : interval.IsProper) :
    (neg interval).IsProper := by
  have hproper : interval.lower ≤ interval.upper := proper
  show -interval.upper ≤ -interval.lower
  linarith

lemma included_neg {inner outer : Interval} (included : Included inner outer) :
    Included (neg inner) (neg outer) := by
  constructor
  · show -outer.upper ≤ -inner.upper
    linarith [included.2]
  · show -inner.lower ≤ -outer.lower
    linarith [included.1]

lemma neg_ne_zero (interval : Interval) :
    neg interval ≠ zeroInterval ↔ interval ≠ zeroInterval := by
  constructor
  · intro hne hzero
    apply hne
    rw [hzero]
    exact neg_zeroInterval
  · intro hne hzero
    apply hne
    have := congrArg neg hzero
    simpa [neg_neg, neg_zeroInterval] using this

lemma irMul_neg_pointInterval (interval : Interval) (value : ℚ) :
    irMul (neg interval) (pointInterval value) =
      neg (irMul interval (pointInterval value)) := by
  rw [irMul_pointInterval_eq, irMul_pointInterval_eq]
  ext <;> simp only [neg, neg_mul]
  · rcases le_total (interval.lower * value) (interval.upper * value) with h | h
    · rw [max_eq_right h, min_eq_left (by linarith :
        -(interval.upper * value) ≤ -(interval.lower * value))]
    · rw [max_eq_left h, min_eq_right (by linarith :
        -(interval.lower * value) ≤ -(interval.upper * value))]
  · rcases le_total (interval.lower * value) (interval.upper * value) with h | h
    · rw [min_eq_left h, max_eq_right (by linarith :
        -(interval.upper * value) ≤ -(interval.lower * value))]
    · rw [min_eq_right h, max_eq_left (by linarith :
        -(interval.lower * value) ≤ -(interval.upper * value))]

lemma rowSum_neg {n : Nat} (row : Fin n → Interval) (point : Fin n → ℚ) :
    rowSum (fun column => neg (row column)) point = neg (rowSum row point) := by
  ext
  · have rhs : -(rowSum row point).upper =
        ∑ column, -((row column).irMul (pointInterval (point column))).upper := by
      show -(∑ column, _) = _
      rw [Finset.sum_neg_distrib]
    show (rowSum (fun column => neg (row column)) point).lower =
      -(rowSum row point).upper
    rw [rhs]
    show ∑ column,
        (irMul (neg (row column)) (pointInterval (point column))).lower =
      ∑ column, -((row column).irMul (pointInterval (point column))).upper
    apply Finset.sum_congr rfl
    intro column _
    rw [irMul_neg_pointInterval]
    rfl
  · have rhs : -(rowSum row point).lower =
        ∑ column, -((row column).irMul (pointInterval (point column))).lower := by
      show -(∑ column, _) = _
      rw [Finset.sum_neg_distrib]
    show (rowSum (fun column => neg (row column)) point).upper =
      -(rowSum row point).lower
    rw [rhs]
    show ∑ column,
        (irMul (neg (row column)) (pointInterval (point column))).upper =
      ∑ column, -((row column).irMul (pointInterval (point column))).lower
    apply Finset.sum_congr rfl
    intro column _
    rw [irMul_neg_pointInterval]
    rfl

/-- Theorem 5.4.3, one-row core for the opposite orthant: a point whose row
products are all nonpositive cannot satisfy `b ⊆ a · x` under the narrowness
condition. -/
theorem controllable_orthant_empty_of_nonpositive {n : Nat} (row : Fin n → Interval)
    (b : Interval) (proper_row : ∀ column, (row column).IsProper)
    (proper_b : b.IsProper) (nonzero_b : b ≠ zeroInterval)
    (nonnegative_chi : 0 ≤ narrowness b)
    (narrowing : ∀ column, row column ≠ zeroInterval →
      narrowness b < narrowness (row column)) :
    ¬ ∃ point : Fin n → ℚ,
      (∀ column,
        (irMul (row column) (pointInterval (point column))).upper ≤ 0) ∧
      Included b (rowSum row point) := by
  rintro ⟨point, products_nonpositive, member⟩
  apply controllable_orthant_empty (fun column => neg (row column)) (neg b)
  · exact fun column => proper_neg (proper_row column)
  · exact proper_neg proper_b
  · exact (neg_ne_zero b).mpr nonzero_b
  · rw [narrowness_neg b proper_b]
    exact nonnegative_chi
  · intro column hnonzero
    rw [narrowness_neg b proper_b, narrowness_neg (row column) (proper_row column)]
    apply narrowing column
    intro hrow
    apply hnonzero
    rw [hrow]
    exact neg_zeroInterval
  · exact ⟨point, by
      intro column
      rw [irMul_neg_pointInterval]
      show 0 ≤ -(irMul (row column) (pointInterval (point column))).upper
      linarith [products_nonpositive column], by
      rw [rowSum_neg]
      exact included_neg member⟩

end ControllableOrthant

end IntvalpyKernel
