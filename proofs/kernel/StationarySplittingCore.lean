import kernel.MMatrix
import kernel.KrawczykMetricCore

/-!
Book theorem 12.7.1 (stationary one-step splittings, TrnSplit): rational
algebraic core of the convergence criterion.

For an interval matrix `C` the book defines the point matrices
`D = diag(|inv c_11|, ..., |inv c_nn|)`, `L = (|c_ij|)_{i>j}`,
`R = (|c_ij|)_{i<j}` and the iteration matrix `Q = (I − D L)⁻¹ D R`.
The theorem proves convergence of TrnSplit under `ρ(Q) < 1` and states the
sufficient condition (12.81)
` s_i = (1/⟨pro c_ii⟩) (Σ_{j<i} |c_ij| s_j + Σ_{j>i} |c_ij|)`, with `s_i < 1`.

This file machine-checks the rational algebraic core of that criterion,
without any spectral radius:

* the vector `s` of (12.81) is nonnegative for nonnegative data;
* diagonal dominance `⟨pro c_ii⟩ > Σ_{j≠i} |c_ij|` implies `s_i < 1`;
* if `s_i < 1` then every forward-substitution solution
  `w = D L w + D R v` satisfies `|w_i| ≤ M` for every bound `M` of `|v|`,
  i.e. `Q` is a contraction in the max norm.

The spectral-radius criterion `ρ(Q) < 1`, convergence of the KR iteration to
the unique formal solution, the infinite-series error estimate and the
compiled implementation are not claimed.
-/

namespace IntvalpyKernel

namespace StationarySplitting

open BigOperators
open _root_.IntvalpyKernel.KrawczykMetricCore
  (vDist vDist_nonneg vDist_iMatVec_le magMatrix vecNorm_mono idist idist_add_left)
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalMetricCore
open _root_.IntvalpyKernel.IntervalNormCore (mag mag_nonneg)
open _root_.IntvalpyKernel.NeumannRegularity
open _root_.IntvalpyKernel.NeumannRegularity.InitialEstimate
open _root_.IntvalpyKernel.NeumannRegularity.Inverse

set_option maxHeartbeats 800000

variable {n : Nat}

/-- Indices strictly below `i`. -/
def lowerIndices (i : Fin n) : Finset (Fin n) :=
  Finset.univ.filter (fun j => j < i)

/-- Indices strictly above `i`. -/
def upperIndices (i : Fin n) : Finset (Fin n) :=
  Finset.univ.filter (fun j => i < j)

@[simp] lemma mem_lowerIndices {i j : Fin n} : j ∈ lowerIndices i ↔ j < i := by
  simp [lowerIndices]

@[simp] lemma mem_upperIndices {i j : Fin n} : j ∈ upperIndices i ↔ i < j := by
  simp [upperIndices]

lemma upperIndices_disjoint_lowerIndices (i : Fin n) :
    Disjoint (lowerIndices i) (upperIndices i) := by
  rw [Finset.disjoint_left]
  intro j lower upper
  rw [mem_lowerIndices] at lower
  rw [mem_upperIndices] at upper
  exact absurd lower (not_lt.mpr (le_of_lt upper))

lemma filter_ne_eq_lowerIndices_union_upperIndices (i : Fin n) :
    Finset.univ.filter (fun j => j ≠ i) = lowerIndices i ∪ upperIndices i := by
  ext j
  simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_union,
    mem_lowerIndices, mem_upperIndices]
  exact ⟨fun h => lt_or_gt_of_ne h, fun h => by
    rcases h with h | h
    · exact ne_of_lt h
    · exact ne_of_gt h⟩

/-- The vector `s` of (12.81) is nonnegative for nonnegative data. -/
theorem s_nonnegative (d : Fin n → ℚ) (a : Fin n → Fin n → ℚ) (s : Fin n → ℚ)
    (d_nonnegative : ∀ i, 0 ≤ d i)
    (a_nonnegative : ∀ i j, 0 ≤ a i j)
    (s_rec : ∀ i, s i = d i *
      ((∑ j ∈ lowerIndices i, a i j * s j) + ∑ j ∈ upperIndices i, a i j)) :
    ∀ i, 0 ≤ s i := by
  have aux : ∀ (k : Nat) (hk : k < n), 0 ≤ s ⟨k, hk⟩ := by
    intro k
    induction k using Nat.strongRecOn with
    | ind k ih =>
      intro hk
      rw [s_rec ⟨k, hk⟩]
      apply mul_nonneg (d_nonnegative _)
      apply add_nonneg
      · apply Finset.sum_nonneg
        intro j lower
        rw [mem_lowerIndices] at lower
        exact mul_nonneg (a_nonnegative _ _) (ih j.val lower j.isLt)
      · apply Finset.sum_nonneg
        intro j _
        exact a_nonnegative _ _
  intro i
  exact aux i.val i.isLt

/-- The diagonal-dominance condition of theorem 12.7.1 implies the
sufficient condition (12.81), i.e. `s_i < 1`. -/
theorem s_lt_one_of_diagonal_dominance
    (m : Fin n → ℚ) (a : Fin n → Fin n → ℚ) (s : Fin n → ℚ)
    (m_positive : ∀ i, 0 < m i)
    (a_nonnegative : ∀ i j, 0 ≤ a i j)
    (diagonally_dominant : ∀ i,
      (∑ j ∈ Finset.univ.filter (fun j => j ≠ i), a i j) < m i)
    (s_rec : ∀ i, s i = (1 / m i) *
      ((∑ j ∈ lowerIndices i, a i j * s j) + ∑ j ∈ upperIndices i, a i j)) :
    ∀ i, s i < 1 := by
  have aux : ∀ (k : Nat) (hk : k < n), s ⟨k, hk⟩ < 1 := by
    intro k
    induction k using Nat.strongRecOn with
    | ind k ih =>
      intro hk
      let i : Fin n := ⟨k, hk⟩
      have inverse_positive : 0 < 1 / m i := one_div_pos.mpr (m_positive i)
      have lower_bound :
          (∑ j ∈ lowerIndices i, a i j * s j)
            ≤ ∑ j ∈ lowerIndices i, a i j := by
        apply Finset.sum_le_sum
        intro j lower
        rw [mem_lowerIndices] at lower
        exact mul_le_of_le_one_right (a_nonnegative _ _)
          (le_of_lt (ih j.val lower j.isLt))
      have split :
          (∑ j ∈ lowerIndices i, a i j) + (∑ j ∈ upperIndices i, a i j)
            = ∑ j ∈ Finset.univ.filter (fun j => j ≠ i), a i j := by
        rw [← Finset.sum_union (upperIndices_disjoint_lowerIndices i),
          filter_ne_eq_lowerIndices_union_upperIndices]
      calc
        s i = (1 / m i) *
            ((∑ j ∈ lowerIndices i, a i j * s j)
              + ∑ j ∈ upperIndices i, a i j) := s_rec i
        _ ≤ (1 / m i) *
            ((∑ j ∈ lowerIndices i, a i j)
              + ∑ j ∈ upperIndices i, a i j) := by
              apply mul_le_mul_of_nonneg_left _ (le_of_lt inverse_positive)
              exact add_le_add lower_bound (le_refl _)
        _ = (1 / m i) * (∑ j ∈ Finset.univ.filter (fun j => j ≠ i), a i j) := by
              rw [split]
        _ < (1 / m i) * m i :=
              mul_lt_mul_of_pos_left (diagonally_dominant i) inverse_positive
        _ = 1 := one_div_mul_cancel (ne_of_gt (m_positive i))
  intro i
  exact aux i.val i.isLt

/-- Max-norm contraction core of theorem 12.7.1: if the vector `s` of (12.81)
is below one, every forward-substitution solution of `w = D L w + D R v` is
bounded by every bound of `v`. -/
theorem contraction
    (d : Fin n → ℚ) (a : Fin n → Fin n → ℚ) (s v w : Fin n → ℚ) (M : ℚ)
    (d_nonnegative : ∀ i, 0 ≤ d i)
    (a_nonnegative : ∀ i j, 0 ≤ a i j)
    (s_rec : ∀ i, s i = d i *
      ((∑ j ∈ lowerIndices i, a i j * s j) + ∑ j ∈ upperIndices i, a i j))
    (s_lt_one : ∀ i, s i < 1)
    (M_nonnegative : 0 ≤ M)
    (v_bound : ∀ j, |v j| ≤ M)
    (w_rec : ∀ i, w i = d i *
      ((∑ j ∈ lowerIndices i, a i j * w j) + ∑ j ∈ upperIndices i, a i j * v j)) :
    ∀ i, |w i| ≤ M := by
  have key : ∀ i : Fin n, |w i| ≤ s i * M := by
    have aux : ∀ (k : Nat) (hk : k < n), |w ⟨k, hk⟩| ≤ s ⟨k, hk⟩ * M := by
      intro k
      induction k using Nat.strongRecOn with
      | ind k ih =>
        intro hk
        let i : Fin n := ⟨k, hk⟩
        have lower_bound :
            |∑ j ∈ lowerIndices i, a i j * w j|
              ≤ ∑ j ∈ lowerIndices i, a i j * s j * M := by
          calc
            |∑ j ∈ lowerIndices i, a i j * w j|
                ≤ ∑ j ∈ lowerIndices i, |a i j * w j| :=
                  Finset.abs_sum_le_sum_abs _ _
            _ ≤ ∑ j ∈ lowerIndices i, a i j * s j * M := by
                  apply Finset.sum_le_sum
                  intro j lower
                  rw [mem_lowerIndices] at lower
                  rw [abs_mul, abs_of_nonneg (a_nonnegative i j)]
                  calc
                    a i j * |w j| ≤ a i j * (s j * M) :=
                      mul_le_mul_of_nonneg_left (ih j.val lower j.isLt)
                        (a_nonnegative i j)
                    _ = a i j * s j * M := by ring
        have upper_bound :
            |∑ j ∈ upperIndices i, a i j * v j|
              ≤ ∑ j ∈ upperIndices i, a i j * M := by
          calc
            |∑ j ∈ upperIndices i, a i j * v j|
                ≤ ∑ j ∈ upperIndices i, |a i j * v j| :=
                  Finset.abs_sum_le_sum_abs _ _
            _ ≤ ∑ j ∈ upperIndices i, a i j * M := by
                  apply Finset.sum_le_sum
                  intro j _
                  rw [abs_mul, abs_of_nonneg (a_nonnegative i j)]
                  exact mul_le_mul_of_nonneg_left (v_bound j) (a_nonnegative i j)
        have triangle :
            |(∑ j ∈ lowerIndices i, a i j * w j)
                + ∑ j ∈ upperIndices i, a i j * v j|
              ≤ |∑ j ∈ lowerIndices i, a i j * w j|
                + |∑ j ∈ upperIndices i, a i j * v j| := abs_add_le _ _
        calc
          |w i| = |d i * ((∑ j ∈ lowerIndices i, a i j * w j)
              + ∑ j ∈ upperIndices i, a i j * v j)| := by rw [w_rec i]
          _ = d i * |(∑ j ∈ lowerIndices i, a i j * w j)
              + ∑ j ∈ upperIndices i, a i j * v j| := by
                rw [abs_mul, abs_of_nonneg (d_nonnegative i)]
          _ ≤ d i * (|∑ j ∈ lowerIndices i, a i j * w j|
              + |∑ j ∈ upperIndices i, a i j * v j|) :=
                mul_le_mul_of_nonneg_left triangle (d_nonnegative i)
          _ ≤ d i * ((∑ j ∈ lowerIndices i, a i j * s j * M)
              + ∑ j ∈ upperIndices i, a i j * M) :=
                mul_le_mul_of_nonneg_left (add_le_add lower_bound upper_bound)
                  (d_nonnegative i)
          _ = s i * M := by
                rw [← Finset.sum_mul, ← Finset.sum_mul, ← add_mul, ← mul_assoc, s_rec]
    intro i
    exact aux i.val i.isLt
  intro i
  have bound := key i
  have s_le_one : s i ≤ 1 := le_of_lt (s_lt_one i)
  calc
    |w i| ≤ s i * M := bound
    _ ≤ 1 * M := mul_le_mul_of_nonneg_right s_le_one M_nonnegative
    _ = M := one_mul M

/-- One step of the affine interval iteration `x ↦ Γ x + c` of TrnSplit. -/
def affineStep {n : Nat} (matrix : IMatrix n) (rhs : IVector n)
    (vector : IVector n) : IVector n :=
  fun index => Interval.add (iMatVec matrix vector index) (rhs index)

/-- Iterates of the affine interval map. -/
def affineIterate {n : Nat} (matrix : IMatrix n) (rhs : IVector n)
    (start : IVector n) : Nat → IVector n
  | 0 => start
  | k + 1 => affineStep matrix rhs (affineIterate matrix rhs start k)

lemma idist_add_right (base left right : Interval) :
    idist (Interval.add left base) (Interval.add right base) = idist left right := by
  show IntervalMetricCore.dist (Interval.add left base) (Interval.add right base) =
    IntervalMetricCore.dist left right
  unfold IntervalMetricCore.dist Interval.add
  rw [show left.lower + base.lower - (right.lower + base.lower) =
        left.lower - right.lower by ring,
      show left.upper + base.upper - (right.upper + base.upper) =
        left.upper - right.upper by ring]

lemma vDist_affineStep_le {n : Nat} (matrix : IMatrix n) (rhs : IVector n)
    (left right : IVector n) :
    vDist (affineStep matrix rhs left) (affineStep matrix rhs right) ≤
      matVec (magMatrix matrix) (vDist left right) := by
  have add_eq :
      vDist (affineStep matrix rhs left) (affineStep matrix rhs right) =
        vDist (iMatVec matrix left) (iMatVec matrix right) := by
    funext index
    exact idist_add_right (rhs index) _ _
  rw [add_eq]
  exact vDist_iMatVec_le matrix left right

lemma magMatrix_matNorm_lt_one {n : Nat} (matrix : IMatrix n)
    (rows : ∀ row, (∑ column, mag (matrix row column)) < 1) :
    matNorm (magMatrix matrix) < 1 := by
  unfold matNorm
  rw [Finset.sup'_lt_iff]
  intro row _
  have step : (∑ column, |mag (matrix row column)|) =
      ∑ column, mag (matrix row column) :=
    Finset.sum_congr rfl (fun column _ => abs_of_nonneg (mag_nonneg _))
  show (∑ column, |mag (matrix row column)|) < 1
  rw [step]
  exact rows row

/-- The affine TrnSplit step is a contraction in the `Dist` metric. -/
theorem affine_contraction {n : Nat} (matrix : IMatrix n) (rhs : IVector n)
    (rows : ∀ row, (∑ column, mag (matrix row column)) < 1)
    (left right : IVector n) :
    vecNorm (vDist (affineStep matrix rhs left) (affineStep matrix rhs right))
      ≤ matNorm (magMatrix matrix) * vecNorm (vDist left right) := by
  calc
    vecNorm (vDist (affineStep matrix rhs left) (affineStep matrix rhs right))
        ≤ vecNorm (matVec (magMatrix matrix) (vDist left right)) := by
          apply vecNorm_mono
          · exact vDist_affineStep_le matrix rhs left right
          · exact vDist_nonneg _ _
          · intro index
            exact Finset.sum_nonneg (fun column _ =>
              mul_nonneg (mag_nonneg _) (vDist_nonneg _ _ column))
    _ ≤ matNorm (magMatrix matrix) * vecNorm (vDist left right) :=
          vecNorm_matVec_le _ _

lemma idist_eq_zero {left right : Interval} (zero : idist left right = 0) :
    left = right := by
  have hmax : max |left.lower - right.lower| |left.upper - right.upper| = 0 := zero
  have hlower : |left.lower - right.lower| = 0 := by
    have bound := le_max_left |left.lower - right.lower| |left.upper - right.upper|
    have nonnegative := abs_nonneg (left.lower - right.lower)
    linarith
  have hupper : |left.upper - right.upper| = 0 := by
    have bound := le_max_right |left.lower - right.lower| |left.upper - right.upper|
    have nonnegative := abs_nonneg (left.upper - right.upper)
    linarith
  apply Interval.ext
  · exact sub_eq_zero.mp (abs_eq_zero.mp hlower)
  · exact sub_eq_zero.mp (abs_eq_zero.mp hupper)

/-- A contraction has at most one fixed point. -/
theorem fixed_point_unique {n : Nat} (matrix : IMatrix n) (rhs : IVector n)
    (rows : ∀ row, (∑ column, mag (matrix row column)) < 1)
    {left right : IVector n}
    (left_fixed : affineStep matrix rhs left = left)
    (right_fixed : affineStep matrix rhs right = right) :
    left = right := by
  have bound := affine_contraction matrix rhs rows left right
  rw [left_fixed, right_fixed] at bound
  have contraction_lt_one := magMatrix_matNorm_lt_one matrix rows
  have nonnegative : 0 ≤ vecNorm (vDist left right) := vecNorm_nonneg _
  have zero : vecNorm (vDist left right) = 0 := by
    by_contra nonzero
    have positive : 0 < vecNorm (vDist left right) :=
      lt_of_le_of_ne nonnegative (Ne.symm nonzero)
    nlinarith
  funext index
  have component : vDist left right index = 0 := by
    have := le_vecNorm (vDist left right) index
    rw [zero] at this
    have nonnegative_component : 0 ≤ vDist left right index := vDist_nonneg _ _ index
    rw [abs_of_nonneg nonnegative_component] at this
    exact le_antisymm this nonnegative_component
  exact idist_eq_zero component

/-- Geometric decay of the `Dist` distance to a fixed point. -/
theorem affineIterate_decay {n : Nat} (matrix : IMatrix n) (rhs : IVector n)
    (rows : ∀ row, (∑ column, mag (matrix row column)) < 1)
    (fixed : IVector n) (fixed_eq : affineStep matrix rhs fixed = fixed)
    (start : IVector n) :
    ∀ k, vecNorm (vDist (affineIterate matrix rhs start k) fixed)
      ≤ (matNorm (magMatrix matrix)) ^ k * vecNorm (vDist start fixed) := by
  intro k
  induction k with
  | zero => simp [affineIterate]
  | succ k ih =>
      have step := affine_contraction matrix rhs rows
        (affineIterate matrix rhs start k) fixed
      rw [fixed_eq] at step
      show vecNorm (vDist (affineStep matrix rhs
        (affineIterate matrix rhs start k)) fixed) ≤ _
      calc
        vecNorm (vDist (affineStep matrix rhs
            (affineIterate matrix rhs start k)) fixed)
            ≤ matNorm (magMatrix matrix) *
              vecNorm (vDist (affineIterate matrix rhs start k) fixed) := step
        _ ≤ matNorm (magMatrix matrix) *
              ((matNorm (magMatrix matrix)) ^ k * vecNorm (vDist start fixed)) :=
              mul_le_mul_of_nonneg_left ih (matNorm_nonneg _)
        _ = (matNorm (magMatrix matrix)) ^ (k + 1) * vecNorm (vDist start fixed) := by
              ring

/-- The iterates converge to the unique fixed point: every component of the
`Dist` distance eventually drops below any positive rational. -/
theorem affineIterate_converges {n : Nat} (matrix : IMatrix n) (rhs : IVector n)
    (rows : ∀ row, (∑ column, mag (matrix row column)) < 1)
    (fixed : IVector n) (fixed_eq : affineStep matrix rhs fixed = fixed)
    (start : IVector n) {epsilon : ℚ} (epsilon_positive : 0 < epsilon) :
    ∃ k, ∀ index,
      vDist (affineIterate matrix rhs start k) fixed index ≤ epsilon := by
  have contraction_lt_one := magMatrix_matNorm_lt_one matrix rows
  have contraction_nonnegative : 0 ≤ matNorm (magMatrix matrix) := matNorm_nonneg _
  by_cases bound_zero : vecNorm (vDist start fixed) = 0
  · refine ⟨0, ?_⟩
    intro index
    have component := le_vecNorm (vDist start fixed) index
    rw [bound_zero] at component
    have nonnegative := vDist_nonneg start fixed index
    rw [abs_of_nonneg nonnegative] at component
    show vDist start fixed index ≤ epsilon
    linarith [component, epsilon_positive]
  · have bound_positive : 0 < vecNorm (vDist start fixed) :=
      lt_of_le_of_ne (vecNorm_nonneg _) (Ne.symm bound_zero)
    obtain ⟨k, below⟩ := exists_pow_lt_of_lt_one
      (div_pos epsilon_positive bound_positive) contraction_lt_one
    refine ⟨k, ?_⟩
    intro index
    have decay := affineIterate_decay matrix rhs rows fixed fixed_eq start k
    have component := le_vecNorm (vDist (affineIterate matrix rhs start k) fixed) index
    have nonnegative : 0 ≤ vDist (affineIterate matrix rhs start k) fixed index :=
      vDist_nonneg _ _ index
    rw [abs_of_nonneg nonnegative] at component
    have scaled : (matNorm (magMatrix matrix)) ^ k *
        vecNorm (vDist start fixed) < epsilon := by
      have := mul_lt_mul_of_pos_right below bound_positive
      rwa [div_mul_cancel₀ epsilon (ne_of_gt bound_positive)] at this
    exact le_trans component (le_of_lt (lt_of_le_of_lt decay scaled))

end StationarySplitting

end IntvalpyKernel
