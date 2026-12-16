import kernel.Basic
import kernel.IntervalNormCore
import kernel.ToleranceFunctional

/-!
Book §6.4: the coarse inconsistency criterion of theorem 6.4.1.

For a proper rational interval matrix `A` and a proper rational interval
right-hand side `b`, if some row `k` satisfies

(i)  `0 ∉ b_k`, and
(ii) `χ(A_kj) < χ(b_k)` for every nonzero entry of that row,

then the tolerance solution set `Ξtol(A, b) = { x | A x ⊆ b }` is empty.
Here `χ` is Rachek's relative narrowness (book (1.38))

`χ([l, u]) = l/u` if `|l| ≤ |u|`, and `u/l` otherwise.

This file machine-checks exactly that implication over finite rational data:
the narrowness of an interval sum is bounded by the narrowness of its terms,
narrowness is monotone under inclusion for a zero-free inner interval, and
narrowness is invariant under multiplication by a nonzero point.  The
converse direction (a nonempty tolerance set), the value `D(A, b)`, the
recognizing functional maximum `T(A, b)`, correction procedures, floating
point evaluation and any compiled execution are not claimed.
-/

namespace IntvalpyKernel

namespace ToleranceInconsistency

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalNormCore (mag)
open _root_.IntvalpyKernel.ToleranceFunctional

set_option maxHeartbeats 800000

/-- Endpoint width `u - l` of a rational interval. -/
def width (interval : Interval) : ℚ := interval.upper - interval.lower

/-- Rachek relative narrowness (book (1.38)).  It is defined on every
endpoint pair; the lemmas below restrict it to nonzero proper intervals. -/
def narrowness (interval : Interval) : ℚ :=
  if |interval.lower| ≤ |interval.upper| then interval.lower / interval.upper
  else interval.upper / interval.lower

@[simp] lemma narrowness_zeroInterval : narrowness zeroInterval = 0 := by
  simp [narrowness, zeroInterval]

lemma narrowness_pointInterval (value : ℚ) (nonzero : value ≠ 0) :
    narrowness (pointInterval value) = 1 := by
  simp [narrowness, pointInterval, div_self nonzero]

lemma mag_pos (interval : Interval) (nonzero : interval ≠ zeroInterval) :
    0 < mag interval := by
  have hparts : interval.lower ≠ 0 ∨ interval.upper ≠ 0 := by
    rcases eq_or_ne interval.lower 0 with hlower | hlower
    · right
      intro hupper
      exact nonzero (by ext <;> simp [zeroInterval, hlower, hupper])
    · exact Or.inl hlower
  rcases hparts with hlower | hupper
  · have hpos : 0 < |interval.lower| := abs_pos.mpr hlower
    exact lt_of_lt_of_le hpos (le_max_left _ _)
  · have hpos : 0 < |interval.upper| := abs_pos.mpr hupper
    exact lt_of_lt_of_le hpos (le_max_right _ _)

/-- Magnitude is additive up to a triangle inequality for endpoint sums. -/
lemma mag_add_le (left right : Interval) :
    mag (add left right) ≤ mag left + mag right := by
  show max |left.lower + right.lower| |left.upper + right.upper| ≤
    max |left.lower| |left.upper| + max |right.lower| |right.upper|
  apply max_le
  · calc |left.lower + right.lower|
        ≤ |left.lower| + |right.lower| := abs_add_le _ _
      _ ≤ max |left.lower| |left.upper| + max |right.lower| |right.upper| :=
          add_le_add (le_max_left _ _) (le_max_left _ _)
  · calc |left.upper + right.upper|
        ≤ |left.upper| + |right.upper| := abs_add_le _ _
      _ ≤ max |left.lower| |left.upper| + max |right.lower| |right.upper| :=
          add_le_add (le_max_right _ _) (le_max_right _ _)

lemma width_add (left right : Interval) :
    width (add left right) = width left + width right := by
  show (left.upper + right.upper) - (left.lower + right.lower) =
    (left.upper - left.lower) + (right.upper - right.lower)
  ring

lemma proper_add (left right : Interval) (proper_left : left.IsProper)
    (proper_right : right.IsProper) : (add left right).IsProper := by
  have hleft : left.lower ≤ left.upper := proper_left
  have hright : right.lower ≤ right.upper := proper_right
  show left.lower + right.lower ≤ left.upper + right.upper
  linarith

/-- The narrowness identity `χ = 1 - width / mag` for nonzero proper
intervals (equivalent to book (1.41)). -/
lemma narrowness_eq_one_sub (interval : Interval) (proper : interval.IsProper)
    (nonzero : interval ≠ zeroInterval) :
    narrowness interval = 1 - width interval / mag interval := by
  have hproper : interval.lower ≤ interval.upper := proper
  have hmag : mag interval = max |interval.lower| |interval.upper| := rfl
  by_cases hle : |interval.lower| ≤ |interval.upper|
  · have hupper_abs : mag interval = |interval.upper| := by
      rw [hmag]
      exact max_eq_right hle
    have hupper : interval.upper ≠ 0 := by
      intro hzero
      rw [hzero, abs_zero] at hle
      have hlower : interval.lower = 0 := by
        exact abs_eq_zero.mp (le_antisymm hle (abs_nonneg _))
      exact nonzero (by ext <;> simp [zeroInterval, hlower, hzero])
    rcases lt_or_ge interval.upper 0 with hnegative | hnonnegative
    · have hlower_abs : |interval.lower| = -interval.lower :=
        abs_of_neg (by linarith)
      have hupper_abs' : |interval.upper| = -interval.upper :=
        abs_of_neg hnegative
      have hequal : interval.lower = interval.upper := by
        have hcompare : -interval.lower ≤ -interval.upper := by
          rw [← hlower_abs, ← hupper_abs']
          exact hle
        linarith
      have hwidth : width interval = 0 := by
        show interval.upper - interval.lower = 0
        rw [hequal]
        ring
      rw [narrowness, ite_eq_left hle, hequal, hwidth, zero_div, sub_zero,
        div_self (ne_of_lt hnegative)]
    · have hupper_abs' : |interval.upper| = interval.upper :=
        abs_of_nonneg hnonnegative
      rw [narrowness, ite_eq_left hle, hupper_abs, hupper_abs', width]
      field_simp [hupper]
      ring
  · have hlt : |interval.upper| < |interval.lower| := lt_of_not_ge hle
    have hlower_negative : interval.lower < 0 := by
      rcases lt_or_ge interval.lower 0 with hnegative | hnonnegative
      · exact hnegative
      · have hupper_nonnegative : 0 ≤ interval.upper := le_trans hnonnegative hproper
        have hcompare : |interval.lower| ≤ |interval.upper| := by
          rw [abs_of_nonneg hnonnegative, abs_of_nonneg hupper_nonnegative]
          exact hproper
        exact absurd hcompare hle
    have hlower_abs : |interval.lower| = -interval.lower :=
      abs_of_neg hlower_negative
    have hmag_eq : mag interval = -interval.lower := by
      rw [hmag, max_eq_left (le_of_lt hlt), hlower_abs]
    rw [narrowness, ite_eq_right hle, hmag_eq, width]
    field_simp [ne_of_lt hlower_negative]
    ring

/-- Narrowness of a sum is at most the larger narrowness of the summands
(book (1.43)). -/
lemma narrowness_add_le_max (left right : Interval)
    (proper_left : left.IsProper) (proper_right : right.IsProper)
    (nonzero_left : left ≠ zeroInterval) (nonzero_right : right ≠ zeroInterval)
    (nonzero_sum : add left right ≠ zeroInterval) :
    narrowness (add left right) ≤ max (narrowness left) (narrowness right) := by
  have hproper_sum : (add left right).IsProper :=
    proper_add left right proper_left proper_right
  rw [narrowness_eq_one_sub _ hproper_sum nonzero_sum,
    narrowness_eq_one_sub _ proper_left nonzero_left,
    narrowness_eq_one_sub _ proper_right nonzero_right]
  have hm_left : 0 < mag left := mag_pos left nonzero_left
  have hm_right : 0 < mag right := mag_pos right nonzero_right
  have hm_sum : 0 < mag (add left right) := mag_pos _ nonzero_sum
  have hproper_left : left.lower ≤ left.upper := proper_left
  have hproper_right : right.lower ≤ right.upper := proper_right
  have hw_left : 0 ≤ width left := by
    show 0 ≤ left.upper - left.lower
    linarith
  have hw_right : 0 ≤ width right := by
    show 0 ≤ right.upper - right.lower
    linarith
  have hmag : mag (add left right) ≤ mag left + mag right := mag_add_le left right
  have hwidth : width (add left right) = width left + width right :=
    width_add left right
  have hweighted :
      min (width left / mag left) (width right / mag right) ≤
        (width left + width right) / (mag left + mag right) := by
    have hden : 0 < mag left + mag right := by linarith
    rw [le_div_iff₀ hden]
    have hleft : min (width left / mag left) (width right / mag right) ≤
        width left / mag left := min_le_left _ _
    have hright : min (width left / mag left) (width right / mag right) ≤
        width right / mag right := min_le_right _ _
    have hleft' : min (width left / mag left) (width right / mag right) * mag left ≤
        width left := (le_div_iff₀ hm_left).mp hleft
    have hright' : min (width left / mag left) (width right / mag right) * mag right ≤
        width right := (le_div_iff₀ hm_right).mp hright
    nlinarith
  have hdiv :
      (width left + width right) / (mag left + mag right) ≤
        (width left + width right) / mag (add left right) :=
    div_le_div_of_nonneg_left (by linarith) hm_sum hmag
  have hmin : min (width left / mag left) (width right / mag right) ≤
      (width left + width right) / mag (add left right) :=
    le_trans hweighted hdiv
  have hmax : 1 - min (width left / mag left) (width right / mag right) =
      max (1 - width left / mag left) (1 - width right / mag right) := by
    rcases le_total (width left / mag left) (width right / mag right) with h | h
    · have hle' : 1 - width right / mag right ≤ 1 - width left / mag left := by
        linarith
      rw [min_eq_left h, max_eq_left hle']
    · have hle' : 1 - width left / mag left ≤ 1 - width right / mag right := by
        linarith
      rw [min_eq_right h, max_eq_right hle']
  rw [hwidth]
  linarith


lemma neg_zeroInterval : neg zeroInterval = zeroInterval := by
  ext <;> simp [neg, zeroInterval]

lemma neg_neg (interval : Interval) : neg (neg interval) = interval := by
  ext <;> simp [neg]

lemma narrowness_neg (interval : Interval) (proper : interval.IsProper) :
    narrowness (neg interval) = narrowness interval := by
  by_cases hzero : interval = zeroInterval
  · subst hzero
    simp [neg_zeroInterval]
  · have hproper_neg : (neg interval).IsProper := by
      show -interval.upper ≤ -interval.lower
      have hproper : interval.lower ≤ interval.upper := proper
      linarith
    have hnonzero_neg : neg interval ≠ zeroInterval := by
      intro h
      apply hzero
      have := congrArg neg h
      simpa [neg_neg, neg_zeroInterval] using this
    rw [narrowness_eq_one_sub _ hproper_neg hnonzero_neg,
      narrowness_eq_one_sub _ proper hzero]
    have hwidth : width (neg interval) = width interval := by
      show -interval.lower - -interval.upper = interval.upper - interval.lower
      ring
    have hmag : mag (neg interval) = mag interval := by
      show max |-interval.upper| |-interval.lower| =
        max |interval.lower| |interval.upper|
      rw [abs_neg, abs_neg, max_comm]
    rw [hwidth, hmag]

/-- Narrowness is monotone under inclusion when the inner interval avoids
zero (book (1.46)); the sign split reduces the negative case to the positive
one by endpoint negation. -/
lemma narrowness_inclusion_positive (inner outer : Interval)
    (proper_inner : inner.IsProper) (proper_outer : outer.IsProper)
    (included : Included inner outer) (positive : 0 < inner.lower) :
    narrowness outer ≤ narrowness inner := by
  have hinner : inner.lower ≤ inner.upper := proper_inner
  have houter : outer.lower ≤ outer.upper := proper_outer
  have hlow : outer.lower ≤ inner.lower := included.1
  have hup : inner.upper ≤ outer.upper := included.2
  have hupper_inner : 0 < inner.upper := lt_of_lt_of_le positive hinner
  have hchi_inner : narrowness inner = inner.lower / inner.upper := by
    rw [narrowness, ite_eq_left]
    rw [abs_of_pos positive, abs_of_pos hupper_inner]
    exact hinner
  have hchi_nonneg : 0 ≤ narrowness inner := by
    rw [hchi_inner]
    exact div_nonneg (le_of_lt positive) (le_of_lt hupper_inner)
  have hupper_outer : 0 < outer.upper := lt_of_lt_of_le hupper_inner hup
  rcases le_or_gt outer.lower 0 with hnonpos | hpos
  · have hchi_outer_le : narrowness outer ≤ 0 := by
      rw [narrowness]
      split_ifs with hcase
      · exact div_nonpos_of_nonpos_of_nonneg hnonpos (le_of_lt hupper_outer)
      · exact div_nonpos_of_nonneg_of_nonpos (le_of_lt hupper_outer) hnonpos
    linarith
  · have hchi_outer : narrowness outer = outer.lower / outer.upper := by
      rw [narrowness, ite_eq_left]
      rw [abs_of_pos hpos, abs_of_pos hupper_outer]
      exact houter
    rw [hchi_outer, hchi_inner, div_le_div_iff₀ hupper_outer hupper_inner]
    have hfirst : outer.lower * inner.upper ≤ inner.lower * inner.upper :=
      mul_le_mul_of_nonneg_right hlow (le_of_lt hupper_inner)
    have hsecond : inner.lower * inner.upper ≤ inner.lower * outer.upper :=
      mul_le_mul_of_nonneg_left hup (le_of_lt positive)
    linarith

lemma narrowness_inclusion (inner outer : Interval)
    (proper_inner : inner.IsProper) (proper_outer : outer.IsProper)
    (included : Included inner outer) (avoids : avoidsZero inner) :
    narrowness outer ≤ narrowness inner := by
  rcases avoids with ⟨hlower, hupper⟩ | ⟨hlower, hupper⟩
  · exact narrowness_inclusion_positive inner outer proper_inner proper_outer
      included hlower
  · have hproper_inner' : inner.lower ≤ inner.upper := proper_inner
    have hproper_outer' : outer.lower ≤ outer.upper := proper_outer
    have hproper_inner : (neg inner).IsProper := by
      show -inner.upper ≤ -inner.lower
      linarith
    have hproper_outer : (neg outer).IsProper := by
      show -outer.upper ≤ -outer.lower
      linarith
    have hincluded : Included (neg inner) (neg outer) := by
      constructor
      · show -outer.upper ≤ -inner.upper
        linarith [included.2]
      · show -inner.lower ≤ -outer.lower
        linarith [included.1]
    have hpositive : 0 < (neg inner).lower := by
      show 0 < -inner.upper
      linarith
    have hresult := narrowness_inclusion_positive (neg inner) (neg outer)
      hproper_inner hproper_outer hincluded hpositive
    rw [narrowness_neg inner proper_inner, narrowness_neg outer proper_outer] at hresult
    exact hresult

lemma irMul_pointInterval_eq (interval : Interval) (value : ℚ) :
    irMul interval (pointInterval value) =
      ⟨min (interval.lower * value) (interval.upper * value),
       max (interval.lower * value) (interval.upper * value)⟩ := by
  ext
  · exact standardLower_pointInterval interval value
  · exact standardUpper_pointInterval interval value

/-- Width of an interval times a point interval. -/
lemma width_irMul_pointInterval (interval : Interval) (value : ℚ)
    (proper : interval.IsProper) :
    width (irMul interval (pointInterval value)) =
      width interval * |value| := by
  rw [irMul_pointInterval_eq]
  show max (interval.lower * value) (interval.upper * value) -
      min (interval.lower * value) (interval.upper * value) =
    (interval.upper - interval.lower) * |value|
  rw [max_sub_min_eq_abs]
  have hfactor : interval.upper * value - interval.lower * value =
      (interval.upper - interval.lower) * value := by ring
  rw [hfactor, abs_mul]
  have hproper : interval.lower ≤ interval.upper := proper
  have hnonneg : 0 ≤ interval.upper - interval.lower := by linarith
  rw [abs_of_nonneg hnonneg]

/-- Magnitude of an interval times a point interval. -/
lemma mag_irMul_pointInterval (interval : Interval) (value : ℚ) :
    mag (irMul interval (pointInterval value)) = mag interval * |value| := by
  rw [irMul_pointInterval_eq]
  show max |min (interval.lower * value) (interval.upper * value)|
      |max (interval.lower * value) (interval.upper * value)| =
    max |interval.lower| |interval.upper| * |value|
  have hswap : max |min (interval.lower * value) (interval.upper * value)|
      |max (interval.lower * value) (interval.upper * value)| =
      max |interval.lower * value| |interval.upper * value| := by
    rcases le_total (interval.lower * value) (interval.upper * value) with h | h
    · rw [min_eq_left h, max_eq_right h]
    · rw [min_eq_right h, max_eq_left h, max_comm]
  rw [hswap, abs_mul, abs_mul]
  exact (max_mul_of_nonneg _ _ (abs_nonneg value)).symm

/-- Narrowness is invariant under multiplication by a nonzero point (book
(1.42)). -/
lemma narrowness_mul_pointInterval (interval : Interval) (value : ℚ)
    (proper : interval.IsProper) (nonzero_interval : interval ≠ zeroInterval)
    (nonzero_value : value ≠ 0) :
    narrowness (irMul interval (pointInterval value)) = narrowness interval := by
  have hproper : (irMul interval (pointInterval value)).IsProper := by
    rw [irMul_pointInterval_eq]
    show min (interval.lower * value) (interval.upper * value) ≤
      max (interval.lower * value) (interval.upper * value)
    exact min_le_max
  have hnonzero : irMul interval (pointInterval value) ≠ zeroInterval := by
    intro hzero
    have hmag : mag (irMul interval (pointInterval value)) = mag interval * |value| :=
      mag_irMul_pointInterval interval value
    have hzero_mag : mag zeroInterval = 0 := by simp [mag, zeroInterval]
    have hpos : 0 < mag interval * |value| :=
      mul_pos (mag_pos interval nonzero_interval) (abs_pos.mpr nonzero_value)
    rw [hzero, hzero_mag] at hmag
    linarith
  rw [narrowness_eq_one_sub _ hproper hnonzero,
    narrowness_eq_one_sub _ proper nonzero_interval,
    width_irMul_pointInterval interval value proper, mag_irMul_pointInterval]
  have hpos : 0 < |value| := abs_pos.mpr nonzero_value
  rw [mul_div_mul_right (width interval) (mag interval) (ne_of_gt hpos)]

/-- Endpointwise sum of a finite family of intervals. -/
def sumIntervals {ι : Type} [DecidableEq ι] (s : Finset ι) (family : ι → Interval) : Interval where
  lower := ∑ index ∈ s, (family index).lower
  upper := ∑ index ∈ s, (family index).upper

@[simp] lemma sumIntervals_empty {ι : Type} [DecidableEq ι] (family : ι → Interval) :
    sumIntervals ∅ family = zeroInterval := by
  ext <;> simp [sumIntervals, zeroInterval]

lemma sumIntervals_insert {ι : Type} [DecidableEq ι] (s : Finset ι) (element : ι)
    (absent : element ∉ s) (family : ι → Interval) :
    sumIntervals (insert element s) family =
      add (family element) (sumIntervals s family) := by
  ext <;> simp [sumIntervals, add, Finset.sum_insert absent]

lemma sumIntervals_proper {ι : Type} [DecidableEq ι] (s : Finset ι) (family : ι → Interval)
    (proper : ∀ index ∈ s, (family index).IsProper) :
    (sumIntervals s family).IsProper := by
  show (∑ index ∈ s, (family index).lower) ≤
    ∑ index ∈ s, (family index).upper
  exact Finset.sum_le_sum (fun index member => proper index member)

lemma width_sumIntervals {ι : Type} [DecidableEq ι] (s : Finset ι) (family : ι → Interval) :
    width (sumIntervals s family) = ∑ index ∈ s, width (family index) := by
  show (∑ index ∈ s, (family index).upper) -
      (∑ index ∈ s, (family index).lower) =
    ∑ index ∈ s, ((family index).upper - (family index).lower)
  rw [← Finset.sum_sub_distrib]

lemma mag_sumIntervals_le {ι : Type} [DecidableEq ι] (s : Finset ι) (family : ι → Interval) :
    mag (sumIntervals s family) ≤ ∑ index ∈ s, mag (family index) := by
  induction s using Finset.induction with
  | empty =>
      show max |(0 : ℚ)| |(0 : ℚ)| ≤ 0
      simp
  | insert element rest absent ih =>
      rw [sumIntervals_insert rest element absent]
      calc mag (add (family element) (sumIntervals rest family))
          ≤ mag (family element) + mag (sumIntervals rest family) :=
            mag_add_le _ _
        _ ≤ mag (family element) + ∑ index ∈ rest, mag (family index) := by
            have := ih
            linarith
        _ = ∑ index ∈ insert element rest, mag (family index) := by
            rw [Finset.sum_insert absent]

lemma add_zeroInterval (interval : Interval) : add interval zeroInterval = interval := by
  ext <;> simp [add, zeroInterval]

lemma zeroInterval_add (interval : Interval) : add zeroInterval interval = interval := by
  ext <;> simp [add, zeroInterval]

/-- The narrowness of an interval sum is strictly below a bound that every
nonzero term is strictly below (book (1.43), iterated). -/
lemma narrowness_sumIntervals_lt {ι : Type} [DecidableEq ι] (s : Finset ι)
    (family : ι → Interval) (bound : ℚ) :
    (∀ index ∈ s, (family index).IsProper) →
    (∀ index ∈ s, family index ≠ zeroInterval →
      narrowness (family index) < bound) →
    sumIntervals s family ≠ zeroInterval →
    narrowness (sumIntervals s family) < bound := by
  induction s using Finset.induction with
  | empty =>
      intro _ _ nonzero
      exact absurd (by simp [sumIntervals, zeroInterval]) nonzero
  | insert element rest absent ih =>
      intro proper bound_holds nonzero
      rw [sumIntervals_insert rest element absent]
      have proper_element : (family element).IsProper :=
        proper element (Finset.mem_insert_self element rest)
      have proper_rest : ∀ index ∈ rest, (family index).IsProper :=
        fun index member => proper index (Finset.mem_insert_of_mem member)
      have bound_element : family element ≠ zeroInterval →
          narrowness (family element) < bound :=
        bound_holds element (Finset.mem_insert_self element rest)
      have bound_rest : ∀ index ∈ rest, family index ≠ zeroInterval →
          narrowness (family index) < bound :=
        fun index member =>
          bound_holds index (Finset.mem_insert_of_mem member)
      have hnonzero : add (family element) (sumIntervals rest family) ≠
          zeroInterval := by
        simpa [sumIntervals_insert rest element absent] using nonzero
      by_cases hrest : sumIntervals rest family = zeroInterval
      · have helement : family element ≠ zeroInterval := by
          intro hzero
          apply hnonzero
          rw [hzero, hrest, add_zeroInterval]
        rw [hrest, add_zeroInterval]
        exact bound_element helement
      · by_cases helement : family element = zeroInterval
        · rw [helement, zeroInterval_add]
          exact ih proper_rest bound_rest hrest
        · have hrest_bound : narrowness (sumIntervals rest family) < bound :=
            ih proper_rest bound_rest hrest
          have helement_bound : narrowness (family element) < bound :=
            bound_element helement
          have hproper_rest : (sumIntervals rest family).IsProper :=
            sumIntervals_proper rest family proper_rest
          have hle := narrowness_add_le_max (family element)
            (sumIntervals rest family) proper_element hproper_rest helement
            hrest hnonzero
          exact lt_of_le_of_lt hle (max_lt helement_bound hrest_bound)

/-- Theorem 6.4.1: if some row `k` has `0 ∉ b_k` and every nonzero entry of
that row is strictly narrower than `b_k`, then the tolerance solution set is
empty. -/
theorem tolerance_inconsistent_of_narrowness {m n : Nat}
    (matrix : Fin (m + 1) → Fin n → Interval)
    (rhs : Fin (m + 1) → Interval) (row : Fin (m + 1))
    (proper_matrix : ∀ i j, (matrix i j).IsProper)
    (proper_rhs : ∀ i, (rhs i).IsProper)
    (rhs_avoids_zero : avoidsZero (rhs row))
    (narrowness_bound : ∀ column, matrix row column ≠ zeroInterval →
      narrowness (matrix row column) < narrowness (rhs row)) :
    ¬ ∃ point, toleranceMember matrix rhs point := by
  rintro ⟨point, hpoint⟩
  have hrow : Included (rowProduct matrix point row) (rhs row) := hpoint row
  have hproper_row : (rowProduct matrix point row).IsProper :=
    rowProduct_proper matrix point proper_matrix row
  have hnonzero_row : rowProduct matrix point row ≠ zeroInterval := by
    intro hzero
    have hzero_in : Included zeroInterval (rhs row) := hzero ▸ hrow
    have hlow : (rhs row).lower ≤ 0 := hzero_in.1
    have hup : 0 ≤ (rhs row).upper := hzero_in.2
    rcases rhs_avoids_zero with hpositive | hnegative
    · linarith [hpositive.1]
    · linarith [hnegative.2]
  have hrow_avoids : avoidsZero (rowProduct matrix point row) := by
    have hproper : (rowProduct matrix point row).lower ≤
        (rowProduct matrix point row).upper := hproper_row
    rcases rhs_avoids_zero with hpositive | hnegative
    · left
      have hlow : 0 < (rowProduct matrix point row).lower := by
        linarith [hrow.1, hpositive.1]
      exact ⟨hlow, by linarith⟩
    · right
      have hup : (rowProduct matrix point row).upper < 0 := by
        linarith [hrow.2, hnegative.2]
      exact ⟨by linarith, hup⟩
  have hchi_rhs_le : narrowness (rhs row) ≤
      narrowness (rowProduct matrix point row) :=
    narrowness_inclusion _ _ hproper_row (proper_rhs row) hrow hrow_avoids
  have hchi_row_lt : narrowness (rowProduct matrix point row) <
      narrowness (rhs row) := by
    have hsum : sumIntervals Finset.univ
        (fun column => irMul (matrix row column) (pointInterval (point column))) =
        rowProduct matrix point row := by
      ext <;> simp [sumIntervals, rowProduct]
    rw [← hsum]
    apply narrowness_sumIntervals_lt Finset.univ _ (narrowness (rhs row))
    · intro column _
      show (irMul (matrix row column) (pointInterval (point column))).IsProper
      rw [irMul_pointInterval_eq]
      show min ((matrix row column).lower * point column)
          ((matrix row column).upper * point column) ≤
        max ((matrix row column).lower * point column)
          ((matrix row column).upper * point column)
      exact min_le_max
    · intro column _ hterm
      have hvalue : point column ≠ 0 := by
        intro hzero
        apply hterm
        ext <;> simp [hzero, irMul, pointInterval, zeroInterval,
          standardLower, standardUpper]
      have hentry : matrix row column ≠ zeroInterval := by
        intro hzero
        apply hterm
        ext <;> simp [hzero, irMul, pointInterval, zeroInterval,
          standardLower, standardUpper]
      rw [narrowness_mul_pointInterval _ _ (proper_matrix row column) hentry hvalue]
      exact narrowness_bound column hentry
    · rw [hsum]
      exact hnonzero_row
  linarith

/-- Condition (i) of theorem 6.4.1 cannot be dropped: for `A = [-1, 2]` and
`b = [-2, 6]` the tolerance set contains `1`, while `χ(A) = -1/2 < -1/3 = χ(b)`. -/
theorem condition_one_is_essential :
    (∃ point : Fin 1 → ℚ,
      toleranceMember (fun (_ : Fin 1) (_ : Fin 1) => (⟨-1, 2⟩ : Interval))
        (fun (_ : Fin 1) => (⟨-2, 6⟩ : Interval)) point) ∧
    narrowness (⟨-1, 2⟩ : Interval) < narrowness (⟨-2, 6⟩ : Interval) := by
  constructor
  · refine ⟨fun _ => 1, ?_⟩
    intro row
    have hrow : rowProduct
        (fun (_ : Fin 1) (_ : Fin 1) => (⟨-1, 2⟩ : Interval))
        (fun _ => (1 : ℚ)) row = ⟨-1, 2⟩ := by
      ext <;>
        simp [rowProduct, irMul, standardLower, standardUpper, pointInterval] <;>
        norm_num
    rw [hrow]
    show (-2 : ℚ) ≤ -1 ∧ (2 : ℚ) ≤ 6
    norm_num
  · norm_num [narrowness]

/-- The zero-free hypothesis of the narrowness inclusion law (1.46) is
necessary: `[-1, 1] ⊆ [-1, 2] ⊆ [-2, 2]`, but `χ([-1, 2]) = -1/2` lies
strictly above `χ([-1, 1]) = χ([-2, 2]) = -1`. -/
theorem narrowness_not_monotone_without_zero_free :
    Included (⟨-1, 1⟩ : Interval) (⟨-1, 2⟩ : Interval) ∧
    Included (⟨-1, 2⟩ : Interval) (⟨-2, 2⟩ : Interval) ∧
    narrowness (⟨-1, 1⟩ : Interval) = -1 ∧
    narrowness (⟨-2, 2⟩ : Interval) = -1 ∧
    narrowness (⟨-1, 2⟩ : Interval) = -1 / 2 := by
  have h1 : Included (⟨-1, 1⟩ : Interval) (⟨-1, 2⟩ : Interval) :=
    ⟨le_rfl, by norm_num⟩
  have h2 : Included (⟨-1, 2⟩ : Interval) (⟨-2, 2⟩ : Interval) :=
    ⟨by norm_num, le_rfl⟩
  have h3 : narrowness (⟨-1, 1⟩ : Interval) = -1 := by
    norm_num [narrowness]
  have h4 : narrowness (⟨-2, 2⟩ : Interval) = -1 := by
    norm_num [narrowness]
  have h5 : narrowness (⟨-1, 2⟩ : Interval) = -1 / 2 := by
    norm_num [narrowness]
  exact ⟨h1, h2, h3, h4, h5⟩


end ToleranceInconsistency

end IntvalpyKernel
