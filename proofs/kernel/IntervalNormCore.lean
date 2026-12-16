import kernel.Basic
import kernel.KRMultiplication

/-!
Book §2.3: the magnitude of an interval and monotonicity of the sup-norm of a
finite nonempty family of intervals under inclusion.

The statements are over finite rational endpoints only. They do not assert
compiled arithmetic, binary64, matrix norm submultiplicativity, solution-set
enclosure or any IEEE-754 property.
-/

namespace IntvalpyKernel

namespace IntervalNormCore

open _root_.IntvalpyKernel.Interval

open BigOperators

set_option maxHeartbeats 800000

/-- Magnitude of an interval: `max(|lower|, |upper|)`, as in book §2.3. -/
def mag (interval : Interval) : ℚ :=
  max |interval.lower| |interval.upper|

/-- Sup-norm of a nonempty finite family of intervals, by recursion on the
index bound. -/
def normInf : {n : Nat} → (Fin (n + 1) → Interval) → ℚ
  | 0, vector => mag (vector 0)
  | _n + 1, vector =>
      max (mag (vector 0)) (normInf (fun index => vector index.succ))

/-- Inclusion of a proper interval cannot decrease its magnitude. -/
theorem mag_monotone {inner outer : Interval}
    (hproper : inner.IsProper) (hincluded : Included inner outer) :
    mag inner ≤ mag outer := by
  have hlow : |inner.lower| ≤ mag outer := by
    rw [abs_le]
    constructor
    · have h1 : outer.lower ≤ inner.lower := hincluded.1
      have h2 : -|outer.lower| ≤ outer.lower := neg_abs_le _
      have h3 : -mag outer ≤ -|outer.lower| := by
        have h4 : |outer.lower| ≤ mag outer := le_max_left _ _
        linarith
      linarith
    · have h1 : inner.lower ≤ inner.upper := hproper
      have h2 : inner.upper ≤ outer.upper := hincluded.2
      have h3 : outer.upper ≤ |outer.upper| := le_abs_self _
      have h4 : |outer.upper| ≤ mag outer := le_max_right _ _
      linarith
  have hhigh : |inner.upper| ≤ mag outer := by
    rw [abs_le]
    constructor
    · have h1 : inner.lower ≤ inner.upper := hproper
      have h2 : outer.lower ≤ inner.lower := hincluded.1
      have h3 : -|outer.lower| ≤ outer.lower := neg_abs_le _
      have h4 : -mag outer ≤ -|outer.lower| := by
        have h5 : |outer.lower| ≤ mag outer := le_max_left _ _
        linarith
      linarith
    · have h1 : inner.upper ≤ outer.upper := hincluded.2
      have h2 : outer.upper ≤ |outer.upper| := le_abs_self _
      have h3 : |outer.upper| ≤ mag outer := le_max_right _ _
      linarith
  exact max_le hlow hhigh

/-- The sup-norm is monotone under entrywise inclusion of proper intervals. -/
theorem normInf_monotone {n : Nat} (inner outer : Fin (n + 1) → Interval)
    (hproper : ∀ index, (inner index).IsProper)
    (hincluded : ∀ index, Included (inner index) (outer index)) :
    normInf inner ≤ normInf outer := by
  induction n with
  | zero =>
      simpa [normInf] using mag_monotone (hproper 0) (hincluded 0)
  | succ n ih =>
      have h0 : mag (inner 0) ≤ mag (outer 0) :=
        mag_monotone (hproper 0) (hincluded 0)
      have htail :
          normInf (fun index => inner index.succ) ≤
            normInf (fun index => outer index.succ) :=
        ih (fun index => inner index.succ) (fun index => outer index.succ)
          (fun index => hproper index.succ)
          (fun index => hincluded index.succ)
      simpa [normInf] using max_le_max h0 htail

/-- Magnitude is nonnegative. -/
lemma mag_nonneg (interval : Interval) : 0 ≤ mag interval :=
  le_trans (abs_nonneg _) (le_max_left _ _)

/-- The magnitude of a Kaucher sum is subadditive. -/
lemma mag_add_le (left right : Interval) :
    mag (add left right) ≤ mag left + mag right := by
  have h1 : |left.lower + right.lower| ≤ mag left + mag right := by
    calc |left.lower + right.lower| ≤ |left.lower| + |right.lower| := abs_add_le _ _
      _ ≤ mag left + mag right :=
          add_le_add (le_max_left _ _) (le_max_left _ _)
  have h2 : |left.upper + right.upper| ≤ mag left + mag right := by
    calc |left.upper + right.upper| ≤ |left.upper| + |right.upper| := abs_add_le _ _
      _ ≤ mag left + mag right :=
          add_le_add (le_max_right _ _) (le_max_right _ _)
  show max |left.lower + right.lower| |left.upper + right.upper| ≤
    mag left + mag right
  exact max_le h1 h2

/-- The magnitude of the classical product is submultiplicative. -/
lemma mag_irMul_le {left right : Interval} :
    mag (irMul left right) ≤ mag left * mag right := by
  have h1 : |left.lower| ≤ mag left := le_max_left _ _
  have h2 : |left.upper| ≤ mag left := le_max_right _ _
  have h3 : |right.lower| ≤ mag right := le_max_left _ _
  have h4 : |right.upper| ≤ mag right := le_max_right _ _
  have hc1 : |left.lower * right.lower| ≤ mag left * mag right := by
    rw [abs_mul]
    exact mul_le_mul h1 h3 (abs_nonneg _) (mag_nonneg _)
  have hc2 : |left.lower * right.upper| ≤ mag left * mag right := by
    rw [abs_mul]
    exact mul_le_mul h1 h4 (abs_nonneg _) (mag_nonneg _)
  have hc3 : |left.upper * right.lower| ≤ mag left * mag right := by
    rw [abs_mul]
    exact mul_le_mul h2 h3 (abs_nonneg _) (mag_nonneg _)
  have hc4 : |left.upper * right.upper| ≤ mag left * mag right := by
    rw [abs_mul]
    exact mul_le_mul h2 h4 (abs_nonneg _) (mag_nonneg _)
  have hlower : |(irMul left right).lower| ≤ mag left * mag right := by
    show |min (min (left.lower * right.lower) (left.lower * right.upper))
      (min (left.upper * right.lower) (left.upper * right.upper))| ≤ _
    rw [abs_le]
    constructor
    · apply le_min
      · apply le_min
        · exact (abs_le.mp hc1).1
        · exact (abs_le.mp hc2).1
      · apply le_min
        · exact (abs_le.mp hc3).1
        · exact (abs_le.mp hc4).1
    · exact le_trans (le_trans (min_le_left _ _) (min_le_left _ _))
        (abs_le.mp hc1).2
  have hupper : |(irMul left right).upper| ≤ mag left * mag right := by
    show |max (max (left.lower * right.lower) (left.lower * right.upper))
      (max (left.upper * right.lower) (left.upper * right.upper))| ≤ _
    rw [abs_le]
    constructor
    · exact le_trans (abs_le.mp hc1).1
        (le_trans (le_max_left _ _) (le_max_left _ _))
    · apply max_le
      · apply max_le
        · exact (abs_le.mp hc1).2
        · exact (abs_le.mp hc2).2
      · apply max_le
        · exact (abs_le.mp hc3).2
        · exact (abs_le.mp hc4).2
  exact max_le hlower hupper

/-- The magnitude of the Kaucher product of proper intervals is
submultiplicative. -/
lemma mag_krMul_le {left right : Interval} (hleft : left.IsProper)
    (hright : right.IsProper) :
    mag (krMul left right) ≤ mag left * mag right := by
  have hclassical : krMul left right = irMul left right := by
    apply Interval.ext
    · show (krMul left right).lower = (irMul left right).lower
      rw [krMul_lower_eq_standardLower hleft hright]
      rfl
    · show (krMul left right).upper = (irMul left right).upper
      rw [krMul_upper_eq_standardUpper hleft hright]
      rfl
  rw [hclassical]
  exact mag_irMul_le

/-- Endpoint sum of a finite family of intervals. -/
def sumInterval {ι : Type} (s : Finset ι) (family : ι → Interval) : Interval where
  lower := ∑ i ∈ s, (family i).lower
  upper := ∑ i ∈ s, (family i).upper

/-- The magnitude of a finite interval sum is bounded by the sum of magnitudes. -/
lemma mag_sumInterval_le {ι : Type} [DecidableEq ι] (s : Finset ι)
    (family : ι → Interval) :
    mag (sumInterval s family) ≤ ∑ i ∈ s, mag (family i) := by
  induction s using Finset.induction with
  | empty => simp [sumInterval, mag]
  | insert element rest absent induction =>
      rw [Finset.sum_insert absent]
      have hstep : sumInterval (insert element rest) family =
          add (family element) (sumInterval rest family) := by
        apply Interval.ext
        · show (∑ i ∈ insert element rest, (family i).lower) =
              (family element).lower + ∑ i ∈ rest, (family i).lower
          rw [Finset.sum_insert absent]
        · show (∑ i ∈ insert element rest, (family i).upper) =
              (family element).upper + ∑ i ∈ rest, (family i).upper
          rw [Finset.sum_insert absent]
      have h1 : mag (sumInterval (insert element rest) family) ≤
          mag (family element) + mag (sumInterval rest family) := by
        rw [hstep]
        exact mag_add_le _ _
      have h2 : mag (family element) + mag (sumInterval rest family) ≤
          mag (family element) + ∑ i ∈ rest, mag (family i) := by
        linarith [induction]
      exact le_trans h1 h2

/-- Row sum of magnitudes of an interval matrix. -/
def rowMagSum {m n : Nat} (matrix : Fin (m + 1) → Fin (n + 1) → Interval)
    (row : Fin (m + 1)) : ℚ :=
  ∑ column, mag (matrix row column)

/-- Row-sum sup-norm of an interval matrix. -/
def matrixNorm {m n : Nat}
    (matrix : Fin (m + 1) → Fin (n + 1) → Interval) : ℚ :=
  Finset.univ.sup' Finset.univ_nonempty (fun row => rowMagSum matrix row)

lemma rowMagSum_nonneg {m n : Nat}
    (matrix : Fin (m + 1) → Fin (n + 1) → Interval) (row : Fin (m + 1)) :
    0 ≤ rowMagSum matrix row :=
  Finset.sum_nonneg (fun _column _ => mag_nonneg _)

lemma le_matrixNorm {m n : Nat}
    (matrix : Fin (m + 1) → Fin (n + 1) → Interval) (row : Fin (m + 1)) :
    rowMagSum matrix row ≤ matrixNorm matrix :=
  Finset.le_sup' (f := fun row => rowMagSum matrix row) (Finset.mem_univ row)

lemma matrixNorm_le {m n : Nat}
    (matrix : Fin (m + 1) → Fin (n + 1) → Interval) {bound : ℚ}
    (h : ∀ row, rowMagSum matrix row ≤ bound) : matrixNorm matrix ≤ bound := by
  unfold matrixNorm
  exact Finset.sup'_le _ _ (fun row _ => h row)

lemma matrixNorm_nonneg {m n : Nat}
    (matrix : Fin (m + 1) → Fin (n + 1) → Interval) : 0 ≤ matrixNorm matrix :=
  le_trans (rowMagSum_nonneg matrix 0) (le_matrixNorm matrix 0)

lemma le_normInf {n : Nat} (vector : Fin (n + 1) → Interval)
    (index : Fin (n + 1)) : mag (vector index) ≤ normInf vector := by
  induction n with
  | zero =>
      have hindex : index = 0 := Fin.ext (by omega)
      rw [hindex]
      rfl
  | succ n induction =>
      cases index using Fin.cases with
      | zero => exact le_max_left _ _
      | succ index =>
          exact le_trans (induction (fun i => vector i.succ) index)
            (le_max_right _ _)

lemma normInf_nonneg {n : Nat} (vector : Fin (n + 1) → Interval) :
    0 ≤ normInf vector :=
  le_trans (mag_nonneg _) (le_normInf vector 0)

lemma normInf_le {n : Nat} (vector : Fin (n + 1) → Interval) {bound : ℚ}
    (h : ∀ index, mag (vector index) ≤ bound) : normInf vector ≤ bound := by
  induction n with
  | zero => exact h 0
  | succ n induction =>
      exact max_le (h 0) (induction (fun i => vector i.succ)
        (fun index => h index.succ))

/-- Interval matrix-vector product with Kaucher row products. -/
def matVec {m n : Nat} (matrix : Fin (m + 1) → Fin (n + 1) → Interval)
    (vector : Fin (n + 1) → Interval) : Fin (m + 1) → Interval :=
  fun row => sumInterval Finset.univ
    (fun column => krMul (matrix row column) (vector column))

/-- Interval matrix product with Kaucher entry products. -/
def matMul {m n p : Nat}
    (left : Fin (m + 1) → Fin (n + 1) → Interval)
    (right : Fin (n + 1) → Fin (p + 1) → Interval) :
    Fin (m + 1) → Fin (p + 1) → Interval :=
  fun row column => sumInterval Finset.univ
    (fun index => krMul (left row index) (right index column))

/-- Consistency of the interval sup-norms: `||A x|| <= ||A|| ||x||`. -/
theorem normInf_matVec_le {m n : Nat}
    (matrix : Fin (m + 1) → Fin (n + 1) → Interval)
    (vector : Fin (n + 1) → Interval)
    (hmatrix : ∀ row column, (matrix row column).IsProper)
    (hvector : ∀ column, (vector column).IsProper) :
    normInf (matVec matrix vector) ≤ matrixNorm matrix * normInf vector := by
  apply normInf_le
  intro row
  calc mag (matVec matrix vector row)
      ≤ ∑ column, mag (krMul (matrix row column) (vector column)) :=
        mag_sumInterval_le _ _
    _ ≤ ∑ column, mag (matrix row column) * mag (vector column) :=
        Finset.sum_le_sum (fun column _ =>
          mag_krMul_le (hmatrix row column) (hvector column))
    _ ≤ ∑ column, mag (matrix row column) * normInf vector :=
        Finset.sum_le_sum (fun column _ =>
          mul_le_mul_of_nonneg_left (le_normInf vector column) (mag_nonneg _))
    _ = rowMagSum matrix row * normInf vector := by
        rw [← Finset.sum_mul]
        rfl
    _ ≤ matrixNorm matrix * normInf vector :=
        mul_le_mul_of_nonneg_right (le_matrixNorm matrix row)
          (normInf_nonneg vector)

/-- Submultiplicativity of the interval matrix sup-norm. -/
theorem matrixNorm_matMul_le {m n p : Nat}
    (left : Fin (m + 1) → Fin (n + 1) → Interval)
    (right : Fin (n + 1) → Fin (p + 1) → Interval)
    (hleft : ∀ row column, (left row column).IsProper)
    (hright : ∀ row column, (right row column).IsProper) :
    matrixNorm (matMul left right) ≤ matrixNorm left * matrixNorm right := by
  apply matrixNorm_le
  intro row
  calc rowMagSum (matMul left right) row
      = ∑ column, mag (sumInterval Finset.univ
          (fun index => krMul (left row index) (right index column))) := rfl
    _ ≤ ∑ column, ∑ index, mag (krMul (left row index) (right index column)) :=
        Finset.sum_le_sum (fun column _ => mag_sumInterval_le _ _)
    _ ≤ ∑ column, ∑ index, mag (left row index) * mag (right index column) :=
        Finset.sum_le_sum (fun column _ =>
          Finset.sum_le_sum (fun index _ =>
            mag_krMul_le (hleft row index) (hright index column)))
    _ = ∑ index, ∑ column, mag (left row index) * mag (right index column) :=
        Finset.sum_comm
    _ = ∑ index, mag (left row index) * rowMagSum right index := by
        apply Finset.sum_congr rfl
        intro index _
        rw [rowMagSum, Finset.mul_sum]
    _ ≤ ∑ index, mag (left row index) * matrixNorm right :=
        Finset.sum_le_sum (fun index _ =>
          mul_le_mul_of_nonneg_left (le_matrixNorm right index) (mag_nonneg _))
    _ = rowMagSum left row * matrixNorm right := by
        rw [rowMagSum, Finset.sum_mul]
    _ ≤ matrixNorm left * matrixNorm right :=
        mul_le_mul_of_nonneg_right (le_matrixNorm left row)
          (matrixNorm_nonneg right)


end IntervalNormCore

end IntvalpyKernel
