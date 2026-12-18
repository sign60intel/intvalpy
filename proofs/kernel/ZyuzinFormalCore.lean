import kernel.KrawczykMetricCore

/-!
Book §12.4, theorem 12.4.1 (V.S. Zyuzin): for a Kaucher system `C x = d` whose
proper projection has diagonal dominance, a formal solution exists and is
unique.

The book splits `C = D + E` with the diagonal `D`, iterates
`x(k+1) = (inv D) (d - E x(k))` and invokes Schroeder's fixed point theorem
because `|| |inv D| |E| ||_inf < 1` follows from the diagonal dominance.

This file machine-checks the rational core of that argument:

* `minMag`: the magnitude of the endpoint of an interval closest to zero,
  and `mag_inv_mul_minMag`: `mag (inv c) * minMag c = 1` for a zero-avoiding
  `c`;
* `diagonal_dominance_contraction_row_sum`: if `minMag (C i i)` dominates
  the off-diagonal row sum of magnitudes, then the row sums of the
  magnitude contraction matrix `Q = |inv D| |E|` are strictly below one;
* `fixed_point_unique_of_row_sum_lt_one`: an affine map `x -> K x + offset`
  with row sums of `|K|` below one has at most one fixed point (the
  maximum principle on the difference).

The formal solution itself (existence through Schroeder's fixed point
theorem over the reals), the Kaucher iteration operator and its multiplicative
algebra are not claimed here.  The statement is over finite rational endpoint
intervals only.
-/

namespace IntvalpyKernel

namespace ZyuzinFormal

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalNormCore (mag mag_nonneg)
open _root_.IntvalpyKernel.NeumannRegularity

set_option maxHeartbeats 1000000

noncomputable section

/-- Magnitude of the endpoint of an interval closest to zero. -/
def minMag (interval : Interval) : ℚ :=
  min |interval.lower| |interval.upper|

lemma minMag_nonneg (interval : Interval) : 0 ≤ minMag interval :=
  le_min (abs_nonneg _) (abs_nonneg _)

lemma minMag_pos {interval : Interval} (h : avoidsZero interval) :
    0 < minMag interval := by
  have lower_nonzero : interval.lower ≠ 0 := by
    rcases h with ⟨lower_pos, _⟩ | ⟨lower_neg, _⟩
    · exact ne_of_gt lower_pos
    · exact ne_of_lt lower_neg
  have upper_nonzero : interval.upper ≠ 0 := by
    rcases h with ⟨_, upper_pos⟩ | ⟨_, upper_neg⟩
    · exact ne_of_gt upper_pos
    · exact ne_of_lt upper_neg
  exact lt_min (abs_pos.mpr lower_nonzero) (abs_pos.mpr upper_nonzero)

/-- The magnitude of the Kaucher inverse is the reciprocal of the closest
endpoint magnitude. -/
lemma mag_inv_mul_minMag (interval : Interval) (h : avoidsZero interval) :
    mag (inv interval h) * minMag interval = 1 := by
  have lower_nonzero : interval.lower ≠ 0 := by
    rcases h with ⟨lower_pos, _⟩ | ⟨lower_neg, _⟩
    · exact ne_of_gt lower_pos
    · exact ne_of_lt lower_neg
  have upper_nonzero : interval.upper ≠ 0 := by
    rcases h with ⟨_, upper_pos⟩ | ⟨_, upper_neg⟩
    · exact ne_of_gt upper_pos
    · exact ne_of_lt upper_neg
  have min_positive : 0 < minMag interval := minMag_pos h
  have reciprocal_mag : mag (inv interval h) = 1 / minMag interval := by
    show max |1 / interval.lower| |1 / interval.upper| =
      1 / min |interval.lower| |interval.upper|
    rw [abs_div, abs_div, abs_one]
    have lower_positive : 0 < |interval.lower| := abs_pos.mpr lower_nonzero
    have upper_positive : 0 < |interval.upper| := abs_pos.mpr upper_nonzero
    rcases le_total |interval.lower| |interval.upper| with ordered | ordered
    · rw [min_eq_left ordered, max_eq_left]
      exact one_div_le_one_div_of_le lower_positive ordered
    · rw [min_eq_right ordered, max_eq_right]
      exact one_div_le_one_div_of_le upper_positive ordered
  rw [reciprocal_mag, div_mul_cancel₀ _ (ne_of_gt min_positive)]

/-- The magnitude matrix `Q = |inv D| |E|` of the Zyuzin iteration. -/
def zyuzinMagnitude {n : Nat}
    (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (diagonal_zero_free : ∀ index, avoidsZero (matrix index index)) :
    Matrix (n + 1) :=
  fun index other =>
    if other = index then 0
    else mag (inv (matrix index index) (diagonal_zero_free index)) *
      mag (matrix index other)

lemma zyuzinMagnitude_nonnegative {n : Nat}
    (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (diagonal_zero_free : ∀ index, avoidsZero (matrix index index)) :
    ∀ index other, 0 ≤ zyuzinMagnitude matrix diagonal_zero_free index other := by
  intro index other
  show 0 ≤ (if other = index then 0
    else mag (inv (matrix index index) (diagonal_zero_free index)) *
      mag (matrix index other))
  by_cases same : other = index
  · rw [if_pos same]
  · rw [if_neg same]
    exact mul_nonneg (mag_nonneg _) (mag_nonneg _)

/-- Diagonal dominance gives a strict row-sum contraction of the magnitude
matrix `Q = |inv D| |E|` of the Zyuzin iteration. -/
theorem diagonal_dominance_contraction_row_sum {n : Nat}
    (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (diagonal_zero_free : ∀ index, avoidsZero (matrix index index))
    (dominance : ∀ index,
      (∑ other ∈ Finset.univ.erase index, mag (matrix index other)) <
        minMag (matrix index index)) :
    ∀ index, rowSum (zyuzinMagnitude matrix diagonal_zero_free) index < 1 := by
  intro index
  have inverse_mag : mag (inv (matrix index index)
      (diagonal_zero_free index)) * minMag (matrix index index) = 1 :=
    mag_inv_mul_minMag _ _
  have inverse_positive :
      0 < mag (inv (matrix index index) (diagonal_zero_free index)) := by
    have := minMag_pos (diagonal_zero_free index)
    nlinarith [inverse_mag]
  have split : rowSum (zyuzinMagnitude matrix diagonal_zero_free) index =
      mag (inv (matrix index index) (diagonal_zero_free index)) *
        ∑ other ∈ Finset.univ.erase index, mag (matrix index other) := by
    show (∑ other, |zyuzinMagnitude matrix diagonal_zero_free index other|) = _
    rw [show (∑ other, |zyuzinMagnitude matrix diagonal_zero_free index other|) =
        ∑ other, (if other = index then 0
         else mag (inv (matrix index index) (diagonal_zero_free index)) *
           mag (matrix index other)) from by
      apply Finset.sum_congr rfl
      intro other _
      rw [abs_of_nonneg
        (zyuzinMagnitude_nonnegative matrix diagonal_zero_free index other)]
      rfl]
    rw [Finset.mul_sum]
    rw [← Finset.sum_erase_add Finset.univ
      (fun other => if other = index then 0
        else mag (inv (matrix index index) (diagonal_zero_free index)) *
          mag (matrix index other)) (Finset.mem_univ index)]
    rw [if_pos rfl, add_zero]
    apply Finset.sum_congr rfl
    intro other member
    have different : other ≠ index := Finset.ne_of_mem_erase member
    rw [if_neg different]
  rw [split]
  calc
    mag (inv (matrix index index) (diagonal_zero_free index)) *
        ∑ other ∈ Finset.univ.erase index, mag (matrix index other)
        < mag (inv (matrix index index) (diagonal_zero_free index)) *
          minMag (matrix index index) :=
          mul_lt_mul_of_pos_left (dominance index) inverse_positive
    _ = 1 := inverse_mag

/-- A nonnegative value dominated by a strict contraction of itself must
vanish. -/
lemma contraction_impossible (factor value : ℚ) (positive : 0 < value)
    (contractive : factor < 1) (bound : value ≤ factor * value) : False := by
  have product_lt : factor * value < 1 * value :=
    mul_lt_mul_of_pos_right contractive positive
  linarith [bound, product_lt]

/-- A contraction in the row-sum norm has at most one fixed point for the
affine map `x -> K x + offset`. -/
theorem fixed_point_unique_of_row_sum_lt_one {n : Nat}
    (matrix : Matrix (n + 1)) (offset : Vector (n + 1))
    (row_sum : ∀ row, rowSum matrix row < 1)
    {x y : Vector (n + 1)}
    (hx : x = matVec matrix x + offset)
    (hy : y = matVec matrix y + offset) :
    x = y := by
  have difference : x - y = matVec matrix (x - y) := by
    funext index
    have linear : matVec matrix (fun other => x other - y other) index =
        matVec matrix x index - matVec matrix y index := by
      show (∑ other, matrix index other * (x other - y other)) =
        (∑ other, matrix index other * x other) -
          ∑ other, matrix index other * y other
      rw [← Finset.sum_sub_distrib]
      apply Finset.sum_congr rfl
      intro other _
      ring
    have left := congrFun hx index
    have right := congrFun hy index
    simp only [Pi.add_apply] at left right
    show x index - y index = matVec matrix (fun other => x other - y other) index
    rw [linear]
    linarith
  by_contra different
  have some_nonzero : ∃ index, x index - y index ≠ 0 := by
    by_contra absent
    have all_zero : ∀ index, x index - y index = 0 := by
      intro index
      by_contra nonzero
      exact absent ⟨index, nonzero⟩
    apply different
    funext index
    exact sub_eq_zero.mp (all_zero index)
  obtain ⟨seed, seed_nonzero⟩ := some_nonzero
  obtain ⟨witness, _, maximal⟩ :=
    Finset.exists_max_image Finset.univ (fun index => |(x - y) index|)
      Finset.univ_nonempty
  have seed_positive : 0 < |x seed - y seed| := abs_pos.mpr seed_nonzero
  have witness_positive : 0 < |(x - y) witness| := by
    refine lt_of_lt_of_le ?_ (maximal seed (Finset.mem_univ seed))
    show 0 < |x seed - y seed|
    exact seed_positive
  have bound : |(x - y) witness| ≤
      ∑ other, |matrix witness other| * |(x - y) witness| := by
    have step1 : |(x - y) witness| ≤
        ∑ other, |matrix witness other * (x - y) other| := by
      rw [congrFun difference witness]
      exact Finset.abs_sum_le_sum_abs _ _
    have step2 : (∑ other, |matrix witness other * (x - y) other|) =
        ∑ other, |matrix witness other| * |(x - y) other| := by
      apply Finset.sum_congr rfl
      intro other _
      rw [abs_mul]
    have step3 : (∑ other, |matrix witness other| * |(x - y) other|) ≤
        ∑ other, |matrix witness other| * |(x - y) witness| := by
      apply Finset.sum_le_sum
      intro other _
      exact mul_le_mul_of_nonneg_left
        (maximal other (Finset.mem_univ other)) (abs_nonneg _)
    exact le_trans step1 (le_trans (le_of_eq step2) step3)
  have normalized :
      (∑ other, |matrix witness other| * |(x - y) witness|) =
        rowSum matrix witness * |(x - y) witness| := by
    rw [← Finset.sum_mul]
    rfl
  rw [normalized] at bound
  exact contraction_impossible (rowSum matrix witness)
    |(x - y) witness| witness_positive (row_sum witness) bound

/-- Book theorem 12.4.1, rational core: the Zyuzin iteration matrix has
row-sum contraction under diagonal dominance, and its affine fixed points
coincide. -/
theorem zyuzin_iteration_fixed_point_unique {n : Nat}
    (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (diagonal_zero_free : ∀ index, avoidsZero (matrix index index))
    (dominance : ∀ index,
      (∑ other ∈ Finset.univ.erase index, mag (matrix index other)) <
        minMag (matrix index index))
    (offset : Vector (n + 1))
    {x y : Vector (n + 1)}
    (hx : x = matVec (zyuzinMagnitude matrix diagonal_zero_free) x + offset)
    (hy : y = matVec (zyuzinMagnitude matrix diagonal_zero_free) y + offset) :
    x = y :=
  fixed_point_unique_of_row_sum_lt_one _ offset
    (diagonal_dominance_contraction_row_sum matrix diagonal_zero_free
      dominance)
    hx hy

end

end ZyuzinFormal

end IntvalpyKernel
