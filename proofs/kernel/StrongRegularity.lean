import kernel.MMatrix

/-!
Book §2.6: a rational sufficient condition for strong nonsingularity.

For a point rational matrix `A` with midpoint `M = mid A` and radius matrix
`R = rad A`, the interval matrix `A` is strongly nonsingular when
`(mid A)⁻¹ A` is nonsingular, i.e. every point matrix
`(mid A)⁻¹ (M + D)` with `|D| ≤ R` is nonsingular.

This file proves a sufficient condition in the row-sum norm: if
`‖ |M⁻¹| R ‖∞ < 1`, then every point matrix `M + D` with `|D| ≤ R` has a
two-sided rational inverse.  The proof bounds `‖M⁻¹ D‖∞ ≤ ‖ |M⁻¹| R ‖∞ < 1`
and applies the Neumann inverse bound from P1.4; a left inverse for `M + D`
then yields the two-sided inverse by finite-dimensional regularity.  No
spectral radius or Perron–Frobenius theory is used.

The exact book criterion `ρ(|(mid A)⁻¹| rad A) < 1` (Proposition 2.6.1),
its necessity direction, and the interval-arithmetic construction of
`(mid A)⁻¹ A` are not formalized here.  The statement is over finite
rational matrices only and says nothing about binary64 or compiled
execution.
-/

namespace IntvalpyKernel

namespace StrongRegularity

open BigOperators
open IntvalpyKernel.NeumannRegularity

set_option maxHeartbeats 1000000

noncomputable section

/-- Entrywise absolute value of a rational matrix. -/
def absMatrix {n : Nat} (matrix : Matrix n) : Matrix n :=
  fun row column => |matrix row column|

/-- Entrywise bound for a matrix product. -/
lemma abs_matMul_le {n : Nat} (left right bound : Matrix (n + 1))
    (right_bound : ∀ row column, |right row column| ≤ bound row column) :
    ∀ row column,
      |matMul left right row column| ≤
        matMul (absMatrix left) bound row column := by
  intro row column
  calc
    |matMul left right row column|
        = |∑ index, left row index * right index column| := rfl
    _ ≤ ∑ index, |left row index * right index column| :=
        Finset.abs_sum_le_sum_abs _ _
    _ = ∑ index, |left row index| * |right index column| := by
        apply Finset.sum_congr rfl
        intro index _
        rw [abs_mul]
    _ ≤ ∑ index, |left row index| * bound index column := by
        apply Finset.sum_le_sum
        intro index _
        exact mul_le_mul_of_nonneg_left (right_bound index column)
          (abs_nonneg _)
    _ = matMul (absMatrix left) bound row column := rfl

/-- Row-sum norm comparison for a bounded matrix product. -/
lemma matNorm_matMul_le {n : Nat} (left right bound : Matrix (n + 1))
    (bound_nonneg : ∀ row column, 0 ≤ bound row column)
    (right_bound : ∀ row column, |right row column| ≤ bound row column) :
    matNorm (matMul left right) ≤ matNorm (matMul (absMatrix left) bound) := by
  unfold matNorm
  refine Finset.sup'_le Finset.univ_nonempty _ ?_
  intro row _
  calc
    rowSum (matMul left right) row
        = ∑ column, |matMul left right row column| := rfl
    _ ≤ ∑ column, matMul (absMatrix left) bound row column := by
        apply Finset.sum_le_sum
        intro column _
        exact abs_matMul_le left right bound right_bound row column
    _ = ∑ column, |matMul (absMatrix left) bound row column| := by
        apply Finset.sum_congr rfl
        intro column _
        rw [abs_of_nonneg]
        apply Finset.sum_nonneg
        intro index _
        exact mul_nonneg (abs_nonneg _) (bound_nonneg index column)
    _ = rowSum (matMul (absMatrix left) bound) row := rfl
    _ ≤ matNorm (matMul (absMatrix left) bound) :=
        le_rowSum (matMul (absMatrix left) bound) row

/-- Associativity of the rational matrix product. -/
lemma matMul_assoc {n : Nat} (first second third : Matrix (n + 1)) :
    matMul (matMul first second) third = matMul first (matMul second third) := by
  funext row column
  calc
    matMul (matMul first second) third row column
        = ∑ other, (∑ index, first row index * second index other) *
            third other column := rfl
    _ = ∑ other, ∑ index,
          (first row index * second index other) * third other column := by
          apply Finset.sum_congr rfl
          intro other _
          rw [Finset.sum_mul]
    _ = ∑ index, ∑ other,
          (first row index * second index other) * third other column := by
          rw [Finset.sum_comm]
    _ = ∑ index, first row index *
          (∑ other, second index other * third other column) := by
          apply Finset.sum_congr rfl
          intro index _
          rw [Finset.mul_sum]
          apply Finset.sum_congr rfl
          intro other _
          ring
    _ = matMul first (matMul second third) row column := rfl

/-- Left identity for the rational matrix product. -/
lemma one_matMul {n : Nat} (matrix : Matrix (n + 1)) :
    matMul one matrix = matrix := by
  funext row column
  unfold matMul one
  rw [Finset.sum_eq_single row]
  · simp
  · intro other _ different
    have h : (if other = row then (1 : ℚ) else 0) = 0 := ite_eq_right different
    rw [h, zero_mul]
  · intro absent
    exact absurd (Finset.mem_univ row) absent

/-- Right identity for the rational matrix product. -/
lemma matMul_one {n : Nat} (matrix : Matrix (n + 1)) :
    matMul matrix one = matrix := by
  funext row column
  unfold matMul one
  rw [Finset.sum_eq_single column]
  · simp
  · intro other _ different
    have h : (if column = other then (1 : ℚ) else 0) = 0 := ite_eq_right (Ne.symm different)
    rw [h, mul_zero]
  · intro absent
    exact absurd (Finset.mem_univ column) absent

/-- A square rational matrix with a left inverse has a two-sided inverse. -/
theorem left_inverse_regular {n : Nat} (matrix leftInverse : Matrix (n + 1))
    (left_inverse : matMul leftInverse matrix = one) :
    ∃ inverse : Matrix (n + 1),
      matMul matrix inverse = one ∧ matMul inverse matrix = one := by
  let map := Inverse.toLin matrix
  have injective : Function.Injective map := by
    intro left right equal
    have applied := congrArg (Inverse.toLin leftInverse) equal
    have left_eq : left = matVec leftInverse (matVec matrix left) := by
      calc
        left = matVec one left := (Inverse.matVec_one left).symm
        _ = matVec (matMul leftInverse matrix) left := by rw [left_inverse]
        _ = matVec leftInverse (matVec matrix left) :=
            Inverse.matVec_matMul leftInverse matrix left
    have right_eq : right = matVec leftInverse (matVec matrix right) := by
      calc
        right = matVec one right := (Inverse.matVec_one right).symm
        _ = matVec (matMul leftInverse matrix) right := by rw [left_inverse]
        _ = matVec leftInverse (matVec matrix right) :=
            Inverse.matVec_matMul leftInverse matrix right
    rw [left_eq, right_eq]
    simpa [map] using applied
  have surjective : Function.Surjective map :=
    (LinearMap.injective_iff_surjective (f := map)).mp injective
  let columns : Fin (n + 1) → Inverse.RVector (n + 1) :=
    fun column => Classical.choose (surjective (Pi.single column (1 : ℚ)))
  have columns_spec : ∀ column, matVec matrix (columns column) =
      (Pi.single column (1 : ℚ) : Inverse.RVector (n + 1)) := by
    intro column
    simpa [columns, map] using
      Classical.choose_spec (surjective (Pi.single column (1 : ℚ)))
  let inverse : Matrix (n + 1) := fun row column => columns column row
  have right_inverse : matMul matrix inverse = one := by
    funext row column
    have entry := congrFun (columns_spec column) row
    calc
      matMul matrix inverse row column
          = matVec matrix (columns column) row := by
            simp [matMul, matVec, inverse]
      _ = (Pi.single column (1 : ℚ) : Inverse.RVector (n + 1)) row := entry
      _ = one row column := Inverse.pi_single_eq_one row column
  have inverse_eq_left : inverse = leftInverse := by
    calc
      inverse = matMul one inverse := (one_matMul inverse).symm
      _ = matMul (matMul leftInverse matrix) inverse := by rw [left_inverse]
      _ = matMul leftInverse (matMul matrix inverse) :=
          matMul_assoc leftInverse matrix inverse
      _ = matMul leftInverse one := by rw [right_inverse]
      _ = leftInverse := matMul_one leftInverse
  have left_inverse' : matMul inverse matrix = one := by
    rw [inverse_eq_left]
    exact left_inverse
  exact ⟨inverse, right_inverse, left_inverse'⟩

/-- A perturbation of the identity by a contractive product is nonsingular. -/
theorem perturbed_identity_regular {n : Nat}
    (left right bound : Matrix (n + 1))
    (bound_nonneg : ∀ row column, 0 ≤ bound row column)
    (right_bound : ∀ row column, |right row column| ≤ bound row column)
    (contractive : matNorm (matMul (absMatrix left) bound) < 1) :
    ∃ inverse : Matrix (n + 1),
      matMul (sub one (matMul left right)) inverse = one ∧
      matMul inverse (sub one (matMul left right)) = one := by
  have norm_le : matNorm (matMul left right) ≤
      matNorm (matMul (absMatrix left) bound) :=
    matNorm_matMul_le left right bound bound_nonneg right_bound
  have norm_lt : matNorm (matMul left right) < 1 :=
    lt_of_le_of_lt norm_le contractive
  obtain ⟨inverse, right_inverse, left_inverse, _⟩ :=
    Inverse.neumann_inverse_bound (matMul left right) norm_lt
  exact ⟨inverse, right_inverse, left_inverse⟩

/-- `I − C(−D) = I + C D`. -/
lemma sub_one_neg_matMul {n : Nat} (left right : Matrix (n + 1)) :
    sub one (matMul left (fun row column => -right row column)) =
      fun row column => one row column + matMul left right row column := by
  funext row column
  unfold sub matMul
  simp only [mul_neg]
  rw [Finset.sum_neg_distrib]
  ring

/-- `C (M + D) = I + C D` when `C M = I`. -/
lemma matMul_add_of_left_inverse {n : Nat}
    (left mid deviation : Matrix (n + 1))
    (left_mid : matMul left mid = one) :
    matMul left (fun row column => mid row column + deviation row column) =
      fun row column => one row column + matMul left deviation row column := by
  funext row column
  unfold matMul
  simp only [mul_add, Finset.sum_add_distrib]
  have hmid : (∑ index, left row index * mid index column) = one row column := by
    have h := congrFun (congrFun left_mid row) column
    simpa [matMul] using h
  rw [hmid]

/-- Book §2.6, row-sum sufficient condition: an interval matrix with
    `‖ |(mid A)⁻¹| rad A ‖∞ < 1` is strongly nonsingular, i.e. every point
    matrix `mid A + D` with `|D| ≤ rad A` has a two-sided rational inverse. -/
theorem interval_strongly_nonsingular {n : Nat}
    (mid inverseMid radius : Matrix (n + 1))
    (mid_left : matMul inverseMid mid = one)
    (radius_nonneg : ∀ row column, 0 ≤ radius row column)
    (contractive : matNorm (matMul (absMatrix inverseMid) radius) < 1) :
    ∀ deviation : Matrix (n + 1),
      (∀ row column, |deviation row column| ≤ radius row column) →
      ∃ inverse : Matrix (n + 1),
        matMul (fun row column => mid row column + deviation row column) inverse = one ∧
        matMul inverse (fun row column => mid row column + deviation row column) = one := by
  intro deviation deviation_bound
  have core := perturbed_identity_regular inverseMid
    (fun row column => -deviation row column) radius radius_nonneg
    (by
      intro row column
      rw [abs_neg]
      exact deviation_bound row column)
    contractive
  obtain ⟨normalizedInverse, normalizedRight, normalizedLeft⟩ := core
  have expand : sub one (matMul inverseMid
        (fun row column => -deviation row column)) =
      matMul inverseMid
        (fun row column => mid row column + deviation row column) := by
    rw [sub_one_neg_matMul,
      matMul_add_of_left_inverse inverseMid mid deviation mid_left]
  have left_A : matMul (matMul normalizedInverse inverseMid)
      (fun row column => mid row column + deviation row column) = one := by
    rw [matMul_assoc, ← expand, normalizedLeft]
  exact left_inverse_regular
    (fun row column => mid row column + deviation row column)
    (matMul normalizedInverse inverseMid) left_A

end

end StrongRegularity

end IntvalpyKernel
