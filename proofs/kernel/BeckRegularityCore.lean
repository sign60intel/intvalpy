import kernel.StrongHMatrixCore

/-!
Book §2.5: theorem 2.5.4 and Beck's nonsingularity criterion (theorem 2.5.6).

For an interval matrix given by its midpoint matrix `mid` and a nonnegative
radius matrix `radius`, a point matrix `mid + D` with `|D| <= radius` is a
member.  Theorem 2.5.4 says that some member is singular if and only if the
inequality system `|mid x| <= radius |x|` has a nonzero rational solution:

* from a singular member with kernel vector `x` one gets
  `|mid x| = |D x| <= radius |x|`;
* conversely, for a solution `x`, the book's construction
  `D = -diag y * radius * diag z` with `y_i = (mid x)_i / (radius |x|)_i`
  (and `y_i = 1` where the denominator vanishes) and
  `z_j = sign x_j` gives `|D| <= radius` and `(mid + D) x = 0`.

Beck's criterion (theorem 2.5.6) is then: if `inverseMid` is a two-sided
inverse of `mid` and the contraction matrix `Q = |inverseMid| * radius` has a
positive vector `w` with `Q w < w` (the algebraic form of `rho(Q) < 1`), then
every member is nonsingular.  The proof follows the book: a singular member
would give `x != 0` with `|x| <= Q |x|`, contradicting the weighted maximum
principle for `Q` and `w`.

The Perron-Frobenius equivalence between the positive-vector form and the
spectral-radius form is not claimed, and the statement is over finite
rational matrices only: nothing is asserted about binary64 or compiled
execution.
-/

namespace IntvalpyKernel

namespace BeckRegularity

open BigOperators
open IntvalpyKernel.NeumannRegularity
open IntvalpyKernel.MMatrix
open IntvalpyKernel.StrongRegularity (absMatrix)
open IntvalpyKernel.StrongHMatrix

set_option maxHeartbeats 4000000

noncomputable section

/-- The sign vector of the book's construction: `1` for nonnegative entries
and `-1` for negative ones. -/
def signVector {n : Nat} (vector : Vector n) : Vector n :=
  fun index => if vector index < 0 then -1 else 1

lemma signVector_mul {n : Nat} (vector : Vector n) (index : Fin n) :
    signVector vector index * vector index = |vector index| := by
  show (if vector index < 0 then (-1 : ℚ) else 1) * vector index =
    |vector index|
  split_ifs with negative
  · rw [abs_of_neg negative]
    ring
  · rw [abs_of_nonneg (not_lt.mp negative)]
    ring

lemma abs_signVector {n : Nat} (vector : Vector n) (index : Fin n) :
    |signVector vector index| ≤ 1 := by
  show |(if vector index < 0 then (-1 : ℚ) else 1)| ≤ 1
  split_ifs <;> norm_num

/-- Entrywise absolute value bound for a matrix-vector product. -/
lemma abs_matVec_le {n : Nat} (matrix : Matrix n) (vector : Vector n) :
    ∀ index, |matVec matrix vector index| ≤
      matVec (absMatrix matrix) (fun other => |vector other|) index := by
  intro index
  calc
    |matVec matrix vector index|
        = |∑ other, matrix index other * vector other| := rfl
    _ ≤ ∑ other, |matrix index other * vector other| :=
        Finset.abs_sum_le_sum_abs _ _
    _ = ∑ other, |matrix index other| * |vector other| := by
        apply Finset.sum_congr rfl
        intro other _
        rw [abs_mul]
    _ = matVec (absMatrix matrix) (fun other => |vector other|) index := rfl

/-- Entrywise monotonicity of a matrix-vector product in a nonnegative
matrix. -/
lemma matVec_monotone_vector {n : Nat} {matrix : Matrix n}
    (matrix_nonneg : ∀ row column, 0 ≤ matrix row column)
    {inner outer : Vector n} (entrywise : ∀ index, inner index ≤ outer index) :
    ∀ row, matVec matrix inner row ≤ matVec matrix outer row := by
  intro row
  show (∑ index, matrix row index * inner index) ≤
    ∑ index, matrix row index * outer index
  exact Finset.sum_le_sum (fun index _ =>
    mul_le_mul_of_nonneg_left (entrywise index) (matrix_nonneg row index))

/-- Book theorem 2.5.4, sufficiency: a nonzero solution `x` of
`|mid x| <= radius |x|` yields a singular member of the interval matrix,
with the book's explicit construction. -/
theorem singular_member_of_vector {n : Nat} (mid radius : Matrix (n + 1))
    (radius_nonneg : ∀ row column, 0 ≤ radius row column)
    (vector : Vector (n + 1)) (vector_nonzero : vector ≠ 0)
    (vector_bound : ∀ index,
      |matVec mid vector index| ≤
        matVec radius (fun other => |vector other|) index) :
    ∃ deviation : Matrix (n + 1),
      (∀ row column, |deviation row column| ≤ radius row column) ∧
      ¬ ∃ inverse : Matrix (n + 1),
        matMul (fun row column => mid row column + deviation row column)
          inverse = one ∧
        matMul inverse
          (fun row column => mid row column + deviation row column) = one := by
  let image := matVec radius (fun other => |vector other|)
  let factor : Vector (n + 1) :=
    fun index =>
      if image index = 0 then 1
      else matVec mid vector index / image index
  let sign := signVector vector
  let deviation : Matrix (n + 1) :=
    fun row column => -(factor row * sign column * radius row column)
  have image_nonneg : ∀ index, 0 ≤ image index := fun index =>
    Finset.sum_nonneg (fun other _ =>
      mul_nonneg (radius_nonneg index other) (abs_nonneg _))
  have factor_bound : ∀ index, |factor index| ≤ 1 := by
    intro index
    show |(if image index = 0 then (1 : ℚ)
      else matVec mid vector index / image index)| ≤ 1
    split_ifs with zero
    · norm_num
    · have positive : 0 < image index :=
        lt_of_le_of_ne (image_nonneg index) (Ne.symm zero)
      rw [abs_div, abs_of_pos positive]
      rw [div_le_one positive]
      exact vector_bound index
  have deviation_bound : ∀ row column,
      |deviation row column| ≤ radius row column := by
    intro row column
    show |-(factor row * sign column * radius row column)| ≤ radius row column
    rw [abs_neg, abs_mul, abs_mul, abs_of_nonneg (radius_nonneg row column)]
    calc
      |factor row| * |sign column| * radius row column
          ≤ 1 * 1 * radius row column := by
            apply mul_le_mul
            · exact mul_le_mul (factor_bound row)
                (abs_signVector vector column) (abs_nonneg _) zero_le_one
            · exact le_rfl
            · exact radius_nonneg row column
            · exact mul_nonneg zero_le_one zero_le_one
      _ = radius row column := by ring
  have kernel : matVec (fun row column => mid row column + deviation row column)
      vector = 0 := by
    funext index
    show (∑ other, (mid index other + deviation index other) * vector other) = 0
    rw [show (∑ other, (mid index other + deviation index other) * vector other)
        = (∑ other, mid index other * vector other) +
          ∑ other, deviation index other * vector other from by
          rw [← Finset.sum_add_distrib]
          apply Finset.sum_congr rfl
          intro other _
          rw [add_mul]]
    have deviation_image : (∑ other, deviation index other * vector other) =
        -matVec mid vector index := by
      show (∑ other, -(factor index * sign other * radius index other) *
          vector other) = -matVec mid vector index
      rw [show (∑ other, -(factor index * sign other * radius index other) *
            vector other)
          = -(factor index) *
              ∑ other, radius index other * (sign other * vector other) from by
          rw [Finset.mul_sum]
          apply Finset.sum_congr rfl
          intro other _
          ring]
      rw [show (∑ other, radius index other * (sign other * vector other))
          = image index from by
        apply Finset.sum_congr rfl
        intro other _
        show radius index other * (signVector vector other * vector other) =
          radius index other * |vector other|
        rw [signVector_mul]]
      show -(factor index) * image index = -matVec mid vector index
      show -(if image index = 0 then (1 : ℚ)
        else matVec mid vector index / image index) * image index =
          -matVec mid vector index
      split_ifs with zero
      · have mid_zero : matVec mid vector index = 0 := by
          have bounded : |matVec mid vector index| ≤ image index :=
            vector_bound index
          rw [zero] at bounded
          rcases lt_or_ge (matVec mid vector index) 0 with negative | nonneg
          · rw [abs_of_neg negative] at bounded
            linarith
          · rw [abs_of_nonneg nonneg] at bounded
            exact le_antisymm bounded nonneg
        rw [mid_zero, zero, mul_zero, neg_zero]
      · rw [neg_mul, div_mul_cancel₀ _ zero]
    rw [deviation_image,
      show matVec mid vector index = ∑ other, mid index other * vector other
        from rfl]
    ring
  have not_regular : ¬ ∃ inverse : Matrix (n + 1),
      matMul (fun row column => mid row column + deviation row column)
        inverse = one ∧
      matMul inverse
        (fun row column => mid row column + deviation row column) = one := by
    rintro ⟨inverse, _, left_inverse⟩
    have applied : vector = 0 := by
      calc
        vector = matVec one vector := (Inverse.matVec_one vector).symm
        _ = matVec (matMul inverse (fun row column =>
              mid row column + deviation row column)) vector := by
              rw [left_inverse]
        _ = matVec inverse (matVec (fun row column =>
              mid row column + deviation row column) vector) :=
              Inverse.matVec_matMul _ _ _
        _ = matVec inverse 0 := by rw [kernel]
        _ = 0 := by
              funext index
              simp [matVec]
    exact vector_nonzero applied
  exact ⟨deviation, deviation_bound, not_regular⟩

/-- Book theorem 2.5.4, necessity: a singular member yields a nonzero
solution of `|mid x| <= radius |x|`. -/
theorem vector_of_singular_member {n : Nat} (mid radius : Matrix (n + 1))
    (deviation : Matrix (n + 1))
    (deviation_bound : ∀ row column, |deviation row column| ≤ radius row column)
    (singular : ¬ ∃ inverse : Matrix (n + 1),
      matMul (fun row column => mid row column + deviation row column)
        inverse = one ∧
      matMul inverse
        (fun row column => mid row column + deviation row column) = one) :
    ∃ vector : Vector (n + 1), vector ≠ 0 ∧ ∀ index,
      |matVec mid vector index| ≤
        matVec radius (fun other => |vector other|) index := by
  have not_injective : ¬ Function.Injective
      (Inverse.toLin
        (fun row column => mid row column + deviation row column)) := by
    intro injective
    exact singular (injective_regular _ injective)
  have separated : ∃ left right,
      Inverse.toLin (fun row column => mid row column + deviation row column)
          left =
        Inverse.toLin (fun row column => mid row column + deviation row column)
          right ∧
      left ≠ right := by
    by_contra absent
    apply not_injective
    intro left right equal
    by_contra different
    exact absent ⟨left, right, equal, different⟩
  obtain ⟨left, right, equal, different⟩ := separated
  let vector := left - right
  have vector_nonzero : vector ≠ 0 := by
    intro vanished
    exact different (sub_eq_zero.mp vanished)
  have kernel : matVec (fun row column => mid row column + deviation row column)
      vector = 0 := by
    have applied : Inverse.toLin
        (fun row column => mid row column + deviation row column)
        vector = 0 := by
      show Inverse.toLin
        (fun row column => mid row column + deviation row column)
        (left - right) = 0
      rw [map_sub, equal, sub_self]
    simpa using applied
  refine ⟨vector, vector_nonzero, fun index => ?_⟩
  have expanded : matVec mid vector + matVec deviation vector = 0 := by
    have := kernel
    rw [matVec_add] at this
    exact this
  have mid_eq : matVec mid vector index = -matVec deviation vector index := by
    have := congrFun expanded index
    simp only [Pi.add_apply, Pi.zero_apply] at this
    linarith
  calc
    |matVec mid vector index| = |matVec deviation vector index| := by
      rw [mid_eq]
      simp only [abs_neg]
    _ = |∑ other, deviation index other * vector other| := rfl
    _ ≤ ∑ other, |deviation index other * vector other| :=
        Finset.abs_sum_le_sum_abs _ _
    _ = ∑ other, |deviation index other| * |vector other| := by
        apply Finset.sum_congr rfl
        intro other _
        rw [abs_mul]
    _ ≤ ∑ other, radius index other * |vector other| := by
        apply Finset.sum_le_sum
        intro other _
        exact mul_le_mul_of_nonneg_right (deviation_bound index other)
          (abs_nonneg _)
    _ = matVec radius (fun other => |vector other|) index := rfl

/-- Book theorem 2.5.4 in full: some member is singular if and only if the
inequality system `|mid x| <= radius |x|` has a nonzero solution. -/
theorem singular_member_iff_vector {n : Nat} (mid radius : Matrix (n + 1))
    (radius_nonneg : ∀ row column, 0 ≤ radius row column) :
    (∃ deviation : Matrix (n + 1),
      (∀ row column, |deviation row column| ≤ radius row column) ∧
      ¬ ∃ inverse : Matrix (n + 1),
        matMul (fun row column => mid row column + deviation row column)
          inverse = one ∧
        matMul inverse
          (fun row column => mid row column + deviation row column) = one) ↔
    ∃ vector : Vector (n + 1), vector ≠ 0 ∧ ∀ index,
      |matVec mid vector index| ≤
        matVec radius (fun other => |vector other|) index := by
  constructor
  · rintro ⟨deviation, bound, singular⟩
    exact vector_of_singular_member mid radius deviation bound singular
  · rintro ⟨vector, nonzero, bound⟩
    exact singular_member_of_vector mid radius radius_nonneg vector nonzero bound

/-- Book theorem 2.5.6 (Beck's criterion) in algebraic form: if `Q = |C| R`
has a positive vector `w` with `Q w < w`, then every member of the interval
matrix is nonsingular. -/
theorem beck_witness_nonsingular {n : Nat}
    (mid inverseMid radius : Matrix (n + 1))
    (mid_left : matMul inverseMid mid = one)
    (radius_nonneg : ∀ row column, 0 ≤ radius row column)
    (weight : Vector (n + 1)) (weight_positive : ∀ index, 0 < weight index)
    (contraction : ∀ row,
      matVec (contractionMatrix inverseMid radius) weight row < weight row) :
    ∀ deviation : Matrix (n + 1),
      (∀ row column, |deviation row column| ≤ radius row column) →
      ∃ inverse : Matrix (n + 1),
        matMul (fun row column => mid row column + deviation row column)
          inverse = one ∧
        matMul inverse
          (fun row column => mid row column + deviation row column) = one := by
  intro deviation deviation_bound
  by_contra singular
  obtain ⟨vector, vector_nonzero, vector_bound⟩ :=
    vector_of_singular_member mid radius deviation deviation_bound singular
  have vector_step : ∀ index, |vector index| ≤
      matVec (contractionMatrix inverseMid radius)
        (fun other => |vector other|) index := by
    intro index
    have mid_step : |vector index| ≤
        matVec (absMatrix inverseMid)
          (fun other => |matVec mid vector other|) index := by
      have identity : vector = matVec inverseMid (matVec mid vector) := by
        rw [← Inverse.matVec_matMul, mid_left, Inverse.matVec_one]
      have at_index : vector index =
          matVec inverseMid (matVec mid vector) index := congrFun identity index
      calc
        |vector index| = |matVec inverseMid (matVec mid vector) index| := by
          rw [at_index]
        _ ≤ matVec (absMatrix inverseMid)
              (fun other => |matVec mid vector other|) index :=
            abs_matVec_le inverseMid (matVec mid vector) index
    have monotone : matVec (absMatrix inverseMid)
        (fun other => |matVec mid vector other|) index ≤
        matVec (absMatrix inverseMid)
          (fun other => matVec radius (fun o => |vector o|) other) index :=
      matVec_monotone_vector (fun row column => abs_nonneg _)
        vector_bound index
    have assemble : matVec (absMatrix inverseMid)
        (fun other => matVec radius (fun o => |vector o|) other) index =
        matVec (contractionMatrix inverseMid radius)
          (fun other => |vector other|) index := by
      rw [contractionMatrix, ← Inverse.matVec_matMul]
    exact le_trans mid_step (le_trans monotone (le_of_eq assemble))
  have zero :=
    eq_zero_of_abs_le_matVec (contractionMatrix inverseMid radius)
      (contractionMatrix_nonnegative inverseMid radius radius_nonneg)
      weight weight_positive contraction vector vector_step
  exact vector_nonzero zero

end

end BeckRegularity

end IntvalpyKernel
