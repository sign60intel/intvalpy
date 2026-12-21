import kernel.HMatrix
import kernel.KaucherSubdistributivity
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

* `iga`: the interval Gauss algorithm, recursively along the leading `1 x 1`
  block (elimination, recursive solution of the reduced system, back
  substitution);
* `iga_mag_le`: the estimate `|IGA(A,b)| <= <A>^{-1}|b|` of theorem 7.2.1,
  componentwise for the magnitude vector, by induction on the dimension.

* `pointSchur_mulVec_tail`: the Schur complement of a solved block system
  solves the reduced system;
* `mulVec_of_pointSchur`: a solution of the reduced system extends to a
  solution of the full block system by back substitution;
* `iga_optimal_one`: the `1 x 1` case of the Barth-Nuding-Beck optimality,
  the interval Gauss result is the exact hull of the quotients `t / a'`;
* `lowerBoundary_intervalSchur`: the lower boundary of the interval Schur
  complement is the point Schur complement of the lower boundary;
* `upperBoundary_intervalSchur`: the same for the upper boundary, under the
  Z-matrix upper sign;
* `igaTail_contains_zero`: the reduced right-hand side contains zero when the
  original one does (sign preservation for the induction);
* `iga_endpoints_zero`: the `1 x 1` base case, the interval Gauss endpoints
  solve the boundary system;
* `iga_endpoints_zero_member`: for `0 in b`, the interval Gauss endpoints solve
  the lower-boundary system, by induction on the dimension;
* `iga_hull_zero_member`: consequently the interval Gauss result is the hull
  `[A_l^-1 b_l, A_l^-1 b_u]` for `0 in b`;
* `iga_endpoints_nonpos` and `iga_endpoints_nonneg`: the sign-definite cases,
  the Gauss endpoints solve the boundary systems `[A_l^-1 b_l, A_u^-1 b_u]`
  and `[A_u^-1 b_l, A_l^-1 b_u]` respectively;
* `iga_neg_rhs`: negating the right-hand side negates the interval Gauss
  result.

Compiled execution is not claimed.
-/

namespace IntvalpyKernel

namespace AlefeldSchur

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.NeumannRegularity
open _root_.IntvalpyKernel.MMatrix (IsMMatrix lowerBoundary upperBoundary)
open _root_.IntvalpyKernel.HMatrix (intervalComparison intervalComparantEntry)
open _root_.IntvalpyKernel.IntervalNormCore
  (mag mag_nonneg sumInterval mag_sumInterval_le)
open _root_.IntvalpyKernel.ZyuzinFormal
  (minMag minMag_pos mag_inv_mul_minMag)
open _root_.IntvalpyKernel.KaucherSubdistributivity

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

def magVector {n : Nat} (vector : Fin n → Interval) : Vector n :=
  fun index => mag (vector index)

/-- Interval Gauss algorithm, recursively along the leading `1 x 1` block. -/
noncomputable def iga : (n : Nat) → (Fin (n + 1) → Fin (n + 1) → Interval) →
    (Fin (n + 1) → Interval) → (Fin (n + 1) → Interval)
  | 0, A, b => fun _ => irMul (b 0) (reciprocal (A 0 0))
  | n + 1, A, b =>
      let b' : Fin (n + 1) → Interval := fun i =>
        sub (b i.succ) (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0))
      let x' := iga n (intervalSchur A) b'
      let x0 := irMul (sub (b 0) (sumInterval Finset.univ
        (fun j : Fin (n + 1) => irMul (A 0 j.succ) (x' j)))) (reciprocal (A 0 0))
      fun i => Fin.cases x0 x' i

/-- Right-hand side of the reduced system after one elimination step. -/
def igaTail {n : Nat} (A : Fin (n + 2) → Fin (n + 2) → Interval)
    (b : Fin (n + 2) → Interval) : Fin (n + 1) → Interval :=
  fun i => sub (b i.succ) (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0))

/-- Recursive solution of the reduced system. -/
noncomputable def igaRest {n : Nat} (A : Fin (n + 2) → Fin (n + 2) → Interval)
    (b : Fin (n + 2) → Interval) : Fin (n + 1) → Interval :=
  iga n (intervalSchur A) (igaTail A b)

/-- Back-substituted first component. -/
noncomputable def igaHead {n : Nat} (A : Fin (n + 2) → Fin (n + 2) → Interval)
    (b : Fin (n + 2) → Interval) : Interval :=
  irMul (sub (b 0) (sumInterval Finset.univ
    (fun j : Fin (n + 1) => irMul (A 0 j.succ) (igaRest A b j))))
    (reciprocal (A 0 0))

lemma iga_succ_zero {n : Nat} (A : Fin (n + 2) → Fin (n + 2) → Interval)
    (b : Fin (n + 2) → Interval) :
    iga (n + 1) A b 0 = igaHead A b := rfl

lemma iga_succ_succ {n : Nat} (A : Fin (n + 2) → Fin (n + 2) → Interval)
    (b : Fin (n + 2) → Interval) (i : Fin (n + 1)) :
    iga (n + 1) A b i.succ = igaRest A b i := rfl





lemma intervalComparantEntry_eq_minMag_of_pos {interval : Interval}
    (positive : 0 < intervalComparantEntry interval) :
    intervalComparantEntry interval = minMag interval := by
  have not_contains : ¬ (interval.lower ≤ 0 ∧ 0 ≤ interval.upper) := by
    intro contains
    unfold intervalComparantEntry at positive
    rw [if_pos contains] at positive
    exact absurd positive (lt_irrefl 0)
  unfold intervalComparantEntry minMag
  rw [if_neg not_contains]

lemma mag_reciprocal_of_minMag_pos (interval : Interval) (h : 0 < minMag interval) :
    mag (reciprocal interval) = 1 / minMag interval := by
  have lowerPos : 0 < |interval.lower| := lt_of_lt_of_le h (min_le_left _ _)
  have upperPos : 0 < |interval.upper| := lt_of_lt_of_le h (min_le_right _ _)
  show max |1 / interval.upper| |1 / interval.lower| =
    1 / min |interval.lower| |interval.upper|
  rw [abs_div, abs_div, abs_one]
  rcases le_total |interval.lower| |interval.upper| with order | order
  · rw [min_eq_left order, max_eq_right (one_div_le_one_div_of_le lowerPos order)]
  · rw [min_eq_right order, max_eq_left (one_div_le_one_div_of_le upperPos order)]

theorem iga_mag_le_zero {A : Fin 1 → Fin 1 → Interval} {b : Fin 1 → Interval}
    {Minv : Matrix 1} (criterion : IsMMatrix (intervalComparison A))
    (right_inverse : matMul (intervalComparison A) Minv = one)
    (nonnegative : ∀ i j, 0 ≤ Minv i j) :
    ∀ k : Fin 1, mag (iga 0 A b k) ≤ matVec Minv (magVector b) k := by
  intro k
  have hk : k = 0 := Fin.ext (by omega)
  subst hk
  have positive : 0 < intervalComparantEntry (A 0 0) := by
    have := matrix_pivot_positive criterion
    rwa [intervalComparison_diagonal A 0] at this
  have hmin : 0 < minMag (A 0 0) := by
    rw [← intervalComparantEntry_eq_minMag_of_pos positive]
    exact positive
  have hcomparant : intervalComparison A 0 0 = minMag (A 0 0) := by
    rw [intervalComparison_diagonal A 0]
    exact intervalComparantEntry_eq_minMag_of_pos positive
  have hentry : intervalComparison A 0 0 * Minv 0 0 = 1 := by
    have h := congrFun (congrFun right_inverse 0) 0
    rw [matMul] at h
    simp only [Fin.sum_univ_one] at h
    simpa [one] using h
  have hinverse : Minv 0 0 = 1 / minMag (A 0 0) := by
    rw [hcomparant] at hentry
    field_simp [ne_of_gt hmin]
    linarith
  have hleft : mag (iga 0 A b 0) ≤ mag (b 0) * (1 / minMag (A 0 0)) := by
    change mag (irMul (b 0) (reciprocal (A 0 0))) ≤ _
    calc mag (irMul (b 0) (reciprocal (A 0 0)))
        ≤ mag (b 0) * mag (reciprocal (A 0 0)) := IntervalNormCore.mag_irMul_le
      _ = mag (b 0) * (1 / minMag (A 0 0)) := by
          rw [mag_reciprocal_of_minMag_pos _ hmin]
  have hright : matVec Minv (magVector b) 0 = Minv 0 0 * mag (b 0) := by
    rw [matVec]
    simp only [Fin.sum_univ_one, magVector]
  rw [hright, hinverse]
  linarith [hleft, mag_nonneg (b 0), hmin]





lemma matVec_le_matVec {n : Nat} {matrix : Matrix n} {inner outer : Vector n}
    (nonnegative : ∀ row column, 0 ≤ matrix row column)
    (entrywise : ∀ index, inner index ≤ outer index) :
    ∀ index, matVec matrix inner index ≤ matVec matrix outer index := by
  intro index
  show (∑ other, matrix index other * inner other) ≤
    ∑ other, matrix index other * outer other
  exact Finset.sum_le_sum (fun other _ =>
    mul_le_mul_of_nonneg_left (entrywise other) (nonnegative index other))

theorem iga_mag_le : ∀ (n : Nat) (A : Fin (n + 1) → Fin (n + 1) → Interval)
    (b : Fin (n + 1) → Interval) (Minv : Matrix (n + 1)),
    (∀ row column, (A row column).IsProper) →
    IsMMatrix (intervalComparison A) →
    matMul (intervalComparison A) Minv = one →
    matMul Minv (intervalComparison A) = one →
    (∀ i j, 0 ≤ Minv i j) →
    ∀ k, mag (iga n A b k) ≤ matVec Minv (magVector b) k := by
  intro n
  induction n with
  | zero =>
      intro A b Minv proper criterion right_inverse left_inverse nonnegative
      exact iga_mag_le_zero criterion right_inverse nonnegative
  | succ n ih =>
      intro A b Minv proper criterion right_inverse left_inverse nonnegative k
      have pivot : avoidsZero (A 0 0) := hMatrix_pivot_avoidsZero A proper criterion
      have hmin : 0 < minMag (A 0 0) := minMag_pos pivot
      let G : Matrix (n + 2) := intervalComparison A
      let S : Fin (n + 1) → Fin (n + 1) → Interval := intervalSchur A
      let b' : Fin (n + 1) → Interval := igaTail A b
      let x' : Fin (n + 1) → Interval := igaRest A b
      let y : Vector (n + 2) := matVec Minv (magVector b)
      let y' : Vector (n + 1) := fun i => y i.succ
      let M : Matrix (n + 1) := pointSchur G
      let rhs : Vector (n + 1) := fun i =>
        mag (b i.succ) + mag (A i.succ 0) * (1 / minMag (A 0 0)) * mag (b 0)
      have G_zero_zero : G 0 0 = minMag (A 0 0) := by
        show intervalComparison A 0 0 = minMag (A 0 0)
        rw [intervalComparison_diagonal A 0]
        exact intervalComparantEntry_eq_minMag pivot
      have G_zero_tail : ∀ j : Fin (n + 1), G 0 j.succ = -mag (A 0 j.succ) := by
        intro j
        show intervalComparison A 0 j.succ = -mag (A 0 j.succ)
        exact intervalComparison_offDiagonal A (Ne.symm (Fin.succ_ne_zero j))
      have G_tail_zero : ∀ i : Fin (n + 1), G i.succ 0 = -mag (A i.succ 0) := by
        intro i
        show intervalComparison A i.succ 0 = -mag (A i.succ 0)
        exact intervalComparison_offDiagonal A (Fin.succ_ne_zero i)
      have equation : matVec G y = magVector b := by
        show matVec (intervalComparison A) (matVec Minv (magVector b)) = magVector b
        rw [← Inverse.matVec_matMul, right_inverse, Inverse.matVec_one]
      have row_zero : G 0 0 * y 0 +
          ∑ j : Fin (n + 1), G 0 j.succ * y j.succ = magVector b 0 := by
        have := congrFun equation 0
        rw [matVec, Fin.sum_univ_succ] at this
        exact this
      have row_tail : ∀ i : Fin (n + 1), G i.succ 0 * y 0 +
          ∑ j : Fin (n + 1), G i.succ j.succ * y j.succ = magVector b i.succ := by
        intro i
        have := congrFun equation i.succ
        rw [matVec, Fin.sum_univ_succ] at this
        exact this
      have sum_zero : (∑ j : Fin (n + 1), mag (A 0 j.succ) * y' j) =
          minMag (A 0 0) * y 0 - mag (b 0) := by
        have h := row_zero
        rw [show magVector b 0 = mag (b 0) from rfl] at h
        rw [show (∑ j : Fin (n + 1), G 0 j.succ * y j.succ) =
            ∑ j : Fin (n + 1), -mag (A 0 j.succ) * y' j from by
          apply Finset.sum_congr rfl
          intro j _
          rw [G_zero_tail]] at h
        rw [show (∑ j : Fin (n + 1), -mag (A 0 j.succ) * y' j) =
            -(∑ j : Fin (n + 1), mag (A 0 j.succ) * y' j) from by
          rw [← Finset.sum_neg_distrib]
          apply Finset.sum_congr rfl
          intro j _
          ring] at h
        rw [G_zero_zero] at h
        linarith
      have M_y : ∀ i, matVec M y' i = rhs i := by
        intro i
        have expand : matVec M y' i =
            (∑ j, G i.succ j.succ * y' j) - mag (A i.succ 0) *
              (1 / minMag (A 0 0)) * (∑ j, mag (A 0 j.succ) * y' j) := by
          show (∑ j, pointSchur G i j * y' j) = _
          have term : ∀ j, pointSchur G i j * y' j =
              G i.succ j.succ * y' j -
                (G i.succ 0 * (G 0 0)⁻¹) * (G 0 j.succ * y' j) := by
            intro j
            simp only [pointSchur]
            ring
          rw [Finset.sum_congr rfl (fun j _ => term j), Finset.sum_sub_distrib,
            Finset.mul_sum]
          congr 1
          apply Finset.sum_congr rfl
          intro j _
          rw [G_tail_zero, G_zero_tail, G_zero_zero, one_div]
          ring
        have tail_row := row_tail i
        rw [show magVector b i.succ = mag (b i.succ) from rfl, G_tail_zero] at tail_row
        have combined : (∑ j, G i.succ j.succ * y' j) =
            mag (b i.succ) + mag (A i.succ 0) * y 0 := by
          have : (∑ j : Fin (n + 1), G i.succ j.succ * y' j) =
              mag (b i.succ) - -mag (A i.succ 0) * y 0 := by linarith
          rw [this]
          ring
        rw [expand, combined]
        have hmin_ne : minMag (A 0 0) ≠ 0 := ne_of_gt hmin
        have factor : mag (A i.succ 0) * (1 / minMag (A 0 0)) *
            (minMag (A 0 0) * y 0 - mag (b 0)) =
            mag (A i.succ 0) * y 0 -
              mag (A i.succ 0) * (1 / minMag (A 0 0)) * mag (b 0) := by
          field_simp [hmin_ne]
        rw [sum_zero]
        show mag (b i.succ) + mag (A i.succ 0) * y 0 -
            mag (A i.succ 0) * (1 / minMag (A 0 0)) *
              (minMag (A 0 0) * y 0 - mag (b 0)) = rhs i
        rw [factor]
        show mag (b i.succ) + mag (A i.succ 0) * y 0 -
            (mag (A i.succ 0) * y 0 -
              mag (A i.succ 0) * (1 / minMag (A 0 0)) * mag (b 0)) =
          mag (b i.succ) + mag (A i.succ 0) * (1 / minMag (A 0 0)) * mag (b 0)
        ring
      have y_nonneg : ∀ index, 0 ≤ y index := by
        intro index
        show 0 ≤ ∑ other, Minv index other * magVector b other
        exact Finset.sum_nonneg (fun other _ =>
          mul_nonneg (nonnegative index other) (mag_nonneg _))
      have y'_nonneg : ∀ index, 0 ≤ y' index := fun index => y_nonneg index.succ
      have bprime_mag_le : ∀ i, magVector b' i ≤ rhs i := by
        intro i
        show mag (sub (b i.succ) (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0))) ≤
          mag (b i.succ) + mag (A i.succ 0) * (1 / minMag (A 0 0)) * mag (b 0)
        have product : mag (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0)) ≤
            mag (A i.succ 0) * (1 / minMag (A 0 0)) * mag (b 0) := by
          calc mag (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0))
              ≤ mag (irMul (A i.succ 0) (reciprocal (A 0 0))) * mag (b 0) :=
                IntervalNormCore.mag_irMul_le
            _ ≤ (mag (A i.succ 0) * mag (reciprocal (A 0 0))) * mag (b 0) :=
                mul_le_mul_of_nonneg_right IntervalNormCore.mag_irMul_le (mag_nonneg _)
            _ = mag (A i.succ 0) * (1 / minMag (A 0 0)) * mag (b 0) := by
                rw [mag_reciprocal_of_minMag_pos _ hmin]
        have subtraction := mag_sub_le (b i.succ)
          (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0))
        linarith
      have irMul_proper : ∀ left right : Interval, (irMul left right).IsProper := by
        intro left right
        show standardLower left right ≤ standardUpper left right
        unfold standardLower standardUpper
        exact le_trans (le_trans (min_le_left _ _) (min_le_left _ _))
          (le_trans (le_max_left _ _) (le_max_left _ _))
      have sub_proper : ∀ {left right : Interval}, left.IsProper → right.IsProper →
          (sub left right).IsProper := by
        intro left right left_proper right_proper
        show left.lower - right.upper ≤ left.upper - right.lower
        have h1 : left.lower ≤ left.upper := left_proper
        have h2 : right.lower ≤ right.upper := right_proper
        linarith
      have proper_S : ∀ row column, (S row column).IsProper := by
        intro row column
        exact sub_proper (proper row.succ column.succ) (irMul_proper _ _)
      have S_criterion : IsMMatrix (intervalComparison S) :=
        isMMatrix_intervalSchur A proper criterion
      obtain ⟨MinvS, MinvS_right, MinvS_left, MinvS_nonneg⟩ :=
        S_criterion.nonsingular_inverse_nonnegative
      have tail_estimate : ∀ i, mag (x' i) ≤ matVec MinvS (magVector b') i := by
        intro i
        exact ih S b' MinvS proper_S S_criterion
          MinvS_right MinvS_left MinvS_nonneg i
      let z' : Vector (n + 1) := matVec MinvS (magVector b')
      have z'_nonneg : ∀ i, 0 ≤ z' i := by
        intro i
        show 0 ≤ ∑ j, MinvS i j * magVector b' j
        exact Finset.sum_nonneg (fun j _ =>
          mul_nonneg (MinvS_nonneg i j) (mag_nonneg _))
      have M_criterion : IsMMatrix M := mMatrix_schur criterion
      have M_MinvS_le_one : ∀ i j, matMul M MinvS i j ≤ one i j := by
        intro i j
        have h := MMatrix.matMul_le_matMul_right (inner := M)
          (outer := intervalComparison S) MinvS
          (fun r c => intervalComparison_intervalSchur_ge A proper pivot r c)
          MinvS_nonneg
        have := h i j
        rwa [show matMul (intervalComparison S) MinvS = one from MinvS_right] at this
      have M_z_le : ∀ i, matVec M z' i ≤ magVector b' i := by
        intro i
        have expand : matVec M z' = matVec (matMul M MinvS) (magVector b') := by
          show matVec M (matVec MinvS (magVector b')) = _
          rw [Inverse.matVec_matMul]
        rw [expand]
        calc matVec (matMul M MinvS) (magVector b') i
            ≤ matVec one (magVector b') i :=
              MMatrix.matVec_monotone M_MinvS_le_one (fun j => mag_nonneg _) i
          _ = magVector b' i := by rw [Inverse.matVec_one]
      obtain ⟨MInv, MInv_right, MInv_left, MInv_nonneg⟩ :=
        M_criterion.nonsingular_inverse_nonnegative
      have z_le_y : ∀ i, z' i ≤ y' i := by
        intro i
        have recover : z' = matVec MInv (matVec M z') := by
          rw [← Inverse.matVec_matMul, MInv_left, Inverse.matVec_one]
        rw [recover]
        calc matVec MInv (matVec M z') i ≤ matVec MInv (magVector b') i :=
              matVec_le_matVec MInv_nonneg M_z_le i
          _ ≤ matVec MInv rhs i := matVec_le_matVec MInv_nonneg bprime_mag_le i
          _ = matVec MInv (matVec M y') i := by rw [funext M_y]
          _ = y' i := by rw [← Inverse.matVec_matMul, MInv_left, Inverse.matVec_one]
      have head_bound : mag (igaHead A b) ≤ y 0 := by
        have sum_bound : mag (sumInterval Finset.univ
            (fun j : Fin (n + 1) => irMul (A 0 j.succ) (x' j))) ≤
            ∑ j : Fin (n + 1), mag (A 0 j.succ) * z' j := by
          calc mag (sumInterval Finset.univ
                (fun j : Fin (n + 1) => irMul (A 0 j.succ) (x' j)))
              ≤ ∑ j : Fin (n + 1), mag (irMul (A 0 j.succ) (x' j)) :=
                mag_sumInterval_le _ _
            _ ≤ ∑ j : Fin (n + 1), mag (A 0 j.succ) * z' j :=
                Finset.sum_le_sum (fun j _ =>
                  le_trans IntervalNormCore.mag_irMul_le
                    (mul_le_mul_of_nonneg_left (tail_estimate j) (mag_nonneg _)))
        have step_one : mag (igaHead A b) ≤
            (mag (b 0) + ∑ j : Fin (n + 1), mag (A 0 j.succ) * z' j) *
              (1 / minMag (A 0 0)) := by
          show mag (irMul (sub (b 0) (sumInterval Finset.univ
              (fun j : Fin (n + 1) => irMul (A 0 j.succ) (x' j))))
              (reciprocal (A 0 0))) ≤ _
          calc mag (irMul (sub (b 0) (sumInterval Finset.univ
                  (fun j : Fin (n + 1) => irMul (A 0 j.succ) (x' j))))
                  (reciprocal (A 0 0)))
                ≤ mag (sub (b 0) (sumInterval Finset.univ
                    (fun j : Fin (n + 1) => irMul (A 0 j.succ) (x' j)))) *
                    mag (reciprocal (A 0 0)) := IntervalNormCore.mag_irMul_le
            _ ≤ (mag (b 0) + ∑ j : Fin (n + 1), mag (A 0 j.succ) * z' j) *
                  (1 / minMag (A 0 0)) := by
                have subtraction := mag_sub_le (b 0) (sumInterval Finset.univ
                  (fun j : Fin (n + 1) => irMul (A 0 j.succ) (x' j)))
                have reciprocal_bound := mag_reciprocal_of_minMag_pos (A 0 0) hmin
                have sum_nonneg : 0 ≤ ∑ j : Fin (n + 1), mag (A 0 j.succ) * z' j :=
                  Finset.sum_nonneg (fun j _ => mul_nonneg (mag_nonneg _) (z'_nonneg j))
                have factor_nonneg : 0 ≤ 1 / minMag (A 0 0) := by positivity
                exact mul_le_mul (le_trans subtraction (by linarith [sum_bound]))
                  (le_of_eq reciprocal_bound) (mag_nonneg _)
                  (by linarith [mag_nonneg (b 0), sum_nonneg])
        have step_two : (mag (b 0) + ∑ j : Fin (n + 1), mag (A 0 j.succ) * z' j) ≤
            mag (b 0) + ∑ j : Fin (n + 1), mag (A 0 j.succ) * y' j := by
          have : ∑ j : Fin (n + 1), mag (A 0 j.succ) * z' j ≤
              ∑ j : Fin (n + 1), mag (A 0 j.succ) * y' j :=
            Finset.sum_le_sum (fun j _ =>
              mul_le_mul_of_nonneg_left (z_le_y j) (mag_nonneg _))
          linarith
        have head_value : y 0 =
            (mag (b 0) + ∑ j : Fin (n + 1), mag (A 0 j.succ) * y' j) *
              (1 / minMag (A 0 0)) := by
          have h := sum_zero
          have hmin_ne : minMag (A 0 0) ≠ 0 := ne_of_gt hmin
          field_simp [hmin_ne]
          linarith
        have step_two' : (mag (b 0) + ∑ j : Fin (n + 1), mag (A 0 j.succ) * z' j) *
            (1 / minMag (A 0 0)) ≤
            (mag (b 0) + ∑ j : Fin (n + 1), mag (A 0 j.succ) * y' j) *
              (1 / minMag (A 0 0)) :=
          mul_le_mul_of_nonneg_right step_two (by positivity)
        linarith [step_one, step_two', head_value]
      have tail_bound : ∀ i, mag (x' i) ≤ y' i := by
        intro i
        exact le_trans (tail_estimate i) (z_le_y i)
      refine Fin.cases ?_ ?_ k
      · rw [iga_succ_zero]
        exact head_bound
      · intro i
        rw [iga_succ_succ]
        exact tail_bound i



/-- The Schur complement of a solved block system solves the reduced system. -/
theorem pointSchur_mulVec_tail {n : Nat} (matrix : Matrix (n + 1))
    (rhs rhsInverse : Vector (n + 1)) (pivot : matrix 0 0 ≠ 0)
    (solved : matVec matrix rhsInverse = rhs) :
    ∀ i, matVec (pointSchur matrix) (fun j => rhsInverse j.succ) i =
      rhs i.succ - matrix i.succ 0 * (matrix 0 0)⁻¹ * rhs 0 := by
  intro i
  have tail := congrFun solved i.succ
  have head := congrFun solved 0
  rw [matVec, Fin.sum_univ_succ] at tail
  rw [matVec, Fin.sum_univ_succ] at head
  have tail_sum : (∑ j : Fin n, matrix i.succ j.succ * rhsInverse j.succ) =
      rhs i.succ - matrix i.succ 0 * rhsInverse 0 := by
    linarith
  have head_sum : (∑ j : Fin n, matrix 0 j.succ * rhsInverse j.succ) =
      rhs 0 - matrix 0 0 * rhsInverse 0 := by
    linarith
  have expand : matVec (pointSchur matrix) (fun j => rhsInverse j.succ) i =
      (∑ j : Fin n, matrix i.succ j.succ * rhsInverse j.succ) -
        matrix i.succ 0 * (matrix 0 0)⁻¹ *
          (∑ j : Fin n, matrix 0 j.succ * rhsInverse j.succ) := by
    show (∑ j : Fin n, (matrix i.succ j.succ - matrix i.succ 0 *
      (matrix 0 0)⁻¹ * matrix 0 j.succ) * rhsInverse j.succ) = _
    simp only [sub_mul, Finset.sum_sub_distrib]
    congr 1
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro j _
    ring
  rw [expand, tail_sum, head_sum]
  have cancel : (matrix 0 0)⁻¹ * matrix 0 0 = 1 := inv_mul_cancel₀ pivot
  have assemble : matrix i.succ 0 * (matrix 0 0)⁻¹ *
      (rhs 0 - matrix 0 0 * rhsInverse 0) =
      matrix i.succ 0 * (matrix 0 0)⁻¹ * rhs 0 -
        matrix i.succ 0 * rhsInverse 0 := by
    rw [mul_sub]
    rw [show matrix i.succ 0 * (matrix 0 0)⁻¹ * (matrix 0 0 * rhsInverse 0) =
        matrix i.succ 0 * rhsInverse 0 by
      rw [← mul_assoc (matrix i.succ 0 * (matrix 0 0)⁻¹),
        mul_assoc (matrix i.succ 0) (matrix 0 0)⁻¹, cancel, mul_one]]
  rw [assemble]
  ring

/-- Back substitution: a solution of the reduced system extends to a solution
of the full block system. -/
theorem mulVec_of_pointSchur {n : Nat} (matrix : Matrix (n + 1))
    (rhs : Vector (n + 1)) (tail : Vector n) (pivot : matrix 0 0 ≠ 0)
    (tail_solved : matVec (pointSchur matrix) tail =
      fun j => rhs j.succ - matrix j.succ 0 * (matrix 0 0)⁻¹ * rhs 0) :
    matVec matrix
      (Fin.cons ((matrix 0 0)⁻¹ *
        (rhs 0 - ∑ j : Fin n, matrix 0 j.succ * tail j)) tail) = rhs := by
  funext k
  refine Fin.cases ?_ ?_ k
  · rw [matVec, Fin.sum_univ_succ]
    show matrix 0 0 * ((matrix 0 0)⁻¹ *
        (rhs 0 - ∑ j : Fin n, matrix 0 j.succ * tail j)) +
        ∑ j : Fin n, matrix 0 j.succ * tail j = rhs 0
    have cancel : matrix 0 0 * (matrix 0 0)⁻¹ = 1 := mul_inv_cancel₀ pivot
    rw [← mul_assoc, cancel, one_mul]
    ring
  · intro i
    rw [matVec, Fin.sum_univ_succ]
    simp only [Fin.cons_zero, Fin.cons_succ]
    have tail_entry := congrFun tail_solved i
    rw [matVec] at tail_entry
    have expand : (∑ j : Fin n, matrix i.succ j.succ * tail j) =
        (∑ j : Fin n, pointSchur matrix i j * tail j) +
          matrix i.succ 0 * (matrix 0 0)⁻¹ *
            (∑ j : Fin n, matrix 0 j.succ * tail j) := by
      rw [Finset.mul_sum, ← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl
      intro j _
      show matrix i.succ j.succ * tail j =
        (matrix i.succ j.succ - matrix i.succ 0 * (matrix 0 0)⁻¹ *
          matrix 0 j.succ) * tail j +
          matrix i.succ 0 * (matrix 0 0)⁻¹ * (matrix 0 j.succ * tail j)
      ring
    rw [expand, tail_entry]
    have cancel : (matrix 0 0)⁻¹ * matrix 0 0 = 1 := inv_mul_cancel₀ pivot
    have assemble : matrix i.succ 0 * ((matrix 0 0)⁻¹ *
        (rhs 0 - ∑ j : Fin n, matrix 0 j.succ * tail j)) =
        matrix i.succ 0 * (matrix 0 0)⁻¹ * rhs 0 -
          matrix i.succ 0 * (matrix 0 0)⁻¹ *
            (∑ j : Fin n, matrix 0 j.succ * tail j) := by
      rw [mul_sub, mul_assoc]
      ring
    rw [assemble]
    ring

lemma irMul_eq_krMul {x y : Interval} (hx : x.IsProper) (hy : y.IsProper) :
    irMul x y = krMul x y := by
  apply Interval.ext
  · show standardLower x y = (krMul x y).lower
    rw [krMul_lower_eq_standardLower hx hy]
  · show standardUpper x y = (krMul x y).upper
    rw [krMul_upper_eq_standardUpper hx hy]

lemma reciprocal_proper {a : Interval} (ha : a.IsProper) (haz : avoidsZero a) :
    (reciprocal a).IsProper := by
  show 1 / a.upper ≤ 1 / a.lower
  rcases haz with ⟨hl, hu⟩ | ⟨hl, hu⟩
  · exact one_div_le_one_div_of_le hl ha
  · have hproper : a.lower ≤ a.upper := ha
    have step : 1 / -a.lower ≤ 1 / -a.upper :=
      one_div_le_one_div_of_le (by linarith) (by linarith)
    rw [one_div_neg_eq_neg_one_div, one_div_neg_eq_neg_one_div] at step
    linarith

lemma reciprocal_member {a : Interval} (ha : a.IsProper) (haz : avoidsZero a)
    {a' : ℚ} (hmem : a.lower ≤ a' ∧ a' ≤ a.upper) :
    (reciprocal a).lower ≤ 1 / a' ∧ 1 / a' ≤ (reciprocal a).upper := by
  show 1 / a.upper ≤ 1 / a' ∧ 1 / a' ≤ 1 / a.lower
  rcases haz with ⟨hl, hu⟩ | ⟨hl, hu⟩
  · have ha' : 0 < a' := lt_of_lt_of_le hl hmem.1
    exact ⟨one_div_le_one_div_of_le ha' hmem.2, one_div_le_one_div_of_le hl hmem.1⟩
  · have ha' : a' < 0 := lt_of_le_of_lt hmem.2 hu
    constructor
    · have step : 1 / -a' ≤ 1 / -a.upper :=
        one_div_le_one_div_of_le (by linarith) (by linarith [hmem.2])
      rw [one_div_neg_eq_neg_one_div, one_div_neg_eq_neg_one_div] at step
      linarith
    · have step : 1 / -a.lower ≤ 1 / -a' :=
        one_div_le_one_div_of_le (by linarith) (by linarith [hmem.1])
      rw [one_div_neg_eq_neg_one_div, one_div_neg_eq_neg_one_div] at step
      linarith

/-- 1x1 case of the Barth-Nuding-Beck optimality: the interval Gauss result is
the exact hull of the quotients `t / a'`. -/
theorem iga_optimal_one (a b : Interval) (ha : a.IsProper) (hb : b.IsProper)
    (haz : avoidsZero a) :
    (∀ t : ℚ, b.lower ≤ t → t ≤ b.upper →
      ∀ a' : ℚ, a.lower ≤ a' → a' ≤ a.upper →
        (iga 0 (fun _ _ => a) (fun _ => b) 0).lower ≤ t / a' ∧
          t / a' ≤ (iga 0 (fun _ _ => a) (fun _ => b) 0).upper) ∧
    (∀ box : Interval, box.IsProper →
      (∀ t : ℚ, b.lower ≤ t → t ≤ b.upper →
        ∀ a' : ℚ, a.lower ≤ a' → a' ≤ a.upper →
          box.lower ≤ t / a' ∧ t / a' ≤ box.upper) →
      box.lower ≤ (iga 0 (fun _ _ => a) (fun _ => b) 0).lower ∧
        (iga 0 (fun _ _ => a) (fun _ => b) 0).upper ≤ box.upper) := by
  have hrecip : (reciprocal a).IsProper := reciprocal_proper ha haz
  have result_eq : iga 0 (fun _ _ : Fin 1 => a) (fun _ => b) 0 =
      irMul b (reciprocal a) := rfl
  constructor
  · intro t htl htu a' ha'l ha'u
    have member := krMul_member hb hrecip ⟨htl, htu⟩
      (reciprocal_member ha haz ⟨ha'l, ha'u⟩)
    rw [result_eq, irMul_eq_krMul hb hrecip]
    constructor
    · rw [div_eq_mul_one_div]
      exact member.1
    · rw [div_eq_mul_one_div]
      exact member.2
  · intro box hbox hcontains
    have corner_lower : ∀ t a' : ℚ, b.lower ≤ t → t ≤ b.upper →
        a.lower ≤ a' → a' ≤ a.upper → box.lower ≤ t * (1 / a') := by
      intro t a' htl htu ha'l ha'u
      have := (hcontains t htl htu a' ha'l ha'u).1
      rwa [div_eq_mul_one_div] at this
    have corner_upper : ∀ t a' : ℚ, b.lower ≤ t → t ≤ b.upper →
        a.lower ≤ a' → a' ≤ a.upper → t * (1 / a') ≤ box.upper := by
      intro t a' htl htu ha'l ha'u
      have := (hcontains t htl htu a' ha'l ha'u).2
      rwa [div_eq_mul_one_div] at this
    have lower_bound : box.lower ≤ (irMul b (reciprocal a)).lower := by
      show box.lower ≤ standardLower b (reciprocal a)
      unfold standardLower
      apply le_min
      · apply le_min
        · exact corner_lower b.lower a.upper le_rfl hb ha le_rfl
        · exact corner_lower b.lower a.lower le_rfl hb le_rfl ha
      · apply le_min
        · exact corner_lower b.upper a.upper hb le_rfl ha le_rfl
        · exact corner_lower b.upper a.lower hb le_rfl le_rfl ha
    have upper_bound : (irMul b (reciprocal a)).upper ≤ box.upper := by
      show standardUpper b (reciprocal a) ≤ box.upper
      unfold standardUpper
      apply max_le
      · apply max_le
        · exact corner_upper b.lower a.upper le_rfl hb ha le_rfl
        · exact corner_upper b.lower a.lower le_rfl hb le_rfl ha
      · apply max_le
        · exact corner_upper b.upper a.upper hb le_rfl ha le_rfl
        · exact corner_upper b.upper a.lower hb le_rfl le_rfl ha
    rw [result_eq]
    exact ⟨lower_bound, upper_bound⟩



lemma irMul_proper_le (left right : Interval) : (irMul left right).IsProper := by
  show standardLower left right ≤ standardUpper left right
  unfold standardLower standardUpper
  exact le_trans (le_trans (min_le_left _ _) (min_le_left _ _))
    (le_trans (le_max_left _ _) (le_max_left _ _))

lemma krMul_proper_le {left right : Interval} (hleft : left.IsProper)
    (hright : right.IsProper) : (krMul left right).IsProper := by
  rw [← irMul_eq_krMul hleft hright]
  exact irMul_proper_le left right

/-- Lower boundary of the interval Schur complement is the point Schur
complement of the lower boundary. -/
theorem lowerBoundary_intervalSchur {n : Nat}
    (A : Fin (n + 1) → Fin (n + 1) → Interval)
    (proper : ∀ i j, (A i j).IsProper)
    (lower_criterion : IsMMatrix (lowerBoundary A))
    (z_matrix : ∀ i j, i ≠ j → (A i j).upper ≤ 0) :
    ∀ i j, lowerBoundary (intervalSchur A) i j =
      pointSchur (lowerBoundary A) i j := by
  intro i j
  have alpha_pos : 0 < (A 0 0).lower := matrix_pivot_positive lower_criterion
  have alpha_upper_pos : 0 < (A 0 0).upper := lt_of_lt_of_le alpha_pos (proper 0 0)
  have alpha_proper : (A 0 0).IsProper := proper 0 0
  have hrecip : (reciprocal (A 0 0)).IsProper :=
    reciprocal_proper alpha_proper (Or.inl ⟨alpha_pos, alpha_upper_pos⟩)
  have p_upper : (A i.succ 0).upper ≤ 0 :=
    z_matrix i.succ 0 (Fin.succ_ne_zero i)
  have p_lower : (A i.succ 0).lower ≤ 0 := le_trans (proper i.succ 0) p_upper
  have p_proper : (A i.succ 0).IsProper := proper i.succ 0
  have q_upper : (A 0 j.succ).upper ≤ 0 :=
    z_matrix 0 j.succ (Ne.symm (Fin.succ_ne_zero j))
  have q_lower : (A 0 j.succ).lower ≤ 0 := le_trans (proper 0 j.succ) q_upper
  have q_proper : (A 0 j.succ).IsProper := proper 0 j.succ
  have product_eq : irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (A 0 j.succ) =
      krMul (krMul (A i.succ 0) (reciprocal (A 0 0))) (A 0 j.succ) := by
    rw [irMul_eq_krMul p_proper hrecip]
    exact irMul_eq_krMul (krMul_proper_le p_proper hrecip) q_proper
  have inner_lower : (krMul (A i.succ 0) (reciprocal (A 0 0))).lower =
      (A i.succ 0).lower / (A 0 0).lower := by
    rw [krMul_lower_of_nonpos p_proper p_upper]
    change max ((A i.succ 0).upper * (1 / (A 0 0).lower)) 0 -
      max (-(A i.succ 0).lower * (1 / (A 0 0).lower)) 0 =
      (A i.succ 0).lower / (A 0 0).lower
    rw [max_eq_right (mul_nonpos_of_nonpos_of_nonneg p_upper (by positivity)),
      max_eq_left (mul_nonneg (by linarith) (by positivity))]
    ring
  have inner_upper : (krMul (A i.succ 0) (reciprocal (A 0 0))).upper =
      (A i.succ 0).upper / (A 0 0).upper := by
    rw [krMul_upper_of_nonpos p_proper p_upper]
    change max ((A i.succ 0).lower * (1 / (A 0 0).upper)) 0 -
      max (-(A i.succ 0).upper * (1 / (A 0 0).upper)) 0 =
      (A i.succ 0).upper / (A 0 0).upper
    rw [max_eq_right (mul_nonpos_of_nonpos_of_nonneg p_lower (by positivity)),
      max_eq_left (mul_nonneg (by linarith) (by positivity))]
    ring
  have inner_upper_nonpos : (krMul (A i.succ 0) (reciprocal (A 0 0))).upper ≤ 0 := by
    rw [inner_upper]
    exact div_nonpos_of_nonpos_of_nonneg p_upper (le_of_lt alpha_upper_pos)
  have product_upper : (krMul (krMul (A i.succ 0) (reciprocal (A 0 0)))
      (A 0 j.succ)).upper =
      ((A i.succ 0).lower / (A 0 0).lower) * (A 0 j.succ).lower := by
    rw [krMul_upper_of_nonpos (krMul_proper_le p_proper hrecip) inner_upper_nonpos]
    change max ((krMul (A i.succ 0) (reciprocal (A 0 0))).lower * (A 0 j.succ).lower) 0 -
        max (-(krMul (A i.succ 0) (reciprocal (A 0 0))).upper * (A 0 j.succ).lower) 0 = _
    rw [inner_lower, inner_upper]
    rw [max_eq_left (mul_nonneg_of_nonpos_of_nonpos
          (div_nonpos_of_nonpos_of_nonneg p_lower (le_of_lt alpha_pos)) q_lower),
      max_eq_right (mul_nonpos_of_nonneg_of_nonpos (by
          have := div_nonpos_of_nonpos_of_nonneg p_upper (le_of_lt alpha_upper_pos)
          linarith) q_lower)]
    ring
  show (sub (A i.succ j.succ) (irMul (irMul (A i.succ 0) (reciprocal (A 0 0)))
    (A 0 j.succ))).lower = _
  rw [show (sub (A i.succ j.succ) (irMul (irMul (A i.succ 0) (reciprocal (A 0 0)))
      (A 0 j.succ))).lower =
      (A i.succ j.succ).lower -
        (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (A 0 j.succ)).upper from rfl]
  rw [product_eq, product_upper]
  show (A i.succ j.succ).lower -
      (A i.succ 0).lower / (A 0 0).lower * (A 0 j.succ).lower =
    (A i.succ j.succ).lower - (A i.succ 0).lower * ((A 0 0).lower)⁻¹ * (A 0 j.succ).lower
  rw [div_eq_mul_inv]



lemma krMul_contains_zero {x y : Interval} (hx : x.IsProper) (hy : y.IsProper)
    (zero_mem : y.lower ≤ 0 ∧ 0 ≤ y.upper) :
    (krMul x y).lower ≤ 0 ∧ 0 ≤ (krMul x y).upper := by
  have member := krMul_member hx hy
    (x' := x.lower) (y' := 0) ⟨le_rfl, hx⟩ ⟨zero_mem.1, zero_mem.2⟩
  simpa using member

/-- The classical difference contains zero when both operands do. -/
lemma sub_contains_zero {x y : Interval}
    (x_zero : x.lower ≤ 0 ∧ 0 ≤ x.upper)
    (y_zero : y.lower ≤ 0 ∧ 0 ≤ y.upper) :
    (sub x y).lower ≤ 0 ∧ 0 ≤ (sub x y).upper :=
  ⟨by show x.lower - y.upper ≤ 0; linarith [x_zero.1, y_zero.2],
    by show 0 ≤ x.upper - y.lower; linarith [x_zero.2, y_zero.1]⟩

/-- The reduced right-hand side contains zero when the original one does. -/
lemma igaTail_contains_zero {n : Nat}
    (A : Fin (n + 2) → Fin (n + 2) → Interval)
    (b : Fin (n + 2) → Interval)
    (proper : ∀ i j, (A i j).IsProper)
    (rhs_proper : ∀ j, (b j).IsProper)
    (pivot : avoidsZero (A 0 0))
    (rhs_zero : ∀ j, (b j).lower ≤ 0 ∧ 0 ≤ (b j).upper) :
    ∀ i, (igaTail A b i).lower ≤ 0 ∧ 0 ≤ (igaTail A b i).upper := by
  intro i
  have hrecip : (reciprocal (A 0 0)).IsProper := reciprocal_proper (proper 0 0) pivot
  have product : (krMul (krMul (A i.succ 0) (reciprocal (A 0 0))) (b 0)).lower ≤ 0 ∧
      0 ≤ (krMul (krMul (A i.succ 0) (reciprocal (A 0 0))) (b 0)).upper :=
    krMul_contains_zero (krMul_proper_le (proper i.succ 0) hrecip) (rhs_proper 0)
      (rhs_zero 0)
  have equal : irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0) =
      krMul (krMul (A i.succ 0) (reciprocal (A 0 0))) (b 0) := by
    rw [irMul_eq_krMul (proper i.succ 0) hrecip]
    exact irMul_eq_krMul (krMul_proper_le (proper i.succ 0) hrecip) (rhs_proper 0)
  show (sub (b i.succ) (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0))).lower ≤ 0 ∧
    0 ≤ (sub (b i.succ) (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0))).upper
  rw [equal]
  exact sub_contains_zero (rhs_zero i.succ) product

/-- The minimum of the four corner quotients, for a nonpositive numerator and a
positive pivot. -/
lemma min_quotients (bl bu al au : ℚ) (hbl : bl ≤ 0) (hbu : 0 ≤ bu)
    (hal : 0 < al) (hau : al ≤ au) :
    min (min (bl * (1 / au)) (bl * (1 / al)))
      (min (bu * (1 / au)) (bu * (1 / al))) = bl / al := by
  have hau_pos : 0 < au := lt_of_lt_of_le hal hau
  have h1 : bl * (1 / al) ≤ bl * (1 / au) :=
    mul_le_mul_of_nonpos_left (one_div_le_one_div_of_le hal hau) hbl
  have h2 : bl * (1 / al) ≤ bu * (1 / au) := by
    have := mul_nonneg hbu (le_of_lt (one_div_pos.mpr hau_pos))
    have := mul_nonpos_of_nonpos_of_nonneg hbl (le_of_lt (one_div_pos.mpr hal))
    linarith
  have h3 : bl * (1 / al) ≤ bu * (1 / al) :=
    mul_le_mul_of_nonneg_right (le_trans hbl hbu) (le_of_lt (one_div_pos.mpr hal))
  rw [min_eq_right h1, min_eq_left (le_min h2 h3)]
  ring

/-- The maximum of the four corner quotients, for a nonnegative numerator and a
positive pivot. -/
lemma max_quotients (bl bu al au : ℚ) (hbl : bl ≤ 0) (hbu : 0 ≤ bu)
    (hal : 0 < al) (hau : al ≤ au) :
    max (max (bl * (1 / au)) (bl * (1 / al)))
      (max (bu * (1 / au)) (bu * (1 / al))) = bu / al := by
  have hau_pos : 0 < au := lt_of_lt_of_le hal hau
  have h1 : bl * (1 / au) ≤ bu * (1 / al) := by
    have := mul_nonpos_of_nonpos_of_nonneg hbl (le_of_lt (one_div_pos.mpr hau_pos))
    have := mul_nonneg hbu (le_of_lt (one_div_pos.mpr hal))
    linarith
  have h2 : bl * (1 / al) ≤ bu * (1 / al) :=
    mul_le_mul_of_nonneg_right (le_trans hbl hbu) (le_of_lt (one_div_pos.mpr hal))
  have h3 : bu * (1 / au) ≤ bu * (1 / al) :=
    mul_le_mul_of_nonneg_left (one_div_le_one_div_of_le hal hau) hbu
  rw [max_eq_right h3, max_eq_right (max_le h1 h2)]
  ring

/-- The `1 x 1` base case: the interval Gauss endpoints solve the boundary
system. -/
theorem iga_endpoints_zero {A : Fin 1 → Fin 1 → Interval} {b : Fin 1 → Interval}
    (proper : ∀ i j, (A i j).IsProper)
    (pivot_pos : 0 < (A 0 0).lower)
    (rhs_lower_nonpos : (b 0).lower ≤ 0) (rhs_upper_nonneg : 0 ≤ (b 0).upper)
    {lowerPoint upperPoint : Vector 1}
    (lower_solves : matVec (lowerBoundary A) lowerPoint = fun i => (b i).lower)
    (upper_solves : matVec (lowerBoundary A) upperPoint = fun i => (b i).upper) :
    (iga 0 A b 0).lower = lowerPoint 0 ∧ (iga 0 A b 0).upper = upperPoint 0 := by
  have alpha_proper : (A 0 0).IsProper := proper 0 0
  have alpha_upper_pos : 0 < (A 0 0).upper := lt_of_lt_of_le pivot_pos alpha_proper
  have lower_product := congrFun lower_solves 0
  have upper_product := congrFun upper_solves 0
  rw [matVec, Fin.sum_univ_one] at lower_product upper_product
  have lower_value : lowerPoint 0 = (b 0).lower / (A 0 0).lower := by
    rw [eq_div_iff (ne_of_gt pivot_pos), mul_comm]
    exact lower_product
  have upper_value : upperPoint 0 = (b 0).upper / (A 0 0).lower := by
    rw [eq_div_iff (ne_of_gt pivot_pos), mul_comm]
    exact upper_product
  constructor
  · show (irMul (b 0) (reciprocal (A 0 0))).lower = lowerPoint 0
    rw [lower_value]
    show standardLower (b 0) (reciprocal (A 0 0)) = (b 0).lower / (A 0 0).lower
    unfold standardLower reciprocal
    exact min_quotients _ _ _ _ rhs_lower_nonpos rhs_upper_nonneg pivot_pos alpha_proper
  · show (irMul (b 0) (reciprocal (A 0 0))).upper = upperPoint 0
    rw [upper_value]
    show standardUpper (b 0) (reciprocal (A 0 0)) = (b 0).upper / (A 0 0).lower
    unfold standardUpper reciprocal
    exact max_quotients _ _ _ _ rhs_lower_nonpos rhs_upper_nonneg pivot_pos alpha_proper



lemma sub_proper {left right : Interval} (hleft : left.IsProper)
    (hright : right.IsProper) : (sub left right).IsProper := by
  show left.lower - right.upper ≤ left.upper - right.lower
  have h1 : left.lower ≤ left.upper := hleft
  have h2 : right.lower ≤ right.upper := hright
  linarith

lemma reciprocal_proper_alt {alpha : Interval} (halpha : alpha.IsProper)
    (halpha_pos : 0 < alpha.lower) : (reciprocal alpha).IsProper :=
  reciprocal_proper halpha (Or.inl ⟨halpha_pos, lt_of_lt_of_le halpha_pos halpha⟩)

lemma inner_lower_eq {p alpha : Interval} (hp : p.IsProper)
    (halpha : alpha.IsProper) (halpha_pos : 0 < alpha.lower)
    (hp_upper : p.upper ≤ 0) :
    (krMul p (reciprocal alpha)).lower = p.lower / alpha.lower := by
  have hrecip : (reciprocal alpha).IsProper := reciprocal_proper_alt halpha halpha_pos
  have hp_lower : p.lower ≤ 0 := le_trans hp hp_upper
  rw [krMul_lower_of_nonpos hp hp_upper]
  change max (p.upper * (1 / alpha.lower)) 0 - max (-p.lower * (1 / alpha.lower)) 0 =
    p.lower / alpha.lower
  rw [max_eq_right (mul_nonpos_of_nonpos_of_nonneg hp_upper
        (le_of_lt (one_div_pos.mpr halpha_pos))),
    max_eq_left (mul_nonneg (neg_nonneg.mpr hp_lower)
        (le_of_lt (one_div_pos.mpr halpha_pos)))]
  ring

lemma inner_upper_eq {p alpha : Interval} (hp : p.IsProper)
    (halpha : alpha.IsProper) (halpha_pos : 0 < alpha.lower)
    (hp_upper : p.upper ≤ 0) :
    (krMul p (reciprocal alpha)).upper = p.upper / alpha.upper := by
  have hrecip : (reciprocal alpha).IsProper := reciprocal_proper_alt halpha halpha_pos
  have halpha_upper_pos : 0 < alpha.upper := lt_of_lt_of_le halpha_pos halpha
  rw [krMul_upper_of_nonpos hp hp_upper]
  change max (p.lower * (1 / alpha.upper)) 0 - max (-p.upper * (1 / alpha.upper)) 0 =
    p.upper / alpha.upper
  rw [max_eq_right (mul_nonpos_of_nonpos_of_nonneg (le_trans hp hp_upper)
        (le_of_lt (one_div_pos.mpr halpha_upper_pos))),
    max_eq_left (mul_nonneg (neg_nonneg.mpr hp_upper)
        (le_of_lt (one_div_pos.mpr halpha_upper_pos)))]
  ring

/-- Upper endpoint of `(p * alpha^-1) * q`. -/
lemma product_upper_eq {p alpha q : Interval} (hp : p.IsProper)
    (halpha : alpha.IsProper) (hq : q.IsProper) (hp_upper : p.upper ≤ 0)
    (halpha_pos : 0 < alpha.lower) (hq_lower : q.lower ≤ 0) :
    (irMul (irMul p (reciprocal alpha)) q).upper =
      p.lower * (1 / alpha.lower) * q.lower := by
  have hrecip : (reciprocal alpha).IsProper := reciprocal_proper_alt halpha halpha_pos
  have hinner : (krMul p (reciprocal alpha)).IsProper := krMul_proper_le hp hrecip
  have hinner_upper : (krMul p (reciprocal alpha)).upper ≤ 0 := by
    rw [inner_upper_eq hp halpha halpha_pos hp_upper]
    exact div_nonpos_of_nonpos_of_nonneg hp_upper (le_of_lt (lt_of_lt_of_le halpha_pos halpha))
  have step : irMul (irMul p (reciprocal alpha)) q =
      krMul (krMul p (reciprocal alpha)) q := by
    rw [irMul_eq_krMul hp hrecip]
    exact irMul_eq_krMul hinner hq
  rw [step, krMul_upper_of_nonpos hinner hinner_upper]
  change max ((krMul p (reciprocal alpha)).lower * q.lower) 0 -
      max (-(krMul p (reciprocal alpha)).upper * q.lower) 0 = _
  rw [inner_lower_eq hp halpha halpha_pos hp_upper,
    inner_upper_eq hp halpha halpha_pos hp_upper]
  rw [max_eq_left (mul_nonneg_of_nonpos_of_nonpos
        (div_nonpos_of_nonpos_of_nonneg (le_trans hp hp_upper) (le_of_lt halpha_pos)) hq_lower),
    max_eq_right (mul_nonpos_of_nonneg_of_nonpos
        (neg_nonneg.mpr (div_nonpos_of_nonpos_of_nonneg hp_upper
          (le_of_lt (lt_of_lt_of_le halpha_pos halpha)))) hq_lower)]
  rw [div_eq_mul_inv]
  ring

/-- Lower endpoint of `(p * alpha^-1) * q`. -/
lemma product_lower_eq {p alpha q : Interval} (hp : p.IsProper)
    (halpha : alpha.IsProper) (hq : q.IsProper) (hp_upper : p.upper ≤ 0)
    (halpha_pos : 0 < alpha.lower) (hq_upper : 0 ≤ q.upper) :
    (irMul (irMul p (reciprocal alpha)) q).lower =
      p.lower * (1 / alpha.lower) * q.upper := by
  have hrecip : (reciprocal alpha).IsProper := reciprocal_proper_alt halpha halpha_pos
  have hp_lower : p.lower ≤ 0 := le_trans hp hp_upper
  have hinner : (krMul p (reciprocal alpha)).IsProper := krMul_proper_le hp hrecip
  have hinner_upper : (krMul p (reciprocal alpha)).upper ≤ 0 := by
    rw [inner_upper_eq hp halpha halpha_pos hp_upper]
    exact div_nonpos_of_nonpos_of_nonneg hp_upper (le_of_lt (lt_of_lt_of_le halpha_pos halpha))
  have step : irMul (irMul p (reciprocal alpha)) q =
      krMul (krMul p (reciprocal alpha)) q := by
    rw [irMul_eq_krMul hp hrecip]
    exact irMul_eq_krMul hinner hq
  rw [step, krMul_lower_of_nonpos hinner hinner_upper]
  change max ((krMul p (reciprocal alpha)).upper * q.upper) 0 -
      max (-(krMul p (reciprocal alpha)).lower * q.upper) 0 = _
  rw [inner_lower_eq hp halpha halpha_pos hp_upper,
    inner_upper_eq hp halpha halpha_pos hp_upper]
  rw [max_eq_right (mul_nonpos_of_nonpos_of_nonneg
        (div_nonpos_of_nonpos_of_nonneg hp_upper
          (le_of_lt (lt_of_lt_of_le halpha_pos halpha))) hq_upper),
    max_eq_left (mul_nonneg
      (neg_nonneg.mpr (div_nonpos_of_nonpos_of_nonneg hp_lower (le_of_lt halpha_pos)))
      hq_upper)]
  rw [div_eq_mul_inv]
  ring

lemma krMul_lower_of_nonpos_straddle {a x : Interval} (ha : a.IsProper)
    (hau : a.upper ≤ 0) (hxl : x.lower ≤ 0) (hxu : 0 ≤ x.upper) :
    (krMul a x).lower = a.lower * x.upper := by
  have hal : a.lower ≤ 0 := le_trans ha hau
  rw [krMul_lower_of_nonpos ha hau]
  rw [max_eq_right (mul_nonpos_of_nonpos_of_nonneg hau hxu),
    max_eq_left (mul_nonneg (by linarith) hxu)]
  ring

lemma krMul_upper_of_nonpos_straddle {a x : Interval} (ha : a.IsProper)
    (hau : a.upper ≤ 0) (hxl : x.lower ≤ 0) (hxu : 0 ≤ x.upper) :
    (krMul a x).upper = a.lower * x.lower := by
  have hal : a.lower ≤ 0 := le_trans ha hau
  rw [krMul_upper_of_nonpos ha hau]
  rw [max_eq_left (mul_nonneg_of_nonpos_of_nonpos hal hxl),
    max_eq_right (mul_nonpos_of_nonneg_of_nonpos (by linarith) hxl)]
  ring

lemma irMul_lower_of_nonpos_straddle {a x : Interval} (ha : a.IsProper)
    (hau : a.upper ≤ 0) (hxl : x.lower ≤ 0) (hxu : 0 ≤ x.upper) :
    (irMul a x).lower = a.lower * x.upper := by
  have hx : x.IsProper := le_trans hxl hxu
  rw [irMul_eq_krMul ha hx]
  exact krMul_lower_of_nonpos_straddle ha hau hxl hxu

lemma irMul_upper_of_nonpos_straddle {a x : Interval} (ha : a.IsProper)
    (hau : a.upper ≤ 0) (hxl : x.lower ≤ 0) (hxu : 0 ≤ x.upper) :
    (irMul a x).upper = a.lower * x.lower := by
  have hx : x.IsProper := le_trans hxl hxu
  rw [irMul_eq_krMul ha hx]
  exact krMul_upper_of_nonpos_straddle ha hau hxl hxu

lemma sumInterval_irMul_lower_of_nonpos {m : Nat}
    (a x : Fin m → Interval)
    (ha : ∀ j, (a j).IsProper) (hau : ∀ j, (a j).upper ≤ 0)
    (hxl : ∀ j, (x j).lower ≤ 0) (hxu : ∀ j, 0 ≤ (x j).upper) :
    (sumInterval Finset.univ (fun j => irMul (a j) (x j))).lower =
      ∑ j, (a j).lower * (x j).upper := by
  show (∑ j ∈ Finset.univ, (irMul (a j) (x j)).lower) = _
  exact Finset.sum_congr rfl (fun j _ =>
    irMul_lower_of_nonpos_straddle (ha j) (hau j) (hxl j) (hxu j))

lemma sumInterval_irMul_upper_of_nonpos {m : Nat}
    (a x : Fin m → Interval)
    (ha : ∀ j, (a j).IsProper) (hau : ∀ j, (a j).upper ≤ 0)
    (hxl : ∀ j, (x j).lower ≤ 0) (hxu : ∀ j, 0 ≤ (x j).upper) :
    (sumInterval Finset.univ (fun j => irMul (a j) (x j))).upper =
      ∑ j, (a j).lower * (x j).lower := by
  show (∑ j ∈ Finset.univ, (irMul (a j) (x j)).upper) = _
  exact Finset.sum_congr rfl (fun j _ =>
    irMul_upper_of_nonpos_straddle (ha j) (hau j) (hxl j) (hxu j))

lemma krMul_lower_nonneg_of_nonpos {a x : Interval} (ha : a.IsProper)
    (hau : a.upper ≤ 0) (hxu : x.upper ≤ 0) :
    0 ≤ (krMul a x).lower := by
  have hal : a.lower ≤ 0 := le_trans ha hau
  rw [krMul_lower_of_nonpos ha hau]
  rw [max_eq_left (mul_nonneg_of_nonpos_of_nonpos hau hxu),
    max_eq_right (mul_nonpos_of_nonneg_of_nonpos (by linarith) hxu)]
  simpa using mul_nonneg_of_nonpos_of_nonpos hau hxu


lemma matVec_nonpos_of_MMatrix {m : Nat} {matrix : Matrix m}
    (criterion : IsMMatrix matrix) {rhs : Vector m}
    (rhs_nonpos : ∀ j, rhs j ≤ 0) {point : Vector m}
    (solves : matVec matrix point = rhs) : ∀ i, point i ≤ 0 := by
  cases m with
  | zero =>
      intro i
      exact Fin.elim0 i
  | succ m =>
      obtain ⟨inv, rightInverse, leftInverse, nonneg⟩ :=
        criterion.nonsingular_inverse_nonnegative
      have point_eq : point = matVec inv rhs := by
        rw [← solves]
        have step := Inverse.matVec_matMul (n := m) inv matrix point
        rwa [leftInverse, Inverse.matVec_one] at step
      intro i
      rw [point_eq]
      exact Finset.sum_nonpos (fun j _ =>
        mul_nonpos_of_nonneg_of_nonpos (nonneg i j) (rhs_nonpos j))

lemma matVec_nonneg_of_MMatrix {m : Nat} {matrix : Matrix m}
    (criterion : IsMMatrix matrix) {rhs : Vector m}
    (rhs_nonneg : ∀ j, 0 ≤ rhs j) {point : Vector m}
    (solves : matVec matrix point = rhs) : ∀ i, 0 ≤ point i := by
  cases m with
  | zero =>
      intro i
      exact Fin.elim0 i
  | succ m =>
      obtain ⟨inv, rightInverse, leftInverse, nonneg⟩ :=
        criterion.nonsingular_inverse_nonnegative
      have point_eq : point = matVec inv rhs := by
        rw [← solves]
        have step := Inverse.matVec_matMul (n := m) inv matrix point
        rwa [leftInverse, Inverse.matVec_one] at step
      intro i
      rw [point_eq]
      exact Finset.sum_nonneg (fun j _ => mul_nonneg (nonneg i j) (rhs_nonneg j))

/-- For a zero-containing right-hand side, the interval Gauss endpoints are the
solutions of the lower-boundary system. -/
theorem iga_endpoints_zero_member : ∀ (n : Nat)
    (A : Fin (n + 1) → Fin (n + 1) → Interval)
    (b : Fin (n + 1) → Interval),
    (∀ i j, (A i j).IsProper) →
    (∀ j, (b j).IsProper) →
    (∀ j, (b j).lower ≤ 0 ∧ 0 ≤ (b j).upper) →
    IsMMatrix (lowerBoundary A) →
    (∀ i j, i ≠ j → (A i j).upper ≤ 0) →
    ∀ (lowerPoint upperPoint : Vector (n + 1)),
      matVec (lowerBoundary A) lowerPoint = (fun i => (b i).lower) →
      matVec (lowerBoundary A) upperPoint = (fun i => (b i).upper) →
      ∀ i, (iga n A b i).lower = lowerPoint i ∧
        (iga n A b i).upper = upperPoint i := by
  intro n
  induction n with
  | zero =>
      intro A b proper rhs_proper rhs_zero lower_criterion z_matrix
        lowerPoint upperPoint lower_solves upper_solves i
      have pivot_pos : 0 < (A 0 0).lower := matrix_pivot_positive lower_criterion
      have base := iga_endpoints_zero proper pivot_pos (rhs_zero 0).1 (rhs_zero 0).2
        lower_solves upper_solves
      fin_cases i
      exact base
  | succ n ih =>
      intro A b proper rhs_proper rhs_zero lower_criterion z_matrix
        lowerPoint upperPoint lower_solves upper_solves
      let S : Fin (n + 1) → Fin (n + 1) → Interval := intervalSchur A
      let b' : Fin (n + 1) → Interval := igaTail A b
      have alpha_pos : 0 < (A 0 0).lower := matrix_pivot_positive lower_criterion
      have alpha_proper : (A 0 0).IsProper := proper 0 0
      have alpha_upper_pos : 0 < (A 0 0).upper := lt_of_lt_of_le alpha_pos alpha_proper
      have pivot : avoidsZero (A 0 0) := Or.inl ⟨alpha_pos, alpha_upper_pos⟩
      have hrecip : (reciprocal (A 0 0)).IsProper := reciprocal_proper alpha_proper pivot
      have properS : ∀ i j, (S i j).IsProper := by
        intro i j
        exact sub_proper (proper i.succ j.succ) (irMul_proper_le _ _)
      have rhs_proper' : ∀ j, (b' j).IsProper := by
        intro j
        exact sub_proper (rhs_proper j.succ) (irMul_proper_le _ _)
      have rhs_zero' : ∀ j, (b' j).lower ≤ 0 ∧ 0 ≤ (b' j).upper :=
        igaTail_contains_zero A b proper rhs_proper pivot rhs_zero
      have boundaryS : lowerBoundary S = pointSchur (lowerBoundary A) := by
        funext i j
        exact lowerBoundary_intervalSchur A proper lower_criterion z_matrix i j
      have lower_criterionS : IsMMatrix (lowerBoundary S) := by
        rw [boundaryS]
        exact mMatrix_schur lower_criterion
      have z_matrixS : ∀ i j, i ≠ j → (S i j).upper ≤ 0 := by
        intro i j different
        have matrix_upper : (A i.succ j.succ).upper ≤ 0 :=
          z_matrix i.succ j.succ (fun equal => different (Fin.succ_injective _ equal))
        have p_upper : (A i.succ 0).upper ≤ 0 := z_matrix i.succ 0 (Fin.succ_ne_zero i)
        have q_upper : (A 0 j.succ).upper ≤ 0 :=
          z_matrix 0 j.succ (Ne.symm (Fin.succ_ne_zero j))
        have inner_upper : (irMul (A i.succ 0) (reciprocal (A 0 0))).upper ≤ 0 := by
          have hrecip_lower_pos : 0 < (reciprocal (A 0 0)).lower := by
            show 0 < 1 / (A 0 0).upper
            exact div_pos zero_lt_one alpha_upper_pos
          rw [irMul_eq_krMul (proper i.succ 0) hrecip,
            krMul_upper_of_nonpos (proper i.succ 0) p_upper]
          rw [max_eq_right (mul_nonpos_of_nonpos_of_nonneg (le_trans (proper i.succ 0) p_upper)
                (le_of_lt hrecip_lower_pos)),
            max_eq_left (mul_nonneg (by linarith) (le_of_lt hrecip_lower_pos))]
          nlinarith [hrecip_lower_pos, p_upper]
        have product_lower_nonneg :
            0 ≤ (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (A 0 j.succ)).lower := by
          have hinner_proper : (irMul (A i.succ 0) (reciprocal (A 0 0))).IsProper :=
            irMul_proper_le _ _
          have hq_proper : (A 0 j.succ).IsProper := proper 0 j.succ
          rw [irMul_eq_krMul hinner_proper hq_proper]
          exact krMul_lower_nonneg_of_nonpos hinner_proper inner_upper q_upper
        show (sub (A i.succ j.succ)
          (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (A 0 j.succ))).upper ≤ 0
        show (A i.succ j.succ).upper -
          (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (A 0 j.succ)).lower ≤ 0
        linarith
      have tail_lower : ∀ i, (b' i).lower =
          (b i.succ).lower - (lowerBoundary A i.succ 0) *
            (lowerBoundary A 0 0)⁻¹ * (b 0).lower := by
        intro i
        show (sub (b i.succ)
          (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0))).lower = _
        rw [show (sub (b i.succ)
          (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0))).lower =
            (b i.succ).lower -
              (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0)).upper from rfl]
        have p_upper : (A i.succ 0).upper ≤ 0 := z_matrix i.succ 0 (Fin.succ_ne_zero i)
        rw [product_upper_eq (proper i.succ 0) alpha_proper (rhs_proper 0) p_upper alpha_pos (rhs_zero 0).1]
        show (b i.succ).lower - (A i.succ 0).lower * (1 / (A 0 0).lower) * (b 0).lower =
          (b i.succ).lower - (A i.succ 0).lower * ((A 0 0).lower)⁻¹ * (b 0).lower
        rw [one_div]
      have tail_upper : ∀ i, (b' i).upper =
          (b i.succ).upper - (lowerBoundary A i.succ 0) *
            (lowerBoundary A 0 0)⁻¹ * (b 0).upper := by
        intro i
        show (sub (b i.succ)
          (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0))).upper = _
        rw [show (sub (b i.succ)
          (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0))).upper =
            (b i.succ).upper -
              (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0)).lower from rfl]
        have p_upper : (A i.succ 0).upper ≤ 0 := z_matrix i.succ 0 (Fin.succ_ne_zero i)
        rw [product_lower_eq (proper i.succ 0) alpha_proper (rhs_proper 0) p_upper alpha_pos (rhs_zero 0).2]
        show (b i.succ).upper - (A i.succ 0).lower * (1 / (A 0 0).lower) * (b 0).upper =
          (b i.succ).upper - (A i.succ 0).lower * ((A 0 0).lower)⁻¹ * (b 0).upper
        rw [one_div]
      have lower_solves' : matVec (lowerBoundary S) (fun j => lowerPoint j.succ) =
          fun i => (b' i).lower := by
        funext i
        rw [boundaryS]
        rw [tail_lower i]
        have solved := pointSchur_mulVec_tail (lowerBoundary A)
          (fun i => (b i).lower) lowerPoint (ne_of_gt alpha_pos) lower_solves i
        exact solved
      have upper_solves' : matVec (lowerBoundary S) (fun j => upperPoint j.succ) =
          fun i => (b' i).upper := by
        funext i
        rw [boundaryS]
        rw [tail_upper i]
        exact pointSchur_mulVec_tail (lowerBoundary A)
          (fun i => (b i).upper) upperPoint (ne_of_gt alpha_pos) upper_solves i
      have tail := ih S b' properS rhs_proper' rhs_zero' lower_criterionS z_matrixS
        (fun j => lowerPoint j.succ) (fun j => upperPoint j.succ) lower_solves' upper_solves'
      have lower_nonpos : ∀ j : Fin (n + 1), lowerPoint j.succ ≤ 0 := by
        intro j
        exact matVec_nonpos_of_MMatrix lower_criterionS (fun k => (rhs_zero' k).1)
          lower_solves' j
      have upper_nonneg : ∀ j : Fin (n + 1), 0 ≤ upperPoint j.succ := by
        intro j
        exact matVec_nonneg_of_MMatrix lower_criterionS (fun k => (rhs_zero' k).2)
          upper_solves' j
      have rest_lower : ∀ j : Fin (n + 1), (igaRest A b j).lower = lowerPoint j.succ := by
        intro j
        show (iga n S b' j).lower = _
        rw [(tail j).1]
      have rest_upper : ∀ j : Fin (n + 1), (igaRest A b j).upper = upperPoint j.succ := by
        intro j
        show (iga n S b' j).upper = _
        rw [(tail j).2]
      have tail_lower_nonpos : ∀ j : Fin (n + 1), (igaRest A b j).lower ≤ 0 := by
        intro j
        rw [rest_lower j]
        exact lower_nonpos j
      have tail_upper_nonneg : ∀ j : Fin (n + 1), 0 ≤ (igaRest A b j).upper := by
        intro j
        rw [rest_upper j]
        exact upper_nonneg j
      have A0j_lower : ∀ j : Fin (n + 1), (A 0 j.succ).lower ≤ 0 := by
        intro j
        exact le_trans (proper 0 j.succ) (z_matrix 0 j.succ (Ne.symm (Fin.succ_ne_zero j)))
      have sum_lower : (sumInterval Finset.univ
          (fun j => irMul (A 0 j.succ) (igaRest A b j))).lower =
          ∑ j, (A 0 j.succ).lower * (igaRest A b j).upper :=
        sumInterval_irMul_lower_of_nonpos _ _
          (fun j => proper 0 j.succ)
          (fun j => z_matrix 0 j.succ (Ne.symm (Fin.succ_ne_zero j)))
          tail_lower_nonpos tail_upper_nonneg
      have sum_upper : (sumInterval Finset.univ
          (fun j => irMul (A 0 j.succ) (igaRest A b j))).upper =
          ∑ j, (A 0 j.succ).lower * (igaRest A b j).lower :=
        sumInterval_irMul_upper_of_nonpos _ _
          (fun j => proper 0 j.succ)
          (fun j => z_matrix 0 j.succ (Ne.symm (Fin.succ_ne_zero j)))
          tail_lower_nonpos tail_upper_nonneg
      have row_lower := congrFun lower_solves 0
      rw [matVec, Fin.sum_univ_succ] at row_lower
      change (A 0 0).lower * lowerPoint 0 +
        ∑ j : Fin (n + 1), (A 0 j.succ).lower * lowerPoint j.succ = (b 0).lower at row_lower
      have row_upper := congrFun upper_solves 0
      rw [matVec, Fin.sum_univ_succ] at row_upper
      change (A 0 0).lower * upperPoint 0 +
        ∑ j : Fin (n + 1), (A 0 j.succ).lower * upperPoint j.succ = (b 0).upper at row_upper
      have head_lower : (igaHead A b).lower = lowerPoint 0 := by
        show (irMul (sub (b 0) (sumInterval Finset.univ
          (fun j => irMul (A 0 j.succ) (igaRest A b j)))) (reciprocal (A 0 0))).lower = _
        have y_lower : (sub (b 0) (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j)))).lower =
            (b 0).lower - ∑ j : Fin (n + 1), (A 0 j.succ).lower * lowerPoint j.succ := by
          show (b 0).lower - (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j))).upper = _
          rw [sum_upper]
          congr 1
          exact Finset.sum_congr rfl (fun (j : Fin (n + 1)) _ => by rw [rest_lower j])
        have y_upper : (sub (b 0) (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j)))).upper =
            (b 0).upper - ∑ j : Fin (n + 1), (A 0 j.succ).lower * upperPoint j.succ := by
          show (b 0).upper - (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j))).lower = _
          rw [sum_lower]
          congr 1
          exact Finset.sum_congr rfl (fun (j : Fin (n + 1)) _ => by rw [rest_upper j])
        have y_lower_nonpos : (sub (b 0) (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j)))).lower ≤ 0 := by
          rw [y_lower]
          have sum_nonneg : 0 ≤ ∑ j : Fin (n + 1), (A 0 j.succ).lower * lowerPoint j.succ :=
            Finset.sum_nonneg (fun j _ =>
              mul_nonneg_of_nonpos_of_nonpos (A0j_lower j) (lower_nonpos j))
          linarith [(rhs_zero 0).1]
        have y_upper_nonneg : 0 ≤ (sub (b 0) (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j)))).upper := by
          rw [y_upper]
          have sum_nonpos : (∑ j : Fin (n + 1), (A 0 j.succ).lower * upperPoint j.succ) ≤ 0 :=
            Finset.sum_nonpos (fun j _ =>
              mul_nonpos_of_nonpos_of_nonneg (A0j_lower j) (upper_nonneg j))
          linarith [(rhs_zero 0).2]
        show standardLower (sub (b 0) (sumInterval Finset.univ
          (fun j => irMul (A 0 j.succ) (igaRest A b j)))) (reciprocal (A 0 0)) = _
        unfold standardLower reciprocal
        rw [min_quotients _ _ _ _ y_lower_nonpos y_upper_nonneg alpha_pos alpha_proper]
        rw [y_lower, div_eq_iff (ne_of_gt alpha_pos)]
        linarith [row_lower]
      have head_upper : (igaHead A b).upper = upperPoint 0 := by
        show (irMul (sub (b 0) (sumInterval Finset.univ
          (fun j => irMul (A 0 j.succ) (igaRest A b j)))) (reciprocal (A 0 0))).upper = _
        have y_lower : (sub (b 0) (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j)))).lower =
            (b 0).lower - ∑ j : Fin (n + 1), (A 0 j.succ).lower * lowerPoint j.succ := by
          show (b 0).lower - (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j))).upper = _
          rw [sum_upper]
          congr 1
          exact Finset.sum_congr rfl (fun (j : Fin (n + 1)) _ => by rw [rest_lower j])
        have y_upper : (sub (b 0) (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j)))).upper =
            (b 0).upper - ∑ j : Fin (n + 1), (A 0 j.succ).lower * upperPoint j.succ := by
          show (b 0).upper - (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j))).lower = _
          rw [sum_lower]
          congr 1
          exact Finset.sum_congr rfl (fun (j : Fin (n + 1)) _ => by rw [rest_upper j])
        have y_lower_nonpos : (sub (b 0) (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j)))).lower ≤ 0 := by
          rw [y_lower]
          have sum_nonneg : 0 ≤ ∑ j : Fin (n + 1), (A 0 j.succ).lower * lowerPoint j.succ :=
            Finset.sum_nonneg (fun j _ =>
              mul_nonneg_of_nonpos_of_nonpos (A0j_lower j) (lower_nonpos j))
          linarith [(rhs_zero 0).1]
        have y_upper_nonneg : 0 ≤ (sub (b 0) (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j)))).upper := by
          rw [y_upper]
          have sum_nonpos : (∑ j : Fin (n + 1), (A 0 j.succ).lower * upperPoint j.succ) ≤ 0 :=
            Finset.sum_nonpos (fun j _ =>
              mul_nonpos_of_nonpos_of_nonneg (A0j_lower j) (upper_nonneg j))
          linarith [(rhs_zero 0).2]
        show standardUpper (sub (b 0) (sumInterval Finset.univ
          (fun j => irMul (A 0 j.succ) (igaRest A b j)))) (reciprocal (A 0 0)) = _
        unfold standardUpper reciprocal
        rw [max_quotients _ _ _ _ y_lower_nonpos y_upper_nonneg alpha_pos alpha_proper]
        rw [y_upper, div_eq_iff (ne_of_gt alpha_pos)]
        linarith [row_upper]
      intro i
      refine Fin.cases ?_ ?_ i
      · rw [iga_succ_zero]
        exact ⟨head_lower, head_upper⟩
      · intro j
        rw [iga_succ_succ]
        exact tail j

/-- For `0 ∈ b`, the interval Gauss result is the hull
`[A_l^-1 b_l, A_l^-1 b_u]`. -/
theorem iga_hull_zero_member : ∀ (n : Nat)
    (A : Fin (n + 1) → Fin (n + 1) → Interval)
    (b : Fin (n + 1) → Interval),
    (∀ i j, (A i j).IsProper) →
    (∀ j, (b j).IsProper) →
    (∀ j, (b j).lower ≤ 0 ∧ 0 ≤ (b j).upper) →
    IsMMatrix (lowerBoundary A) →
    (∀ i j, i ≠ j → (A i j).upper ≤ 0) →
    ∀ (invLower : Matrix (n + 1)),
      matMul (lowerBoundary A) invLower = one →
      (∀ i, (iga n A b i).lower = matVec invLower (fun j => (b j).lower) i) ∧
        (∀ i, (iga n A b i).upper = matVec invLower (fun j => (b j).upper) i) := by
  intro n A b proper rhs_proper rhs_zero lower_criterion z_matrix invLower inverse_right
  have lower_solves : matVec (lowerBoundary A)
      (matVec invLower (fun j => (b j).lower)) = (fun i => (b i).lower) := by
    rw [← Inverse.matVec_matMul (n := n) (lowerBoundary A) invLower]
    rw [inverse_right, Inverse.matVec_one]
  have upper_solves : matVec (lowerBoundary A)
      (matVec invLower (fun j => (b j).upper)) = (fun i => (b i).upper) := by
    rw [← Inverse.matVec_matMul (n := n) (lowerBoundary A) invLower]
    rw [inverse_right, Inverse.matVec_one]
  have endpoints := iga_endpoints_zero_member n A b proper rhs_proper rhs_zero
    lower_criterion z_matrix (matVec invLower (fun j => (b j).lower))
    (matVec invLower (fun j => (b j).upper)) lower_solves upper_solves
  exact ⟨fun i => (endpoints i).1, fun i => (endpoints i).2⟩



lemma product_lower_of_nonpos {p alpha q : Interval} (hp : p.IsProper)
    (halpha : alpha.IsProper) (hq : q.IsProper) (hp_upper : p.upper ≤ 0)
    (halpha_pos : 0 < alpha.lower) (hq_upper : q.upper ≤ 0) :
    (irMul (irMul p (reciprocal alpha)) q).lower =
      p.upper * (1 / alpha.upper) * q.upper := by
  have hrecip : (reciprocal alpha).IsProper := reciprocal_proper_alt halpha halpha_pos
  have hinner : (krMul p (reciprocal alpha)).IsProper := krMul_proper_le hp hrecip
  have hinner_upper : (krMul p (reciprocal alpha)).upper ≤ 0 := by
    rw [inner_upper_eq hp halpha halpha_pos hp_upper]
    exact div_nonpos_of_nonpos_of_nonneg hp_upper (le_of_lt (lt_of_lt_of_le halpha_pos halpha))
  have step : irMul (irMul p (reciprocal alpha)) q =
      krMul (krMul p (reciprocal alpha)) q := by
    rw [irMul_eq_krMul hp hrecip]
    exact irMul_eq_krMul hinner hq
  rw [step, krMul_lower_of_nonpos hinner hinner_upper]
  change max ((krMul p (reciprocal alpha)).upper * q.upper) 0 -
      max (-(krMul p (reciprocal alpha)).lower * q.upper) 0 = _
  rw [inner_lower_eq hp halpha halpha_pos hp_upper,
    inner_upper_eq hp halpha halpha_pos hp_upper]
  rw [max_eq_left (mul_nonneg_of_nonpos_of_nonpos
        (div_nonpos_of_nonpos_of_nonneg hp_upper
          (le_of_lt (lt_of_lt_of_le halpha_pos halpha))) hq_upper),
    max_eq_right (mul_nonpos_of_nonneg_of_nonpos
      (neg_nonneg.mpr (div_nonpos_of_nonpos_of_nonneg
        (le_trans hp hp_upper) (le_of_lt halpha_pos))) hq_upper)]
  rw [div_eq_mul_inv, one_div]
  ring

/-- Upper boundary of the interval Schur complement is the point Schur
complement of the upper boundary, under the Z-matrix upper sign. -/
theorem upperBoundary_intervalSchur {n : Nat}
    (A : Fin (n + 1) → Fin (n + 1) → Interval)
    (proper : ∀ i j, (A i j).IsProper)
    (lower_criterion : IsMMatrix (lowerBoundary A))
    (z_matrix : ∀ i j, i ≠ j → (A i j).upper ≤ 0) :
    ∀ i j, upperBoundary (intervalSchur A) i j =
      pointSchur (upperBoundary A) i j := by
  intro i j
  have alpha_pos : 0 < (A 0 0).lower := matrix_pivot_positive lower_criterion
  have alpha_proper : (A 0 0).IsProper := proper 0 0
  have alpha_upper_pos : 0 < (A 0 0).upper := lt_of_lt_of_le alpha_pos alpha_proper
  have p_upper : (A i.succ 0).upper ≤ 0 := z_matrix i.succ 0 (Fin.succ_ne_zero i)
  have q_upper : (A 0 j.succ).upper ≤ 0 :=
    z_matrix 0 j.succ (Ne.symm (Fin.succ_ne_zero j))
  have p_proper : (A i.succ 0).IsProper := proper i.succ 0
  have q_proper : (A 0 j.succ).IsProper := proper 0 j.succ
  show (sub (A i.succ j.succ)
    (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (A 0 j.succ))).upper = _
  rw [show (sub (A i.succ j.succ)
      (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (A 0 j.succ))).upper =
      (A i.succ j.succ).upper -
        (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (A 0 j.succ)).lower from rfl]
  rw [product_lower_of_nonpos p_proper alpha_proper q_proper p_upper alpha_pos q_upper]
  show (A i.succ j.succ).upper -
      (A i.succ 0).upper * (1 / (A 0 0).upper) * (A 0 j.succ).upper =
    (A i.succ j.succ).upper - (A i.succ 0).upper * ((A 0 0).upper)⁻¹ * (A 0 j.succ).upper
  rw [one_div]



lemma irMul_lower_of_nonpos_of_nonpos {a x : Interval} (ha : a.IsProper)
    (hau : a.upper ≤ 0) (hx : x.IsProper) (hxu : x.upper ≤ 0) :
    (irMul a x).lower = a.upper * x.upper := by
  have hal : a.lower ≤ 0 := le_trans ha hau
  rw [irMul_eq_krMul ha hx, krMul_lower_of_nonpos ha hau]
  rw [max_eq_left (mul_nonneg_of_nonpos_of_nonpos hau hxu),
    max_eq_right (mul_nonpos_of_nonneg_of_nonpos (neg_nonneg.mpr hal) hxu)]
  ring

lemma irMul_upper_of_nonpos_of_nonpos {a x : Interval} (ha : a.IsProper)
    (hau : a.upper ≤ 0) (hx : x.IsProper) (hxu : x.upper ≤ 0) :
    (irMul a x).upper = a.lower * x.lower := by
  have hal : a.lower ≤ 0 := le_trans ha hau
  have hxl : x.lower ≤ 0 := le_trans hx hxu
  rw [irMul_eq_krMul ha hx, krMul_upper_of_nonpos ha hau]
  rw [max_eq_left (mul_nonneg_of_nonpos_of_nonpos hal hxl),
    max_eq_right (mul_nonpos_of_nonneg_of_nonpos (neg_nonneg.mpr hau) hxl)]
  ring

lemma sumInterval_irMul_lower_of_nonpos_of_nonpos {m : Nat}
    (a x : Fin m → Interval)
    (ha : ∀ j, (a j).IsProper) (hau : ∀ j, (a j).upper ≤ 0)
    (hx : ∀ j, (x j).IsProper) (hxu : ∀ j, (x j).upper ≤ 0) :
    (sumInterval Finset.univ (fun j => irMul (a j) (x j))).lower =
      ∑ j, (a j).upper * (x j).upper := by
  show (∑ j ∈ Finset.univ, (irMul (a j) (x j)).lower) = _
  exact Finset.sum_congr rfl (fun j _ =>
    irMul_lower_of_nonpos_of_nonpos (ha j) (hau j) (hx j) (hxu j))

lemma sumInterval_irMul_upper_of_nonpos_of_nonpos {m : Nat}
    (a x : Fin m → Interval)
    (ha : ∀ j, (a j).IsProper) (hau : ∀ j, (a j).upper ≤ 0)
    (hx : ∀ j, (x j).IsProper) (hxu : ∀ j, (x j).upper ≤ 0) :
    (sumInterval Finset.univ (fun j => irMul (a j) (x j))).upper =
      ∑ j, (a j).lower * (x j).lower := by
  show (∑ j ∈ Finset.univ, (irMul (a j) (x j)).upper) = _
  exact Finset.sum_congr rfl (fun j _ =>
    irMul_upper_of_nonpos_of_nonpos (ha j) (hau j) (hx j) (hxu j))

lemma min_quotients_nonpos (bl bu al au : ℚ) (hbl : bl ≤ 0) (hbu : bu ≤ 0)
    (hblbu : bl ≤ bu) (hal : 0 < al) (hau : al ≤ au) :
    min (min (bl * (1 / au)) (bl * (1 / al)))
      (min (bu * (1 / au)) (bu * (1 / al))) = bl / al := by
  have h1 : bl * (1 / al) ≤ bl * (1 / au) :=
    mul_le_mul_of_nonpos_left (one_div_le_one_div_of_le hal hau) hbl
  have h2 : bl * (1 / al) ≤ bu * (1 / au) := by
    have step : bl * (1 / al) ≤ bu * (1 / al) :=
      mul_le_mul_of_nonneg_right hblbu (by positivity)
    have step2 : bu * (1 / al) ≤ bu * (1 / au) :=
      mul_le_mul_of_nonpos_left (one_div_le_one_div_of_le hal hau) hbu
    linarith
  have h3 : bl * (1 / al) ≤ bu * (1 / al) :=
    mul_le_mul_of_nonneg_right hblbu (by positivity)
  rw [min_eq_right h1, min_eq_left (le_min h2 h3)]
  ring

lemma max_quotients_nonpos (bl bu al au : ℚ) (hbl : bl ≤ 0) (hbu : bu ≤ 0)
    (hblbu : bl ≤ bu) (hal : 0 < al) (hau : al ≤ au) :
    max (max (bl * (1 / au)) (bl * (1 / al)))
      (max (bu * (1 / au)) (bu * (1 / al))) = bu / au := by
  have hau_pos : 0 < au := lt_of_lt_of_le hal hau
  have h1 : bl * (1 / au) ≤ bu * (1 / au) :=
    mul_le_mul_of_nonneg_right hblbu (le_of_lt (one_div_pos.mpr hau_pos))
  have h2 : bl * (1 / al) ≤ bu * (1 / au) := by
    have step : bl * (1 / al) ≤ bu * (1 / al) :=
      mul_le_mul_of_nonneg_right hblbu (by positivity)
    have step2 : bu * (1 / al) ≤ bu * (1 / au) :=
      mul_le_mul_of_nonpos_left (one_div_le_one_div_of_le hal hau) hbu
    linarith
  have h3 : bu * (1 / al) ≤ bu * (1 / au) :=
    mul_le_mul_of_nonpos_left (one_div_le_one_div_of_le hal hau) hbu
  rw [max_eq_left h3, max_comm, max_eq_left (max_le h1 h2)]
  ring

/-- The `1 x 1` base case for a nonpositive right-hand side. -/
theorem iga_endpoints_one_nonpos {A : Fin 1 → Fin 1 → Interval} {b : Fin 1 → Interval}
    (proper : ∀ i j, (A i j).IsProper)
    (rhs_proper : (b 0).IsProper)
    (pivot_pos : 0 < (A 0 0).lower)
    (rhs_upper_nonpos : (b 0).upper ≤ 0)
    {lowerPoint upperPoint : Vector 1}
    (lower_solves : matVec (lowerBoundary A) lowerPoint = fun i => (b i).lower)
    (upper_solves : matVec (upperBoundary A) upperPoint = fun i => (b i).upper) :
    (iga 0 A b 0).lower = lowerPoint 0 ∧ (iga 0 A b 0).upper = upperPoint 0 := by
  have alpha_proper : (A 0 0).IsProper := proper 0 0
  have alpha_upper_pos : 0 < (A 0 0).upper := lt_of_lt_of_le pivot_pos alpha_proper
  have rhs_lower_nonpos : (b 0).lower ≤ 0 := le_trans rhs_proper rhs_upper_nonpos
  have rhs_lower_le_upper : (b 0).lower ≤ (b 0).upper := rhs_proper
  have lower_product := congrFun lower_solves 0
  have upper_product := congrFun upper_solves 0
  rw [matVec, Fin.sum_univ_one] at lower_product upper_product
  have lower_value : lowerPoint 0 = (b 0).lower / (A 0 0).lower := by
    rw [eq_div_iff (ne_of_gt pivot_pos), mul_comm]
    exact lower_product
  have upper_value : upperPoint 0 = (b 0).upper / (A 0 0).upper := by
    rw [eq_div_iff (ne_of_gt alpha_upper_pos), mul_comm]
    exact upper_product
  constructor
  · show (irMul (b 0) (reciprocal (A 0 0))).lower = lowerPoint 0
    rw [lower_value]
    show standardLower (b 0) (reciprocal (A 0 0)) = (b 0).lower / (A 0 0).lower
    unfold standardLower reciprocal
    exact min_quotients_nonpos _ _ _ _ rhs_lower_nonpos rhs_upper_nonpos
      rhs_lower_le_upper pivot_pos alpha_proper
  · show (irMul (b 0) (reciprocal (A 0 0))).upper = upperPoint 0
    rw [upper_value]
    show standardUpper (b 0) (reciprocal (A 0 0)) = (b 0).upper / (A 0 0).upper
    unfold standardUpper reciprocal
    exact max_quotients_nonpos _ _ _ _ rhs_lower_nonpos rhs_upper_nonpos
      rhs_lower_le_upper pivot_pos alpha_proper

/-- The interval Gauss result is a proper interval at every index. -/
lemma iga_proper : ∀ (n : Nat)
    (A : Fin (n + 1) → Fin (n + 1) → Interval)
    (b : Fin (n + 1) → Interval),
    (∀ i j, (A i j).IsProper) →
    (∀ j, (b j).IsProper) →
    ∀ i, (iga n A b i).IsProper := by
  intro n
  induction n with
  | zero =>
      intro A b proper rhs_proper i
      exact irMul_proper_le _ _
  | succ n ih =>
      intro A b proper rhs_proper i
      let S : Fin (n + 1) → Fin (n + 1) → Interval := intervalSchur A
      let b' : Fin (n + 1) → Interval := igaTail A b
      have properS : ∀ i j, (S i j).IsProper := by
        intro i j
        exact sub_proper (proper i.succ j.succ) (irMul_proper_le _ _)
      have rhs_proper' : ∀ j, (b' j).IsProper := by
        intro j
        exact sub_proper (rhs_proper j.succ) (irMul_proper_le _ _)
      have tail_proper := ih S b' properS rhs_proper'
      refine Fin.cases ?_ ?_ i
      · rw [iga_succ_zero]
        exact irMul_proper_le _ _
      · intro j
        rw [iga_succ_succ]
        exact tail_proper j

/-- The upper signs of the interval Schur complement stay nonpositive. -/
lemma z_matrix_intervalSchur {n : Nat}
    (A : Fin (n + 1) → Fin (n + 1) → Interval)
    (proper : ∀ i j, (A i j).IsProper)
    (lower_criterion : IsMMatrix (lowerBoundary A))
    (z_matrix : ∀ i j, i ≠ j → (A i j).upper ≤ 0) :
    ∀ i j, i ≠ j → (intervalSchur A i j).upper ≤ 0 := by
  intro i j different
  have alpha_proper : (A 0 0).IsProper := proper 0 0
  have matrix_upper : (A i.succ j.succ).upper ≤ 0 :=
    z_matrix i.succ j.succ (fun equal => different (Fin.succ_injective _ equal))
  have p_upper : (A i.succ 0).upper ≤ 0 := z_matrix i.succ 0 (Fin.succ_ne_zero i)
  have q_upper : (A 0 j.succ).upper ≤ 0 :=
    z_matrix 0 j.succ (Ne.symm (Fin.succ_ne_zero j))
  have inner_upper : (irMul (A i.succ 0) (reciprocal (A 0 0))).upper ≤ 0 := by
    have hrecip_lower_pos : 0 < (reciprocal (A 0 0)).lower := by
      show 0 < 1 / (A 0 0).upper
      exact div_pos zero_lt_one (lt_of_lt_of_le (matrix_pivot_positive lower_criterion) alpha_proper)
    rw [irMul_eq_krMul (proper i.succ 0) (reciprocal_proper alpha_proper
        (Or.inl ⟨matrix_pivot_positive lower_criterion,
          lt_of_lt_of_le (matrix_pivot_positive lower_criterion) alpha_proper⟩)),
      krMul_upper_of_nonpos (proper i.succ 0) p_upper]
    rw [max_eq_right (mul_nonpos_of_nonpos_of_nonneg
          (le_trans (proper i.succ 0) p_upper) (le_of_lt hrecip_lower_pos)),
      max_eq_left (mul_nonneg (neg_nonneg.mpr p_upper) (le_of_lt hrecip_lower_pos))]
    nlinarith [hrecip_lower_pos, p_upper]
  have hinner_proper : (irMul (A i.succ 0) (reciprocal (A 0 0))).IsProper :=
    irMul_proper_le _ _
  have hq_proper : (A 0 j.succ).IsProper := proper 0 j.succ
  have product_lower_nonneg :
      0 ≤ (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (A 0 j.succ)).lower := by
    rw [irMul_eq_krMul hinner_proper hq_proper]
    exact krMul_lower_nonneg_of_nonpos hinner_proper inner_upper q_upper
  show (sub (A i.succ j.succ)
    (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (A 0 j.succ))).upper ≤ 0
  show (A i.succ j.succ).upper -
    (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (A 0 j.succ)).lower ≤ 0
  linarith

/-- For a nonpositive right-hand side, the interval Gauss endpoints solve the
lower-boundary system in the lower endpoint and the upper-boundary system in
the upper endpoint. -/
theorem iga_endpoints_nonpos : ∀ (n : Nat)
    (A : Fin (n + 1) → Fin (n + 1) → Interval)
    (b : Fin (n + 1) → Interval),
    (∀ i j, (A i j).IsProper) →
    (∀ j, (b j).IsProper) →
    (∀ j, (b j).upper ≤ 0) →
    IsMMatrix (lowerBoundary A) →
    IsMMatrix (upperBoundary A) →
    (∀ i j, i ≠ j → (A i j).upper ≤ 0) →
    ∀ (lowerPoint upperPoint : Vector (n + 1)),
      matVec (lowerBoundary A) lowerPoint = (fun i => (b i).lower) →
      matVec (upperBoundary A) upperPoint = (fun i => (b i).upper) →
      ∀ i, (iga n A b i).lower = lowerPoint i ∧
        (iga n A b i).upper = upperPoint i := by
  intro n
  induction n with
  | zero =>
      intro A b proper rhs_proper rhs_upper_nonpos lower_criterion upper_criterion
        z_matrix lowerPoint upperPoint lower_solves upper_solves i
      have pivot_pos : 0 < (A 0 0).lower := matrix_pivot_positive lower_criterion
      have base := iga_endpoints_one_nonpos proper (rhs_proper 0) pivot_pos
        (rhs_upper_nonpos 0) lower_solves upper_solves
      fin_cases i
      exact base
  | succ n ih =>
      intro A b proper rhs_proper rhs_upper_nonpos lower_criterion upper_criterion
        z_matrix lowerPoint upperPoint lower_solves upper_solves
      let S : Fin (n + 1) → Fin (n + 1) → Interval := intervalSchur A
      let b' : Fin (n + 1) → Interval := igaTail A b
      have alpha_pos : 0 < (A 0 0).lower := matrix_pivot_positive lower_criterion
      have alpha_proper : (A 0 0).IsProper := proper 0 0
      have alpha_upper_pos : 0 < (A 0 0).upper := lt_of_lt_of_le alpha_pos alpha_proper
      have pivot : avoidsZero (A 0 0) := Or.inl ⟨alpha_pos, alpha_upper_pos⟩
      have hrecip : (reciprocal (A 0 0)).IsProper := reciprocal_proper alpha_proper pivot
      have rhs_lower_nonpos : ∀ j, (b j).lower ≤ 0 :=
        fun j => le_trans (rhs_proper j) (rhs_upper_nonpos j)
      have properS : ∀ i j, (S i j).IsProper := by
        intro i j
        exact sub_proper (proper i.succ j.succ) (irMul_proper_le _ _)
      have rhs_proper' : ∀ j, (b' j).IsProper := by
        intro j
        exact sub_proper (rhs_proper j.succ) (irMul_proper_le _ _)
      have boundaryS : lowerBoundary S = pointSchur (lowerBoundary A) := by
        funext i j
        exact lowerBoundary_intervalSchur A proper lower_criterion z_matrix i j
      have boundaryUpperS : upperBoundary S = pointSchur (upperBoundary A) := by
        funext i j
        exact upperBoundary_intervalSchur A proper lower_criterion z_matrix i j
      have lower_criterionS : IsMMatrix (lowerBoundary S) := by
        rw [boundaryS]
        exact mMatrix_schur lower_criterion
      have upper_criterionS : IsMMatrix (upperBoundary S) := by
        rw [boundaryUpperS]
        exact mMatrix_schur upper_criterion
      have z_matrixS : ∀ i j, i ≠ j → (S i j).upper ≤ 0 :=
        z_matrix_intervalSchur A proper lower_criterion z_matrix
      have product_lower_nonneg : ∀ i : Fin (n + 1),
          0 ≤ (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0)).lower := by
        intro i
        have p_upper : (A i.succ 0).upper ≤ 0 := z_matrix i.succ 0 (Fin.succ_ne_zero i)
        rw [product_lower_of_nonpos (proper i.succ 0) alpha_proper (rhs_proper 0)
          p_upper alpha_pos (rhs_upper_nonpos 0)]
        exact mul_nonneg_of_nonpos_of_nonpos
          (mul_nonpos_of_nonpos_of_nonneg p_upper
            (le_of_lt (one_div_pos.mpr alpha_upper_pos)))
          (rhs_upper_nonpos 0)
      have rhs_upper_nonpos' : ∀ j, (b' j).upper ≤ 0 := by
        intro j
        show (sub (b j.succ)
          (irMul (irMul (A j.succ 0) (reciprocal (A 0 0))) (b 0))).upper ≤ 0
        show (b j.succ).upper -
          (irMul (irMul (A j.succ 0) (reciprocal (A 0 0))) (b 0)).lower ≤ 0
        linarith [rhs_upper_nonpos j.succ, product_lower_nonneg j]
      have tail_lower : ∀ i, (b' i).lower =
          (b i.succ).lower - (lowerBoundary A i.succ 0) *
            (lowerBoundary A 0 0)⁻¹ * (b 0).lower := by
        intro i
        show (sub (b i.succ)
          (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0))).lower = _
        rw [show (sub (b i.succ)
          (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0))).lower =
            (b i.succ).lower -
              (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0)).upper from rfl]
        have p_upper : (A i.succ 0).upper ≤ 0 := z_matrix i.succ 0 (Fin.succ_ne_zero i)
        rw [product_upper_eq (proper i.succ 0) alpha_proper (rhs_proper 0)
          p_upper alpha_pos (rhs_lower_nonpos 0)]
        show (b i.succ).lower - (A i.succ 0).lower * (1 / (A 0 0).lower) * (b 0).lower =
          (b i.succ).lower - (A i.succ 0).lower * ((A 0 0).lower)⁻¹ * (b 0).lower
        rw [one_div]
      have tail_upper : ∀ i, (b' i).upper =
          (b i.succ).upper - (upperBoundary A i.succ 0) *
            (upperBoundary A 0 0)⁻¹ * (b 0).upper := by
        intro i
        show (sub (b i.succ)
          (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0))).upper = _
        rw [show (sub (b i.succ)
          (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0))).upper =
            (b i.succ).upper -
              (irMul (irMul (A i.succ 0) (reciprocal (A 0 0))) (b 0)).lower from rfl]
        have p_upper : (A i.succ 0).upper ≤ 0 := z_matrix i.succ 0 (Fin.succ_ne_zero i)
        rw [product_lower_of_nonpos (proper i.succ 0) alpha_proper (rhs_proper 0)
          p_upper alpha_pos (rhs_upper_nonpos 0)]
        show (b i.succ).upper - (A i.succ 0).upper * (1 / (A 0 0).upper) * (b 0).upper =
          (b i.succ).upper - (A i.succ 0).upper * ((A 0 0).upper)⁻¹ * (b 0).upper
        rw [one_div]
      have lower_solves' : matVec (lowerBoundary S) (fun j => lowerPoint j.succ) =
          fun i => (b' i).lower := by
        funext i
        rw [boundaryS]
        rw [tail_lower i]
        exact pointSchur_mulVec_tail (lowerBoundary A)
          (fun i => (b i).lower) lowerPoint (ne_of_gt alpha_pos) lower_solves i
      have upper_solves' : matVec (upperBoundary S) (fun j => upperPoint j.succ) =
          fun i => (b' i).upper := by
        funext i
        rw [boundaryUpperS]
        rw [tail_upper i]
        exact pointSchur_mulVec_tail (upperBoundary A)
          (fun i => (b i).upper) upperPoint (ne_of_gt alpha_upper_pos) upper_solves i
      have tail := ih S b' properS rhs_proper' rhs_upper_nonpos' lower_criterionS
        upper_criterionS z_matrixS (fun j => lowerPoint j.succ)
        (fun j => upperPoint j.succ) lower_solves' upper_solves'
      have rest_lower : ∀ j : Fin (n + 1), (igaRest A b j).lower = lowerPoint j.succ := by
        intro j
        show (iga n S b' j).lower = _
        rw [(tail j).1]
      have rest_upper : ∀ j : Fin (n + 1), (igaRest A b j).upper = upperPoint j.succ := by
        intro j
        show (iga n S b' j).upper = _
        rw [(tail j).2]
      have rest_proper : ∀ j : Fin (n + 1), (igaRest A b j).IsProper := by
        intro j
        exact iga_proper n S b' properS rhs_proper' j
      have lower_nonpos : ∀ j : Fin (n + 1), lowerPoint j.succ ≤ 0 := by
        intro j
        exact matVec_nonpos_of_MMatrix lower_criterionS
          (fun k => le_trans (rhs_proper' k) (rhs_upper_nonpos' k)) lower_solves' j
      have upper_nonpos : ∀ j : Fin (n + 1), upperPoint j.succ ≤ 0 := by
        intro j
        exact matVec_nonpos_of_MMatrix upper_criterionS
          (fun k => rhs_upper_nonpos' k) upper_solves' j
      have tail_lower_nonpos : ∀ j : Fin (n + 1), (igaRest A b j).lower ≤ 0 := by
        intro j
        rw [rest_lower j]
        exact lower_nonpos j
      have tail_upper_nonpos : ∀ j : Fin (n + 1), (igaRest A b j).upper ≤ 0 := by
        intro j
        rw [rest_upper j]
        exact upper_nonpos j
      have A0j_lower : ∀ j : Fin (n + 1), (A 0 j.succ).lower ≤ 0 := by
        intro j
        exact le_trans (proper 0 j.succ) (z_matrix 0 j.succ (Ne.symm (Fin.succ_ne_zero j)))
      have A0j_upper : ∀ j : Fin (n + 1), (A 0 j.succ).upper ≤ 0 := by
        intro j
        exact z_matrix 0 j.succ (Ne.symm (Fin.succ_ne_zero j))
      have sum_lower : (sumInterval Finset.univ
          (fun j => irMul (A 0 j.succ) (igaRest A b j))).lower =
          ∑ j, (A 0 j.succ).upper * (igaRest A b j).upper :=
        sumInterval_irMul_lower_of_nonpos_of_nonpos _ _
          (fun j => proper 0 j.succ) A0j_upper rest_proper tail_upper_nonpos
      have sum_upper : (sumInterval Finset.univ
          (fun j => irMul (A 0 j.succ) (igaRest A b j))).upper =
          ∑ j, (A 0 j.succ).lower * (igaRest A b j).lower :=
        sumInterval_irMul_upper_of_nonpos_of_nonpos _ _
          (fun j => proper 0 j.succ) A0j_upper rest_proper tail_upper_nonpos
      have row_lower := congrFun lower_solves 0
      rw [matVec, Fin.sum_univ_succ] at row_lower
      change (A 0 0).lower * lowerPoint 0 +
        ∑ j : Fin (n + 1), (A 0 j.succ).lower * lowerPoint j.succ = (b 0).lower at row_lower
      have row_upper := congrFun upper_solves 0
      rw [matVec, Fin.sum_univ_succ] at row_upper
      change (A 0 0).upper * upperPoint 0 +
        ∑ j : Fin (n + 1), (A 0 j.succ).upper * upperPoint j.succ = (b 0).upper at row_upper
      have head_lower : (igaHead A b).lower = lowerPoint 0 := by
        show (irMul (sub (b 0) (sumInterval Finset.univ
          (fun j => irMul (A 0 j.succ) (igaRest A b j)))) (reciprocal (A 0 0))).lower = _
        have y_lower : (sub (b 0) (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j)))).lower =
            (b 0).lower - ∑ j : Fin (n + 1), (A 0 j.succ).lower * lowerPoint j.succ := by
          show (b 0).lower - (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j))).upper = _
          rw [sum_upper]
          congr 1
          exact Finset.sum_congr rfl (fun (j : Fin (n + 1)) _ => by rw [rest_lower j])
        have y_upper : (sub (b 0) (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j)))).upper =
            (b 0).upper - ∑ j : Fin (n + 1), (A 0 j.succ).upper * upperPoint j.succ := by
          show (b 0).upper - (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j))).lower = _
          rw [sum_lower]
          congr 1
          exact Finset.sum_congr rfl (fun (j : Fin (n + 1)) _ => by rw [rest_upper j])
        have y_lower_nonpos : (sub (b 0) (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j)))).lower ≤ 0 := by
          rw [y_lower]
          have sum_nonneg : 0 ≤ ∑ j : Fin (n + 1), (A 0 j.succ).lower * lowerPoint j.succ :=
            Finset.sum_nonneg (fun j _ =>
              mul_nonneg_of_nonpos_of_nonpos (A0j_lower j) (lower_nonpos j))
          linarith [rhs_lower_nonpos 0]
        have y_upper_nonpos : (sub (b 0) (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j)))).upper ≤ 0 := by
          rw [y_upper]
          have sum_nonneg : 0 ≤ ∑ j : Fin (n + 1), (A 0 j.succ).upper * upperPoint j.succ :=
            Finset.sum_nonneg (fun j _ =>
              mul_nonneg_of_nonpos_of_nonpos (A0j_upper j) (upper_nonpos j))
          linarith [rhs_upper_nonpos 0]
        have y_proper : (sub (b 0) (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j)))).IsProper := by
          exact sub_proper (rhs_proper 0) (by
            show (∑ j : Fin (n + 1), (irMul (A 0 j.succ) (igaRest A b j)).lower) ≤
              ∑ j : Fin (n + 1), (irMul (A 0 j.succ) (igaRest A b j)).upper
            exact Finset.sum_le_sum (fun j _ => irMul_proper_le _ _))
        show standardLower (sub (b 0) (sumInterval Finset.univ
          (fun j => irMul (A 0 j.succ) (igaRest A b j)))) (reciprocal (A 0 0)) = _
        unfold standardLower reciprocal
        rw [min_quotients_nonpos _ _ _ _ y_lower_nonpos y_upper_nonpos y_proper
          alpha_pos alpha_proper]
        rw [y_lower, div_eq_iff (ne_of_gt alpha_pos)]
        linarith [row_lower]
      have head_upper : (igaHead A b).upper = upperPoint 0 := by
        show (irMul (sub (b 0) (sumInterval Finset.univ
          (fun j => irMul (A 0 j.succ) (igaRest A b j)))) (reciprocal (A 0 0))).upper = _
        have y_lower : (sub (b 0) (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j)))).lower =
            (b 0).lower - ∑ j : Fin (n + 1), (A 0 j.succ).lower * lowerPoint j.succ := by
          show (b 0).lower - (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j))).upper = _
          rw [sum_upper]
          congr 1
          exact Finset.sum_congr rfl (fun (j : Fin (n + 1)) _ => by rw [rest_lower j])
        have y_upper : (sub (b 0) (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j)))).upper =
            (b 0).upper - ∑ j : Fin (n + 1), (A 0 j.succ).upper * upperPoint j.succ := by
          show (b 0).upper - (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j))).lower = _
          rw [sum_lower]
          congr 1
          exact Finset.sum_congr rfl (fun (j : Fin (n + 1)) _ => by rw [rest_upper j])
        have y_lower_nonpos : (sub (b 0) (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j)))).lower ≤ 0 := by
          rw [y_lower]
          have sum_nonneg : 0 ≤ ∑ j : Fin (n + 1), (A 0 j.succ).lower * lowerPoint j.succ :=
            Finset.sum_nonneg (fun j _ =>
              mul_nonneg_of_nonpos_of_nonpos (A0j_lower j) (lower_nonpos j))
          linarith [rhs_lower_nonpos 0]
        have y_upper_nonpos : (sub (b 0) (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j)))).upper ≤ 0 := by
          rw [y_upper]
          have sum_nonneg : 0 ≤ ∑ j : Fin (n + 1), (A 0 j.succ).upper * upperPoint j.succ :=
            Finset.sum_nonneg (fun j _ =>
              mul_nonneg_of_nonpos_of_nonpos (A0j_upper j) (upper_nonpos j))
          linarith [rhs_upper_nonpos 0]
        have y_proper : (sub (b 0) (sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ) (igaRest A b j)))).IsProper := by
          exact sub_proper (rhs_proper 0) (by
            show (∑ j : Fin (n + 1), (irMul (A 0 j.succ) (igaRest A b j)).lower) ≤
              ∑ j : Fin (n + 1), (irMul (A 0 j.succ) (igaRest A b j)).upper
            exact Finset.sum_le_sum (fun j _ => irMul_proper_le _ _))
        show standardUpper (sub (b 0) (sumInterval Finset.univ
          (fun j => irMul (A 0 j.succ) (igaRest A b j)))) (reciprocal (A 0 0)) = _
        unfold standardUpper reciprocal
        rw [max_quotients_nonpos _ _ _ _ y_lower_nonpos y_upper_nonpos y_proper
          alpha_pos alpha_proper]
        rw [y_upper, div_eq_iff (ne_of_gt alpha_upper_pos)]
        linarith [row_upper]
      intro i
      refine Fin.cases ?_ ?_ i
      · rw [iga_succ_zero]
        exact ⟨head_lower, head_upper⟩
      · intro j
        rw [iga_succ_succ]
        exact tail j

lemma neg_proper {x : Interval} (hx : x.IsProper) : (neg x).IsProper := by
  have hx' : x.lower ≤ x.upper := hx
  show -x.upper ≤ -x.lower
  linarith

lemma irMul_neg_left (x y : Interval) :
    irMul (neg x) y = neg (irMul x y) := by
  apply Interval.ext
  · show standardLower (neg x) y = -(standardUpper x y)
    unfold standardLower standardUpper neg
    simp only [neg_mul, min_neg_neg, max_neg_neg]
    congr 1
    ac_rfl
  · show standardUpper (neg x) y = -(standardLower x y)
    unfold standardLower standardUpper neg
    simp only [neg_mul, min_neg_neg, max_neg_neg]
    congr 1
    ac_rfl

lemma irMul_neg_right (x y : Interval) :
    irMul x (neg y) = neg (irMul x y) := by
  apply Interval.ext
  · show standardLower x (neg y) = -(standardUpper x y)
    unfold standardLower standardUpper neg
    simp only [mul_neg, min_neg_neg, max_neg_neg]
    congr 1
    ac_rfl
  · show standardUpper x (neg y) = -(standardLower x y)
    unfold standardLower standardUpper neg
    simp only [mul_neg, min_neg_neg, max_neg_neg]
    congr 1
    ac_rfl

lemma sumInterval_neg {ι : Type} (s : Finset ι) (family : ι → Interval) :
    sumInterval s (fun i => neg (family i)) = neg (sumInterval s family) := by
  apply Interval.ext
  · show (∑ i ∈ s, -(family i).upper) = -(∑ i ∈ s, (family i).upper)
    rw [Finset.sum_neg_distrib]
  · show (∑ i ∈ s, -(family i).lower) = -(∑ i ∈ s, (family i).lower)
    rw [Finset.sum_neg_distrib]

lemma sub_neg_neg (x y : Interval) : sub (neg x) (neg y) = neg (sub x y) := by
  apply Interval.ext
  · show -x.upper - -y.lower = -(x.upper - y.lower)
    ring
  · show -x.lower - -y.upper = -(x.lower - y.upper)
    ring

lemma iga_neg_rhs : ∀ (n : Nat)
    (A : Fin (n + 1) → Fin (n + 1) → Interval)
    (b : Fin (n + 1) → Interval),
    iga n A (fun i => neg (b i)) = fun i => neg (iga n A b i) := by
  intro n
  induction n with
  | zero =>
      intro A b
      funext i
      fin_cases i
      exact irMul_neg_left (b 0) (reciprocal (A 0 0))
  | succ n ih =>
      intro A b
      have tail_neg : igaTail A (fun i => neg (b i)) =
          fun i => neg (igaTail A b i) := by
        funext j
        show sub (neg (b j.succ)) (irMul (irMul (A j.succ 0) (reciprocal (A 0 0))) (neg (b 0))) =
          neg (sub (b j.succ) (irMul (irMul (A j.succ 0) (reciprocal (A 0 0))) (b 0)))
        rw [irMul_neg_right, sub_neg_neg]
      funext i
      refine Fin.cases ?_ ?_ i
      · rw [iga_succ_zero, iga_succ_zero]
        unfold igaHead igaRest
        rw [tail_neg]
        rw [ih (intervalSchur A) (igaTail A b)]
        have sum_neg : sumInterval Finset.univ
            (fun j => irMul (A 0 j.succ)
              (neg (iga n (intervalSchur A) (igaTail A b) j))) =
            neg (sumInterval Finset.univ
              (fun j => irMul (A 0 j.succ) (iga n (intervalSchur A) (igaTail A b) j))) := by
          rw [show (fun j => irMul (A 0 j.succ)
              (neg (iga n (intervalSchur A) (igaTail A b) j))) =
              fun j => neg (irMul (A 0 j.succ)
                (iga n (intervalSchur A) (igaTail A b) j)) by
            funext j
            rw [irMul_neg_right]]
          exact sumInterval_neg Finset.univ _
        rw [sum_neg, sub_neg_neg, irMul_neg_left]
      · intro j
        rw [iga_succ_succ, iga_succ_succ]
        change iga n (intervalSchur A) (igaTail A (fun i => neg (b i))) j =
          (iga n (intervalSchur A) (igaTail A b) j).neg
        rw [tail_neg]
        exact congrFun (ih (intervalSchur A) (igaTail A b)) j

lemma matVec_neg {m : Nat} (matrix : Matrix m) (vector : Vector m) :
    matVec matrix (fun i => -vector i) = fun i => -matVec matrix vector i := by
  funext i
  rw [matVec, matVec]
  have regroup : (∑ j, matrix i j * -vector j) =
      ∑ j, -(matrix i j * vector j) := by
    apply Finset.sum_congr rfl
    intro j _
    ring
  rw [regroup, Finset.sum_neg_distrib]

/-- For a nonnegative right-hand side, the interval Gauss lower endpoint solves
the upper-boundary system and the upper endpoint the lower-boundary system. -/
theorem iga_endpoints_nonneg : ∀ (n : Nat)
    (A : Fin (n + 1) → Fin (n + 1) → Interval)
    (b : Fin (n + 1) → Interval),
    (∀ i j, (A i j).IsProper) →
    (∀ j, (b j).IsProper) →
    (∀ j, 0 ≤ (b j).lower) →
    IsMMatrix (lowerBoundary A) →
    IsMMatrix (upperBoundary A) →
    (∀ i j, i ≠ j → (A i j).upper ≤ 0) →
    ∀ (lowerPoint upperPoint : Vector (n + 1)),
      matVec (upperBoundary A) lowerPoint = (fun i => (b i).lower) →
      matVec (lowerBoundary A) upperPoint = (fun i => (b i).upper) →
      ∀ i, (iga n A b i).lower = lowerPoint i ∧
        (iga n A b i).upper = upperPoint i := by
  intro n A b proper rhs_proper rhs_lower_nonneg lower_criterion upper_criterion
    z_matrix lowerPoint upperPoint lower_solves upper_solves
  have rhs_proper_neg : ∀ j, (neg (b j)).IsProper :=
    fun j => neg_proper (rhs_proper j)
  have rhs_upper_nonpos_neg : ∀ j, (neg (b j)).upper ≤ 0 := by
    intro j
    show -(b j).lower ≤ 0
    linarith [rhs_lower_nonneg j]
  have lower_solves_neg : matVec (lowerBoundary A) (fun i => -upperPoint i) =
      fun i => (neg (b i)).lower := by
    rw [matVec_neg]
    funext i
    change -matVec (lowerBoundary A) upperPoint i = -(b i).upper
    rw [congrFun upper_solves i]
  have upper_solves_neg : matVec (upperBoundary A) (fun i => -lowerPoint i) =
      fun i => (neg (b i)).upper := by
    rw [matVec_neg]
    funext i
    change -matVec (upperBoundary A) lowerPoint i = -(b i).lower
    rw [congrFun lower_solves i]
  have mirrored := iga_endpoints_nonpos n A (fun i => neg (b i)) proper rhs_proper_neg
    rhs_upper_nonpos_neg lower_criterion upper_criterion z_matrix
    (fun i => -upperPoint i) (fun i => -lowerPoint i) lower_solves_neg upper_solves_neg
  have symmetry := congrFun (iga_neg_rhs n A b)
  intro i
  have neg_lower := (mirrored i).1
  have neg_upper := (mirrored i).2
  have sym := symmetry i
  show (iga n A b i).lower = lowerPoint i ∧ (iga n A b i).upper = upperPoint i
  have hlower : (neg (iga n A b i)).lower = -(iga n A b i).upper := rfl
  have hupper : (neg (iga n A b i)).upper = -(iga n A b i).lower := rfl
  rw [sym] at neg_lower neg_upper
  constructor <;> linarith



end AlefeldSchur

end IntvalpyKernel
