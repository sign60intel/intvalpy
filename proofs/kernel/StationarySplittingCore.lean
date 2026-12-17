import kernel.MMatrix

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

end StationarySplitting

end IntvalpyKernel
