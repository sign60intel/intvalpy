import kernel.ToleranceInconsistency
import kernel.AeCharacterization
import kernel.ToleranceRowVertex

/-!
Book §5.4: characterization of the controllable solution set.

The controllable solution set of an interval system `A x = b` is

`Ξctl(A, b) = { x | (∀ b ∈ b)(∃ A ∈ A)(A x = b) } = { x | A · x ⊇ b }`.

Theorem 5.4.2 of the book is a sufficient criterion for nonemptiness: if for
every row `b_i ≠ 0`, `-1 < max χ(a_ij) ≤ χ(b_i)` and the "midpoint system"
`(mid A) x = mid b` is consistent, then its solution lies in `Ξctl(A, b)`.
This file machine-checks that criterion over finite rational data together
with the auxiliary proposition 5.4.1: if `mid p = mid q`, `mid p ≠ 0` and
`χ(p) ≤ χ(q)`, then `p ⊇ q`.  The NP-hardness of deciding emptiness, the
Lakes–Noskov linear representation (5.31), orthant-wise emptiness criteria
and any binary64/compiled execution are not claimed.
-/

namespace IntvalpyKernel

namespace ControllableSet

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalNormCore (mag)
open _root_.IntvalpyKernel.ToleranceFunctional
  (mid rad mid_add rad_add mid_rowProduct rad_rowProduct rowProduct pointInterval)
open _root_.IntvalpyKernel.ToleranceInconsistency
  (width narrowness narrowness_neg narrowness_eq_one_sub mag_pos
    neg_zeroInterval neg_neg sumIntervals sumIntervals_insert sumIntervals_proper
    add_zeroInterval zeroInterval_add narrowness_add_le_max
    irMul_pointInterval_eq narrowness_mul_pointInterval)
open _root_.IntvalpyKernel.AeCharacterization (rowSum)

set_option maxHeartbeats 800000

lemma mid_neg (interval : Interval) : mid (neg interval) = -mid interval := by
  show (-interval.upper + -interval.lower) / 2 =
    -((interval.lower + interval.upper) / 2)
  ring

lemma mag_eq_abs_mid_add_rad (interval : Interval) (proper : interval.IsProper) :
    mag interval = |mid interval| + rad interval := by
  have hleft : interval.lower = mid interval - rad interval :=
    _root_.IntvalpyKernel.ToleranceFunctional.lower_eq_mid_sub_rad interval
  have hright : interval.upper = mid interval + rad interval :=
    _root_.IntvalpyKernel.ToleranceFunctional.upper_eq_mid_add_rad interval
  have hproper : interval.lower ≤ interval.upper := proper
  have hrad : 0 ≤ rad interval := by
    show 0 ≤ (interval.upper - interval.lower) / 2
    linarith
  show max |interval.lower| |interval.upper| = |mid interval| + rad interval
  rw [hleft, hright]
  exact _root_.IntvalpyKernel.ToleranceFunctional.max_abs_sub_add _ _ hrad

lemma mid_zero_narrowness {interval : Interval} (proper : interval.IsProper)
    (mid_zero : mid interval = 0) :
    narrowness interval = -1 ∨ interval = zeroInterval := by
  by_cases hzero : interval = zeroInterval
  · exact Or.inr hzero
  · left
    have hmagnitude : mag interval = rad interval := by
      rw [mag_eq_abs_mid_add_rad interval proper, mid_zero, abs_zero, zero_add]
    have hwidth : width interval = 2 * rad interval := by
      show interval.upper - interval.lower = 2 * ((interval.upper - interval.lower) / 2)
      ring
    rw [narrowness_eq_one_sub interval proper hzero, hwidth, hmagnitude]
    have hrad_ne : rad interval ≠ 0 := by
      intro hzero_rad
      rw [hzero_rad] at hmagnitude
      exact (ne_of_gt (mag_pos interval hzero)) hmagnitude
    field_simp [hrad_ne]
    ring

lemma mid_ne_zero_of_narrowness {interval : Interval} (proper : interval.IsProper)
    (nonzero : interval ≠ zeroInterval) (narrowing : -1 < narrowness interval) :
    mid interval ≠ 0 := by
  intro hmid
  rcases mid_zero_narrowness proper hmid with hvalue | hzero
  · linarith
  · exact nonzero hzero

lemma included_neg_iff {first second : Interval} :
    Included (neg second) (neg first) ↔ Included second first := by
  constructor
  · intro h
    have hlow : -second.lower ≤ -first.lower := h.2
    have hup : -first.upper ≤ -second.upper := h.1
    constructor
    · linarith
    · linarith
  · intro h
    constructor
    · show -first.upper ≤ -second.upper
      linarith [h.2]
    · show -second.lower ≤ -first.lower
      linarith [h.1]

/-- Proposition 5.4.1 in its working form: equal nonzero midpoints and a
narrowness comparison force inclusion. -/
theorem included_of_mid_eq_of_narrowness {first second : Interval}
    (proper_first : first.IsProper) (proper_second : second.IsProper)
    (same_mid : mid first = mid second) (mid_nonzero : mid first ≠ 0)
    (comparison : narrowness first ≤ narrowness second) :
    Included second first := by
  have hmain : ∀ (left right : Interval), left.IsProper → right.IsProper →
      mid left = mid right → 0 < mid left → narrowness left ≤ narrowness right →
      Included right left := by
    intro left right hproper_left hproper_right hmid hpositive hcompare
    have hright_positive : 0 < mid right := by rw [← hmid]; exact hpositive
    have hproper_left' : left.lower ≤ left.upper := hproper_left
    have hproper_right' : right.lower ≤ right.upper := hproper_right
    have hleft_rad : 0 ≤ rad left := by
      show 0 ≤ (left.upper - left.lower) / 2
      linarith
    have hright_rad : 0 ≤ rad right := by
      show 0 ≤ (right.upper - right.lower) / 2
      linarith
    have hleft_lower : left.lower = mid left - rad left :=
      _root_.IntvalpyKernel.ToleranceFunctional.lower_eq_mid_sub_rad left
    have hleft_upper : left.upper = mid left + rad left :=
      _root_.IntvalpyKernel.ToleranceFunctional.upper_eq_mid_add_rad left
    have hright_lower : right.lower = mid right - rad right :=
      _root_.IntvalpyKernel.ToleranceFunctional.lower_eq_mid_sub_rad right
    have hright_upper : right.upper = mid right + rad right :=
      _root_.IntvalpyKernel.ToleranceFunctional.upper_eq_mid_add_rad right
    have hleft_chi : narrowness left =
        (mid left - rad left) / (mid left + rad left) := by
      have hbranch : |left.lower| ≤ |left.upper| := by
        rw [hleft_lower, hleft_upper]
        have hsum : 0 ≤ mid left + rad left := by linarith
        rw [abs_of_nonneg hsum, abs_le]
        constructor <;> linarith
      rw [narrowness, ite_eq_left hbranch, hleft_lower, hleft_upper]
    have hright_chi : narrowness right =
        (mid right - rad right) / (mid right + rad right) := by
      have hbranch : |right.lower| ≤ |right.upper| := by
        rw [hright_lower, hright_upper]
        have hsum : 0 ≤ mid right + rad right := by linarith
        rw [abs_of_nonneg hsum, abs_le]
        constructor <;> linarith
      rw [narrowness, ite_eq_left hbranch, hright_lower, hright_upper]
    have hleft_den : 0 < mid left + rad left := by linarith
    have hright_den : 0 < mid right + rad right := by linarith
    have hcross := (div_le_div_iff₀ hleft_den hright_den).mp (by
      rw [← hleft_chi, ← hright_chi]
      exact hcompare)
    have hradius : rad right ≤ rad left := by nlinarith [hmid]
    constructor
    · rw [hleft_lower, hright_lower, hmid]
      linarith
    · rw [hleft_upper, hright_upper, hmid]
      linarith
  rcases lt_or_gt_of_ne mid_nonzero with hnegative | hpositive
  · have hneg_positive : 0 < mid (neg first) := by
      rw [mid_neg]
      linarith
    have hproper_first' : first.lower ≤ first.upper := proper_first
    have hproper_second' : second.lower ≤ second.upper := proper_second
    have hproper_first : (neg first).IsProper := by
      show -first.upper ≤ -first.lower
      linarith
    have hproper_second : (neg second).IsProper := by
      show -second.upper ≤ -second.lower
      linarith
    have hneg_mid : mid (neg first) = mid (neg second) := by
      rw [mid_neg, mid_neg, same_mid]
    have hneg_compare : narrowness (neg first) ≤ narrowness (neg second) := by
      rw [narrowness_neg first proper_first, narrowness_neg second proper_second]
      exact comparison
    have hresult := hmain (neg first) (neg second) hproper_first hproper_second
      hneg_mid hneg_positive hneg_compare
    rwa [included_neg_iff] at hresult
  · exact hmain first second proper_first proper_second same_mid hpositive comparison

/-- Non-strict version of the iterated bound (1.43) for the narrowness of a
finite interval sum. -/
lemma narrowness_sumIntervals_le {ι : Type} [DecidableEq ι] (s : Finset ι)
    (family : ι → Interval) (bound : ℚ) :
    (∀ index ∈ s, (family index).IsProper) →
    (∀ index ∈ s, family index ≠ zeroInterval → narrowness (family index) ≤ bound) →
    sumIntervals s family ≠ zeroInterval →
    narrowness (sumIntervals s family) ≤ bound := by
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
          narrowness (family element) ≤ bound :=
        bound_holds element (Finset.mem_insert_self element rest)
      have bound_rest : ∀ index ∈ rest, family index ≠ zeroInterval →
          narrowness (family index) ≤ bound :=
        fun index member => bound_holds index (Finset.mem_insert_of_mem member)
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
        · have hrest_bound : narrowness (sumIntervals rest family) ≤ bound :=
            ih proper_rest bound_rest hrest
          have helement_bound : narrowness (family element) ≤ bound :=
            bound_element helement
          have hproper_rest : (sumIntervals rest family).IsProper :=
            sumIntervals_proper rest family proper_rest
          have hle := narrowness_add_le_max (family element)
            (sumIntervals rest family) proper_element hproper_rest helement
            hrest hnonzero
          exact le_trans hle (max_le helement_bound hrest_bound)

/-- Theorem 5.4.2: under the narrowness conditions (i) and (ii) of the book, a
solution of the midpoint system lies in the controllable solution set
`Ξctl(A, b) = { x | A · x ⊇ b }`. -/
theorem controllable_midpoint_member {m n : Nat}
    (matrix : Fin (m + 1) → Fin n → Interval) (rhs : Fin (m + 1) → Interval)
    (point : Fin n → ℚ)
    (proper_matrix : ∀ i j, (matrix i j).IsProper)
    (proper_rhs : ∀ i, (rhs i).IsProper)
    (nonzero_rhs : ∀ i, rhs i ≠ zeroInterval)
    (narrowness_condition : ∀ i j, matrix i j ≠ zeroInterval →
      narrowness (matrix i j) ≤ narrowness (rhs i))
    (strict_narrowness : ∀ i, -1 < narrowness (rhs i))
    (mid_solution : ∀ i, ∑ j, mid (matrix i j) * point j = mid (rhs i)) :
    ∀ i, Included (rhs i) (rowSum (matrix i) point) := by
  intro i
  have hproper_row : ∀ column, (matrix i column).IsProper :=
    fun column => proper_matrix i column
  have hmid_eq : mid (rowSum (matrix i) point) = mid (rhs i) := by
    have hsingle : rowSum (matrix i) point =
        rowProduct (fun _ : Fin 1 => matrix i) point 0 := rfl
    rw [hsingle, mid_rowProduct]
    exact mid_solution i
  have hmid_nonzero : mid (rowSum (matrix i) point) ≠ 0 := by
    rw [hmid_eq]
    exact mid_ne_zero_of_narrowness (proper_rhs i) (nonzero_rhs i)
      (strict_narrowness i)
  have hchi_le : narrowness (rowSum (matrix i) point) ≤ narrowness (rhs i) := by
    have hsum_eq : sumIntervals Finset.univ
        (fun column => irMul (matrix i column) (pointInterval (point column))) =
        rowSum (matrix i) point := by
      ext <;> simp [sumIntervals, rowSum]
    rw [← hsum_eq]
    apply narrowness_sumIntervals_le Finset.univ _ (narrowness (rhs i))
    · intro column _
      show (irMul (matrix i column) (pointInterval (point column))).IsProper
      rw [_root_.IntvalpyKernel.ToleranceInconsistency.irMul_pointInterval_eq]
      show min ((matrix i column).lower * point column)
          ((matrix i column).upper * point column) ≤
        max ((matrix i column).lower * point column)
          ((matrix i column).upper * point column)
      exact min_le_max
    · intro column _ hterm
      have hvalue : point column ≠ 0 := by
        intro hzero
        apply hterm
        ext <;> simp [hzero, irMul, pointInterval, zeroInterval,
          standardLower, standardUpper]
      have hentry : matrix i column ≠ zeroInterval := by
        intro hzero
        apply hterm
        ext <;> simp [hzero, irMul, pointInterval, zeroInterval,
          standardLower, standardUpper]
      rw [_root_.IntvalpyKernel.ToleranceInconsistency.narrowness_mul_pointInterval
        _ _ (proper_matrix i column) hentry hvalue]
      exact narrowness_condition i column hentry
    · rw [hsum_eq]
      intro hzero
      apply hmid_nonzero
      simp [hzero, mid, zeroInterval]
  exact included_of_mid_eq_of_narrowness
    (sumIntervals_proper Finset.univ _ (fun column _ => by
      show (irMul (matrix i column) (pointInterval (point column))).IsProper
      rw [_root_.IntvalpyKernel.ToleranceInconsistency.irMul_pointInterval_eq]
      show min ((matrix i column).lower * point column)
          ((matrix i column).upper * point column) ≤
        max ((matrix i column).lower * point column)
          ((matrix i column).upper * point column)
      exact min_le_max)) (proper_rhs i) hmid_eq hmid_nonzero hchi_le

end ControllableSet

end IntvalpyKernel
