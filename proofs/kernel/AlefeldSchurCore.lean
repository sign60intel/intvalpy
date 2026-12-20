import kernel.HMatrix
import kernel.ZyuzinFormalCore

/-!
Book theorem 7.2.1 (Alefeld): if `A` is an H-matrix then the interval Gauss
method applies to `A x = b` without permutations, and `|IGA(A, b)| <= <A>^{-1} |b|`.

The forward elimination is a sequence of Schur complements, and the proof
rests on proposition 7.2.1: the Schur complement of an M-matrix is an M-matrix
and the comparison matrix of the interval Schur complement dominates the
Schur complement of the comparison matrix, so the H-matrix property is
preserved.  This file machine-checks the M-matrix part on the leading 1x1
block:

* `matrix_pivot_positive`: the pivot of an M-matrix is positive;
* `mMatrix_schur`: the Schur complement of an M-matrix (Fan Tzu criterion:
  Z-matrix with a positive vector whose image is positive) is again an
  M-matrix, with the positive vector given by the tail of the witness.

* `intervalComparison_intervalSchur_ge`: the interval comparison
  `<schur(A)> >= schur(<A>)` of proposition 7.2.1(i), for a proper interval
  matrix with a zero-avoiding pivot;
* `isMMatrix_intervalSchur`: proposition 7.2.1(iii), the H-matrix property is
  preserved by the interval Schur complement.

The final estimate `|IGA(A,b)| <= <A>^{-1}|b|` of theorem 7.2.1 and compiled
execution are not claimed.
-/

namespace IntvalpyKernel

namespace AlefeldSchur

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.NeumannRegularity
open _root_.IntvalpyKernel.MMatrix (IsMMatrix)
open _root_.IntvalpyKernel.HMatrix (intervalComparison intervalComparantEntry)
open _root_.IntvalpyKernel.IntervalNormCore (mag mag_nonneg)
open _root_.IntvalpyKernel.ZyuzinFormal
  (minMag minMag_pos mag_inv_mul_minMag)

set_option maxHeartbeats 800000

/-- Schur complement of the leading `1 x 1` block. -/
def pointSchur {n : Nat} (matrix : Matrix (n + 1)) : Matrix n :=
  fun row column =>
    matrix row.succ column.succ -
      matrix row.succ 0 * (matrix 0 0)⁻¹ * matrix 0 column.succ

/-- The leading block decomposition of a matrix-vector product. -/
lemma matVec_head {n : Nat} (matrix : Matrix (n + 1)) (vector : Vector (n + 1))
    (row : Fin (n + 1)) :
    matVec matrix vector row =
      matrix row 0 * vector 0 +
        ∑ index : Fin n, matrix row index.succ * vector index.succ := by
  rw [matVec, Fin.sum_univ_succ]

/-- The pivot of an M-matrix is positive. -/
theorem matrix_pivot_positive {n : Nat} {matrix : Matrix (n + 1)}
    (criterion : IsMMatrix matrix) : 0 < matrix 0 0 := by
  obtain ⟨zmatrix, vector, positive, image⟩ := criterion
  have head := image 0
  rw [matVec_head] at head
  have tailNonpositive :
      (∑ index : Fin n, matrix 0 index.succ * vector index.succ) ≤ 0 :=
    Finset.sum_nonpos (fun index _ =>
      mul_nonpos_of_nonpos_of_nonneg
        (zmatrix 0 index.succ (fun equal => Fin.succ_ne_zero index equal.symm))
        (le_of_lt (positive index.succ)))
  have vectorPositive : 0 < vector 0 := positive 0
  nlinarith [head, tailNonpositive, vectorPositive]

/-- Proposition 7.2.1 (ii): the Schur complement of an M-matrix is an
M-matrix. -/
theorem mMatrix_schur {n : Nat} {matrix : Matrix (n + 1)}
    (criterion : IsMMatrix matrix) : IsMMatrix (pointSchur matrix) := by
  have pivot := matrix_pivot_positive criterion
  obtain ⟨zmatrix, vector, positive, image⟩ := criterion
  have pivotInverseNonnegative : 0 ≤ (matrix 0 0)⁻¹ :=
    inv_nonneg.mpr (le_of_lt pivot)
  have pivotInversePositive : 0 < (matrix 0 0)⁻¹ := inv_pos.mpr pivot
  constructor
  · intro row column different
    have offDiagonal : matrix row.succ column.succ ≤ 0 :=
      zmatrix _ _ (fun equal => different (Fin.succ_injective _ equal))
    have firstNonpositive : matrix row.succ 0 ≤ 0 :=
      zmatrix _ _ (Fin.succ_ne_zero row)
    have secondNonpositive : matrix 0 column.succ ≤ 0 :=
      zmatrix _ _ (fun equal => Fin.succ_ne_zero column equal.symm)
    have productNonnegative :
        0 ≤ matrix row.succ 0 * (matrix 0 0)⁻¹ * matrix 0 column.succ := by
      have hfirst : matrix row.succ 0 * (matrix 0 0)⁻¹ ≤ 0 :=
        mul_nonpos_of_nonpos_of_nonneg firstNonpositive pivotInverseNonnegative
      have hrewrite : matrix row.succ 0 * (matrix 0 0)⁻¹ * matrix 0 column.succ =
          (-matrix row.succ 0) * (matrix 0 0)⁻¹ * (-matrix 0 column.succ) := by
        ring
      rw [hrewrite]
      exact mul_nonneg (mul_nonneg (by linarith) pivotInverseNonnegative) (by linarith)
    show matrix row.succ column.succ -
        matrix row.succ 0 * (matrix 0 0)⁻¹ * matrix 0 column.succ ≤ 0
    linarith
  · refine ⟨fun index => vector index.succ, fun index => positive index.succ, ?_⟩
    intro row
    have tailImage := image row.succ
    rw [matVec_head] at tailImage
    have headImage := image 0
    rw [matVec_head] at headImage
    have firstNonpositive : matrix row.succ 0 ≤ 0 :=
      zmatrix _ _ (Fin.succ_ne_zero row)
    have headInverse :
        -vector 0 < (matrix 0 0)⁻¹ *
          (∑ index : Fin n, matrix 0 index.succ * vector index.succ) := by
      have := mul_lt_mul_of_pos_left headImage pivotInversePositive
      rw [mul_add, ← mul_assoc, inv_mul_cancel₀ (ne_of_gt pivot), one_mul,
        mul_zero] at this
      linarith
    have scaled :
        matrix row.succ 0 * vector 0 ≤
          -(matrix row.succ 0) *
            ((matrix 0 0)⁻¹ *
              ∑ index : Fin n, matrix 0 index.succ * vector index.succ) := by
      have nonneg : 0 ≤ -matrix row.succ 0 := by linarith
      have := mul_le_mul_of_nonneg_left (le_of_lt headInverse) nonneg
      nlinarith [this]
    have tailStrict :
        -matrix row.succ 0 * vector 0 <
          ∑ index : Fin n, matrix row.succ index.succ * vector index.succ := by
      nlinarith [tailImage]
    have expand :
        (∑ column : Fin n, pointSchur matrix row column * vector column.succ) =
          (∑ index : Fin n, matrix row.succ index.succ * vector index.succ) -
            matrix row.succ 0 * (matrix 0 0)⁻¹ *
              ∑ index : Fin n, matrix 0 index.succ * vector index.succ := by
      rw [show
          (∑ index : Fin n, matrix row.succ index.succ * vector index.succ) -
              matrix row.succ 0 * (matrix 0 0)⁻¹ *
                ∑ index : Fin n, matrix 0 index.succ * vector index.succ =
            ∑ index : Fin n,
              (matrix row.succ index.succ * vector index.succ -
                matrix row.succ 0 * (matrix 0 0)⁻¹ *
                  (matrix 0 index.succ * vector index.succ)) by
        rw [Finset.sum_sub_distrib, Finset.mul_sum]]
      apply Finset.sum_congr rfl
      intro index _
      show (matrix row.succ index.succ -
          matrix row.succ 0 * (matrix 0 0)⁻¹ * matrix 0 index.succ) *
          vector index.succ =
        matrix row.succ index.succ * vector index.succ -
          matrix row.succ 0 * (matrix 0 0)⁻¹ *
            (matrix 0 index.succ * vector index.succ)
      ring
    show 0 < ∑ column : Fin n, pointSchur matrix row column * vector column.succ
    rw [expand]
    linarith [tailStrict, scaled]

/-- The pivot of an H-matrix excludes zero, so the first elimination step is
defined. -/
theorem hMatrix_pivot_avoidsZero {n : Nat} (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (proper : ∀ row column, (matrix row column).IsProper)
    (criterion : IsMMatrix (intervalComparison matrix)) :
    avoidsZero (matrix 0 0) := by
  have pivot := matrix_pivot_positive criterion
  have comparant : intervalComparison matrix 0 0 =
      intervalComparantEntry (matrix 0 0) := by
    simp [intervalComparison]
  rw [comparant] at pivot
  unfold intervalComparantEntry at pivot
  split_ifs at pivot with inside
  · linarith
  · have minPositive : 0 < min |(matrix 0 0).lower| |(matrix 0 0).upper| := pivot
    have lowerPositive : 0 < |(matrix 0 0).lower| :=
      lt_of_lt_of_le minPositive (min_le_left _ _)
    have upperPositive : 0 < |(matrix 0 0).upper| :=
      lt_of_lt_of_le minPositive (min_le_right _ _)
    rcases le_total 0 (matrix 0 0).lower with hlower | hlower
    · have hlowerPositive : 0 < (matrix 0 0).lower :=
        lt_of_le_of_ne hlower (Ne.symm (abs_pos.mp lowerPositive))
      have hupperNonnegative : 0 ≤ (matrix 0 0).upper :=
        le_trans hlower (proper 0 0)
      exact Or.inl ⟨hlowerPositive,
        lt_of_le_of_ne hupperNonnegative (Ne.symm (abs_pos.mp upperPositive))⟩
    · have hupperNegative : (matrix 0 0).upper < 0 :=
        lt_of_not_ge (fun hupper => inside ⟨hlower, hupper⟩)
      have hnegative : (matrix 0 0).lower < 0 := by
        rcases lt_or_eq_of_le hlower with hlt | heq
        · exact hlt
        · exact absurd heq (abs_pos.mp lowerPositive)
      exact Or.inr ⟨hnegative, hupperNegative⟩

lemma mag_neg_local (interval : Interval) : mag (neg interval) = mag interval := by
  show max |(-interval.upper)| |(-interval.lower)| = max |interval.lower| |interval.upper|
  rw [abs_neg, abs_neg, max_comm]

lemma sub_eq_add_neg (left right : Interval) : sub left right = add left (neg right) := by
  apply Interval.ext
  · show left.lower - right.upper = left.lower + -right.upper
    ring
  · show left.upper - right.lower = left.upper + -right.lower
    ring

lemma mag_sub_le (left right : Interval) :
    mag (sub left right) ≤ mag left + mag right := by
  rw [sub_eq_add_neg]
  calc mag (add left (neg right)) ≤ mag left + mag (neg right) :=
        IntervalNormCore.mag_add_le left (neg right)
    _ = mag left + mag right := by rw [mag_neg_local]

lemma intervalComparantEntry_eq_minMag {interval : Interval} (h : avoidsZero interval) :
    intervalComparantEntry interval = minMag interval := by
  unfold intervalComparantEntry minMag
  rw [ite_eq_right]
  rcases h with ⟨lower, upper⟩ | ⟨lower, upper⟩
  · exact fun contains => (not_le_of_gt lower) contains.1
  · exact fun contains => (not_le_of_gt upper) contains.2

lemma intervalComparantEntry_add_ge (left right : Interval) :
    intervalComparantEntry left - mag right ≤ intervalComparantEntry (add left right) := by
  rw [show intervalComparantEntry left =
      (if left.lower ≤ 0 ∧ 0 ≤ left.upper then 0 else min |left.lower| |left.upper|) from rfl,
    show intervalComparantEntry (add left right) =
      (if (add left right).lower ≤ 0 ∧ 0 ≤ (add left right).upper then 0
        else min |(add left right).lower| |(add left right).upper|) from rfl]
  by_cases hleft : left.lower ≤ 0 ∧ 0 ≤ left.upper
  · rw [if_pos hleft]
    by_cases hsum : (add left right).lower ≤ 0 ∧ 0 ≤ (add left right).upper
    · rw [if_pos hsum]
      linarith [mag_nonneg right]
    · rw [if_neg hsum]
      have : 0 ≤ min |(add left right).lower| |(add left right).upper| :=
        le_min (abs_nonneg _) (abs_nonneg _)
      linarith [mag_nonneg right]
  · rw [if_neg hleft]
    by_cases hsum : (add left right).lower ≤ 0 ∧ 0 ≤ (add left right).upper
    · rw [if_pos hsum]
      have hmin_l : min |left.lower| |left.upper| ≤ |left.lower| := min_le_left _ _
      have hmin_u : min |left.lower| |left.upper| ≤ |left.upper| := min_le_right _ _
      have hmag_l : |right.lower| ≤ mag right := le_max_left _ _
      have hmag_u : |right.upper| ≤ mag right := le_max_right _ _
      have hsum_l : left.lower + right.lower ≤ 0 := hsum.1
      have hsum_u : 0 ≤ left.upper + right.upper := hsum.2
      rcases not_and_or.mp hleft with hl | hu
      · have hl' : 0 < left.lower := lt_of_not_ge hl
        rw [abs_of_pos hl'] at hmin_l
        have hright_neg : right.lower < 0 := by linarith
        rw [abs_of_neg hright_neg] at hmag_l
        rw [abs_of_pos hl']
        nlinarith
      · have hu' : left.upper < 0 := lt_of_not_ge hu
        rw [abs_of_neg hu'] at hmin_u
        have hright_pos : 0 < right.upper := by linarith
        rw [abs_of_pos hright_pos] at hmag_u
        rw [abs_of_neg hu']
        nlinarith
    · rw [if_neg hsum]
      have h1 : |left.lower| - mag right ≤ |(add left right).lower| := by
        show |left.lower| - mag right ≤ |left.lower + right.lower|
        have htri : |left.lower| ≤ |left.lower + right.lower| + |right.lower| := by
          calc |left.lower| = |(left.lower + right.lower) + (-right.lower)| := by ring_nf
            _ ≤ |left.lower + right.lower| + |-right.lower| := abs_add_le _ _
            _ = |left.lower + right.lower| + |right.lower| := by rw [abs_neg]
        have hm : |right.lower| ≤ mag right := le_max_left _ _
        linarith
      have h2 : |left.upper| - mag right ≤ |(add left right).upper| := by
        show |left.upper| - mag right ≤ |left.upper + right.upper|
        have htri : |left.upper| ≤ |left.upper + right.upper| + |right.upper| := by
          calc |left.upper| = |(left.upper + right.upper) + (-right.upper)| := by ring_nf
            _ ≤ |left.upper + right.upper| + |-right.upper| := abs_add_le _ _
            _ = |left.upper + right.upper| + |right.upper| := by rw [abs_neg]
        have hm : |right.upper| ≤ mag right := le_max_right _ _
        linarith
      have hmin_eq : min (|left.lower| - mag right) (|left.upper| - mag right) =
          min |left.lower| |left.upper| - mag right := by
        rcases le_total |left.lower| |left.upper| with h | h
        · rw [min_eq_left h, min_eq_left (by linarith)]
        · rw [min_eq_right h, min_eq_right (by linarith)]
      have hmono : min (|left.lower| - mag right) (|left.upper| - mag right) ≤
          min |(add left right).lower| |(add left right).upper| :=
        min_le_min h1 h2
      linarith [hmin_eq]

lemma intervalComparantEntry_sub_ge (left right : Interval) :
    intervalComparantEntry left - mag right ≤ intervalComparantEntry (sub left right) := by
  have h := intervalComparantEntry_add_ge left (neg right)
  rw [mag_neg_local] at h
  rwa [sub_eq_add_neg]

lemma mag_reciprocal (interval : Interval) (h : avoidsZero interval) :
    mag (reciprocal interval) = 1 / minMag interval := by
  have hdual : reciprocal interval = dual (inv interval h) := by
    apply Interval.ext <;> rfl
  have hmag_dual : mag (dual (inv interval h)) = mag (inv interval h) := by
    show max |(inv interval h).upper| |(inv interval h).lower| =
      max |(inv interval h).lower| |(inv interval h).upper|
    rw [max_comm]
  rw [hdual, hmag_dual]
  have hm : minMag interval ≠ 0 := ne_of_gt (minMag_pos h)
  rw [eq_div_iff hm]
  simpa [mul_comm] using mag_inv_mul_minMag interval h

/-- Interval Schur complement of the leading `1 x 1` block, (7.15). -/

def intervalSchur {n : Nat} (matrix : Fin (n + 1) → Fin (n + 1) → Interval) :
    Fin n → Fin n → Interval :=
  fun row column =>
    sub (matrix row.succ column.succ)
      (irMul (irMul (matrix row.succ 0) (reciprocal (matrix 0 0)))
        (matrix 0 column.succ))

lemma pointSchur_intervalComparison {n : Nat} (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (pivot : avoidsZero (matrix 0 0)) (row column : Fin n) :
    pointSchur (intervalComparison matrix) row column =
      (if row = column then intervalComparantEntry (matrix row.succ column.succ)
        else -mag (matrix row.succ column.succ)) -
      mag (matrix row.succ 0) * (1 / minMag (matrix 0 0)) *
        mag (matrix 0 column.succ) := by
  unfold pointSchur
  have h00 : intervalComparison matrix 0 0 = minMag (matrix 0 0) := by
    unfold intervalComparison
    rw [if_pos rfl]
    exact intervalComparantEntry_eq_minMag pivot
  have hrow0 : intervalComparison matrix row.succ 0 = -mag (matrix row.succ 0) := by
    unfold intervalComparison
    rw [if_neg (Fin.succ_ne_zero row)]
  have h0col : intervalComparison matrix 0 column.succ = -mag (matrix 0 column.succ) := by
    unfold intervalComparison
    rw [if_neg (Ne.symm (Fin.succ_ne_zero column))]
  have hrc : intervalComparison matrix row.succ column.succ =
      (if row = column then intervalComparantEntry (matrix row.succ column.succ)
        else -mag (matrix row.succ column.succ)) := by
    unfold intervalComparison
    by_cases same : row = column
    · subst same
      rw [if_pos rfl, if_pos rfl]
    · rw [if_neg same, if_neg (fun equal => same (Fin.succ_inj.mp equal))]
  rw [h00, hrow0, h0col, hrc]
  have hm : minMag (matrix 0 0) ≠ 0 := ne_of_gt (minMag_pos pivot)
  field_simp

lemma intervalComparison_diagonal {n : Nat} (matrix : Fin n → Fin n → Interval)
    (index : Fin n) :
    intervalComparison matrix index index = intervalComparantEntry (matrix index index) := by
  unfold intervalComparison
  rw [if_pos rfl]

lemma intervalComparison_offDiagonal {n : Nat} (matrix : Fin n → Fin n → Interval)
    {row column : Fin n} (different : row ≠ column) :
    intervalComparison matrix row column = -mag (matrix row column) := by
  unfold intervalComparison
  rw [if_neg different]

theorem intervalComparison_intervalSchur_ge {n : Nat}
    (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (proper : ∀ row column, (matrix row column).IsProper)
    (pivot : avoidsZero (matrix 0 0)) :
    ∀ row column,
      pointSchur (intervalComparison matrix) row column ≤
        intervalComparison (intervalSchur matrix) row column := by
  intro row column
  have hpoint := pointSchur_intervalComparison matrix pivot row column
  have hproduct : mag (irMul (irMul (matrix row.succ 0) (reciprocal (matrix 0 0)))
      (matrix 0 column.succ)) ≤
      mag (matrix row.succ 0) * (1 / minMag (matrix 0 0)) *
        mag (matrix 0 column.succ) := by
    have hrecip : mag (reciprocal (matrix 0 0)) = 1 / minMag (matrix 0 0) :=
      mag_reciprocal _ pivot
    calc mag (irMul (irMul (matrix row.succ 0) (reciprocal (matrix 0 0)))
          (matrix 0 column.succ))
        ≤ mag (irMul (matrix row.succ 0) (reciprocal (matrix 0 0))) *
            mag (matrix 0 column.succ) := IntervalNormCore.mag_irMul_le
      _ ≤ (mag (matrix row.succ 0) * mag (reciprocal (matrix 0 0))) *
            mag (matrix 0 column.succ) :=
          mul_le_mul_of_nonneg_right IntervalNormCore.mag_irMul_le (mag_nonneg _)
      _ = mag (matrix row.succ 0) * (1 / minMag (matrix 0 0)) *
            mag (matrix 0 column.succ) := by rw [hrecip]
  have hcomp := intervalComparantEntry_sub_ge (matrix row.succ column.succ)
      (irMul (irMul (matrix row.succ 0) (reciprocal (matrix 0 0)))
        (matrix 0 column.succ))
  rw [hpoint]
  by_cases same : row = column
  · subst same
    rw [if_pos rfl, intervalComparison_diagonal (intervalSchur matrix) row]
    unfold intervalSchur
    linarith [hcomp, hproduct]
  · rw [if_neg same, intervalComparison_offDiagonal (intervalSchur matrix) same]
    unfold intervalSchur
    have hmag := mag_sub_le (matrix row.succ column.succ)
      (irMul (irMul (matrix row.succ 0) (reciprocal (matrix 0 0)))
        (matrix 0 column.succ))
    linarith [hmag, hproduct]

theorem isMMatrix_intervalSchur {n : Nat}
    (matrix : Fin (n + 1) → Fin (n + 1) → Interval)
    (proper : ∀ row column, (matrix row column).IsProper)
    (criterion : IsMMatrix (intervalComparison matrix)) :
    IsMMatrix (intervalComparison (intervalSchur matrix)) := by
  have pivot : avoidsZero (matrix 0 0) := hMatrix_pivot_avoidsZero matrix proper criterion
  obtain ⟨_, vector, positive, image⟩ := mMatrix_schur criterion
  constructor
  · intro row column different
    rw [intervalComparison_offDiagonal (intervalSchur matrix) different]
    exact neg_nonpos.mpr (mag_nonneg _)
  · refine ⟨vector, positive, fun row => lt_of_lt_of_le (image row) ?_⟩
    exact MMatrix.matVec_monotone
      (fun r c => intervalComparison_intervalSchur_ge matrix proper pivot r c)
      (fun index => le_of_lt (positive index)) row

end AlefeldSchur

end IntvalpyKernel
