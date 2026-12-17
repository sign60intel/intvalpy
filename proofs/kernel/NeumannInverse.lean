import kernel.NeumannRegularity

/-!
Book §2.7: a norm bound for the inverse of a rational matrix.

If `E = I − A` is a strict contraction in the row-sum operator norm, then `A`
has a two-sided inverse `B`, and `‖B‖∞ ≤ 1 / (1 − ‖E‖∞)`.  The inverse is
obtained from finite-dimensional injectivity/surjectivity, not from a
convergent infinite series; the norm bound is the usual Neumann estimate
`B = I + E B`.

The statement is over finite rational matrices only.  It does not construct an
interval enclosure, does not assert a spectral-radius criterion, and says
nothing about binary64 or compiled execution.
-/

namespace IntvalpyKernel

namespace NeumannRegularity

namespace Inverse

open BigOperators

set_option maxHeartbeats 1000000

noncomputable section

abbrev RMatrix (n : Nat) := Fin n → Fin n → ℚ

abbrev RVector (n : Nat) := Fin n → ℚ

/-- The linear map attached to a rational matrix. -/
def toLin {n : Nat} (matrix : Matrix (n + 1)) :
    RVector (n + 1) →ₗ[ℚ] RVector (n + 1) where
  toFun := matVec matrix
  map_add' x y := by
    funext index
    simp only [matVec, Pi.add_apply]
    rw [← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro other _
    ring
  map_smul' scalar x := by
    funext index
    simp only [matVec, Pi.smul_apply, smul_eq_mul]
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro other _
    simp only [RingHom.id_apply]
    ring

@[simp] lemma toLin_apply {n : Nat} (matrix : Matrix (n + 1))
    (vector : RVector (n + 1)) :
    toLin matrix vector = matVec matrix vector := rfl

/-- `(I − E) x = x − E x` entrywise. -/
lemma sub_one_matVec {n : Nat} (matrix : Matrix (n + 1))
    (vector : RVector (n + 1)) :
    matVec (sub one matrix) vector = vector - matVec matrix vector := by
  funext index
  calc
    matVec (sub one matrix) vector index
        = ∑ other, ((if other = index then (1 : ℚ) else 0) -
            matrix index other) * vector other := rfl
    _ = ∑ other, ((if other = index then (1 : ℚ) else 0) * vector other -
            matrix index other * vector other) := by
          apply Finset.sum_congr rfl
          intro other _
          rw [sub_mul]
    _ = (∑ other, (if other = index then (1 : ℚ) else 0) * vector other) -
          ∑ other, matrix index other * vector other := by
          rw [Finset.sum_sub_distrib]
    _ = vector index - ∑ other, matrix index other * vector other := by
          have delta :
              (∑ other, (if other = index then (1 : ℚ) else 0) * vector other) =
                vector index := by
            rw [Finset.sum_eq_single index]
            · simp
            · intro other _ different
              simp [different]
            · intro absent
              exact absurd (Finset.mem_univ index) absent
          rw [delta]
    _ = vector index - matVec matrix vector index := rfl

/-- A strict contraction has injective `I − E`. -/
lemma injective_sub_one {n : Nat} (matrix : Matrix (n + 1))
    (contractive : matNorm matrix < 1) :
    Function.Injective (toLin (sub one matrix)) := by
  intro left right equal
  have difference : matVec (sub one matrix) (left - right) = 0 := by
    have applied : toLin (sub one matrix) (left - right) = 0 := by
      rw [map_sub, equal, sub_self]
    simpa using applied
  have fixed : matVec matrix (left - right) = left - right := by
    have expanded := sub_one_matVec matrix (left - right)
    rw [difference] at expanded
    exact (sub_eq_zero.mp expanded.symm).symm
  have zero : left - right = 0 :=
    fixed_point_zero matrix contractive (left - right) fixed
  exact sub_eq_zero.mp zero

/-- The identity matrix has row-sum norm one. -/
lemma rowSum_one {n : Nat} (index : Fin (n + 1)) :
    rowSum (one : Matrix (n + 1)) index = 1 := by
  unfold rowSum one
  rw [Finset.sum_eq_single index]
  · simp
  · intro other _ different
    simp [different]
  · intro absent
    exact absurd (Finset.mem_univ index) absent

lemma rowSum_nonneg {n : Nat} (matrix : Matrix (n + 1))
    (row : Fin (n + 1)) : 0 ≤ rowSum matrix row :=
  Finset.sum_nonneg (fun _ _ => abs_nonneg _)

lemma matNorm_nonneg {n : Nat} (matrix : Matrix (n + 1)) :
    0 ≤ matNorm matrix :=
  le_trans (rowSum_nonneg matrix 0) (le_rowSum matrix 0)

/-- The row-sum norm is submultiplicative. -/
lemma rowSum_matMul_le {n : Nat} (left right : Matrix (n + 1))
    (row : Fin (n + 1)) :
    rowSum (matMul left right) row ≤ matNorm left * matNorm right := by
  calc
    rowSum (matMul left right) row
        = ∑ column, |∑ index, left row index * right index column| := rfl
    _ ≤ ∑ column, ∑ index, |left row index| * |right index column| := by
          apply Finset.sum_le_sum
          intro column _
          calc
            |∑ index, left row index * right index column|
                ≤ ∑ index, |left row index * right index column| :=
                  Finset.abs_sum_le_sum_abs _ _
            _ = ∑ index, |left row index| * |right index column| := by
                  apply Finset.sum_congr rfl
                  intro index _
                  rw [abs_mul]
    _ = ∑ index, ∑ column, |left row index| * |right index column| := by
          rw [Finset.sum_comm]
    _ = ∑ index, |left row index| * (∑ column, |right index column|) := by
          apply Finset.sum_congr rfl
          intro index _
          rw [Finset.mul_sum]
    _ = ∑ index, |left row index| * rowSum right index := rfl
    _ ≤ ∑ index, |left row index| * matNorm right := by
          apply Finset.sum_le_sum
          intro index _
          exact mul_le_mul_of_nonneg_left (le_rowSum right index) (abs_nonneg _)
    _ = (∑ index, |left row index|) * matNorm right := by
          rw [Finset.sum_mul]
    _ ≤ matNorm left * matNorm right := by
          exact mul_le_mul_of_nonneg_right (le_rowSum left row)
            (matNorm_nonneg right)

/-- `(I − E) B = B − E B` as matrices. -/
lemma matMul_sub_one {n : Nat} (matrix other : Matrix (n + 1)) :
    matMul (sub one matrix) other =
      fun row column => other row column - matMul matrix other row column := by
  funext row column
  calc
    matMul (sub one matrix) other row column
        = ∑ index, ((if index = row then (1 : ℚ) else 0) -
            matrix row index) * other index column := rfl
    _ = ∑ index, ((if index = row then (1 : ℚ) else 0) * other index column -
            matrix row index * other index column) := by
          apply Finset.sum_congr rfl
          intro index _
          rw [sub_mul]
    _ = (∑ index, (if index = row then (1 : ℚ) else 0) * other index column) -
          ∑ index, matrix row index * other index column := by
          rw [Finset.sum_sub_distrib]
    _ = other row column - matMul matrix other row column := by
          have delta :
              (∑ index, (if index = row then (1 : ℚ) else 0) * other index column) =
                other row column := by
            rw [Finset.sum_eq_single row]
            · simp
            · intro index _ different
              simp [different]
            · intro absent
              exact absurd (Finset.mem_univ row) absent
          rw [delta]
          rfl

lemma matVec_one {n : Nat} (vector : RVector (n + 1)) :
    matVec (one : Matrix (n + 1)) vector = vector := by
  funext index
  rw [matVec, Finset.sum_eq_single index]
  · change (if index = index then (1 : ℚ) else 0) * vector index = vector index
    simp
  · intro other _ different
    change (if other = index then (1 : ℚ) else 0) * vector other = 0
    rw [ite_eq_right different, zero_mul]
  · intro absent
    exact absurd (Finset.mem_univ index) absent

/-- The standard basis vector agrees with a column of the identity matrix. -/
lemma pi_single_eq_one {n : Nat} (row column : Fin (n + 1)) :
    (Pi.single column (1 : ℚ) : RVector (n + 1)) row = one row column := by
  by_cases same : column = row
  · rw [same]
    simp [one]
  · have different : row ≠ column := fun other => same other.symm
    rw [Pi.single_eq_of_ne different]
    simp [one, same]

lemma matVec_matMul {n : Nat} (left right : Matrix (n + 1))
    (vector : RVector (n + 1)) :
    matVec (matMul left right) vector = matVec left (matVec right vector) := by
  funext row
  calc
    matVec (matMul left right) vector row
        = ∑ column, (∑ index, left row index * right index column) *
            vector column := rfl
    _ = ∑ column, ∑ index,
          (left row index * right index column) * vector column := by
          apply Finset.sum_congr rfl
          intro column _
          rw [Finset.sum_mul]
    _ = ∑ index, ∑ column,
          (left row index * right index column) * vector column := by
          rw [Finset.sum_comm]
    _ = ∑ index, left row index *
          (∑ column, right index column * vector column) := by
          apply Finset.sum_congr rfl
          intro index _
          rw [Finset.mul_sum]
          apply Finset.sum_congr rfl
          intro column _
          ring
    _ = matVec left (matVec right vector) row := rfl

/-- Book §2.7: a strict Neumann contraction yields a two-sided inverse with the
norm bound `‖B‖∞ ≤ 1 / (1 − ‖E‖∞)`. -/
theorem neumann_inverse_bound {n : Nat} (matrix : Matrix (n + 1))
    (contractive : matNorm matrix < 1) :
    ∃ inverse : Matrix (n + 1),
      matMul (sub one matrix) inverse = one ∧
      matMul inverse (sub one matrix) = one ∧
      matNorm inverse ≤ 1 / (1 - matNorm matrix) := by
  let map := toLin (sub one matrix)
  have injective : Function.Injective map := injective_sub_one matrix contractive
  have surjective : Function.Surjective map :=
    (LinearMap.injective_iff_surjective (f := map)).mp injective
  let columns : Fin (n + 1) → RVector (n + 1) :=
    fun column => Classical.choose (surjective (Pi.single column (1 : ℚ)))
  have columns_spec : ∀ column, matVec (sub one matrix) (columns column) =
      (Pi.single column (1 : ℚ) : RVector (n + 1)) := by
    intro column
    simpa [columns, map] using
      Classical.choose_spec (surjective (Pi.single column (1 : ℚ)))
  let inverse : Matrix (n + 1) := fun row column => columns column row
  have right_inverse : matMul (sub one matrix) inverse = one := by
    funext row column
    have entry := congrFun (columns_spec column) row
    calc
      matMul (sub one matrix) inverse row column
          = matVec (sub one matrix) (columns column) row := by
            simp [matMul, matVec, inverse]
      _ = (Pi.single column (1 : ℚ) : RVector (n + 1)) row := entry
      _ = one row column := pi_single_eq_one row column
  have left_inverse : matMul inverse (sub one matrix) = one := by
    funext row column
    have fixed : matVec (sub one matrix)
        (matVec inverse (matVec (sub one matrix) (Pi.single column (1 : ℚ)))) =
        matVec (sub one matrix) (Pi.single column (1 : ℚ)) := by
      calc
        matVec (sub one matrix)
            (matVec inverse (matVec (sub one matrix) (Pi.single column (1 : ℚ))))
            = matVec (matMul (sub one matrix) inverse)
                (matVec (sub one matrix) (Pi.single column (1 : ℚ))) := by
                rw [matVec_matMul]
        _ = matVec one
              (matVec (sub one matrix) (Pi.single column (1 : ℚ))) := by
                rw [right_inverse]
        _ = matVec (sub one matrix) (Pi.single column (1 : ℚ)) :=
              matVec_one _
    have solved : matVec inverse (matVec (sub one matrix) (Pi.single column (1 : ℚ))) =
        (Pi.single column (1 : ℚ) : RVector (n + 1)) := injective fixed
    have column_entry : matVec (matMul inverse (sub one matrix))
        (Pi.single column (1 : ℚ)) =
          (Pi.single column (1 : ℚ) : RVector (n + 1)) := by
      rw [matVec_matMul]
      exact solved
    have entry := congrFun column_entry row
    rw [matVec, Finset.sum_eq_single column] at entry
    · have simplified : matMul inverse (sub one matrix) row column =
          (Pi.single column (1 : ℚ) : RVector (n + 1)) row := by
        simpa using entry
      calc
        matMul inverse (sub one matrix) row column
            = (Pi.single column (1 : ℚ) : RVector (n + 1)) row := simplified
        _ = one row column := pi_single_eq_one row column
    · intro other _ different
      rw [Pi.single_eq_of_ne different]
      simp
    · intro absent
      exact absurd (Finset.mem_univ column) absent
  have decomposed : ∀ row column,
      inverse row column = one row column +
        matMul matrix inverse row column := by
    intro row column
    have entry := congrFun (congrFun right_inverse row) column
    rw [matMul_sub_one] at entry
    linarith
  have row_bound : ∀ row, rowSum inverse row ≤
      1 + matNorm matrix * matNorm inverse := by
    intro row
    calc
      rowSum inverse row
          = ∑ column, |one row column + matMul matrix inverse row column| := by
            unfold rowSum
            apply Finset.sum_congr rfl
            intro column _
            rw [decomposed row column]
      _ ≤ ∑ column, (|one row column| + |matMul matrix inverse row column|) := by
            apply Finset.sum_le_sum
            intro column _
            exact abs_add_le _ _
      _ = (∑ column, |one row column|) +
            ∑ column, |matMul matrix inverse row column| := by
            rw [Finset.sum_add_distrib]
      _ = 1 + rowSum (matMul matrix inverse) row := by
            rw [show (∑ column, |one row column|) = rowSum one row from rfl]
            rw [rowSum_one]
            rfl
      _ ≤ 1 + matNorm matrix * matNorm inverse := by
            have bound := rowSum_matMul_le matrix inverse row
            linarith
  have norm_bound : matNorm inverse ≤
      1 + matNorm matrix * matNorm inverse := by
    unfold matNorm
    refine Finset.sup'_le Finset.univ_nonempty _ ?_
    intro row _
    exact row_bound row
  have positive : 0 < 1 - matNorm matrix := by linarith
  have scaled : (1 - matNorm matrix) * matNorm inverse ≤ 1 := by
    have nonneg := matNorm_nonneg inverse
    nlinarith
  have final_bound : matNorm inverse ≤ 1 / (1 - matNorm matrix) := by
    rw [le_div_iff₀ positive]
    nlinarith
  exact ⟨inverse, right_inverse, left_inverse, final_bound⟩

/-- Power of a rational matrix under the kernel multiplication. -/
def matPow {n : Nat} (matrix : Matrix (n + 1)) : Nat → Matrix (n + 1)
  | 0 => one
  | k + 1 => matMul matrix (matPow matrix k)

lemma matPow_succ {n : Nat} (matrix : Matrix (n + 1)) (k : Nat) :
    matPow matrix (k + 1) = matMul matrix (matPow matrix k) := rfl

lemma matMul_assoc {n : Nat} (left middle right : Matrix n) :
    matMul (matMul left middle) right = matMul left (matMul middle right) := by
  ext row column
  calc (∑ index, (∑ other, left row other * middle other index) * right index column)
      = ∑ index, ∑ other,
          (left row other * middle other index) * right index column := by
        apply Finset.sum_congr rfl
        intro index _
        rw [Finset.sum_mul]
    _ = ∑ other, ∑ index,
          (left row other * middle other index) * right index column :=
        Finset.sum_comm
    _ = ∑ other,
          left row other * (∑ index, middle other index * right index column) := by
        apply Finset.sum_congr rfl
        intro other _
        rw [Finset.mul_sum]
        apply Finset.sum_congr rfl
        intro index _
        ring

lemma matMul_one {n : Nat} (matrix : Matrix n) : matMul matrix one = matrix := by
  ext row column
  simp only [matMul, one]
  rw [Finset.sum_eq_single column]
  · simp
  · intro other _ different
    rw [ite_eq_right (fun equal : column = other => different equal.symm), mul_zero]
  · intro absent
    exact absurd (Finset.mem_univ column) absent

lemma one_matMul {n : Nat} (matrix : Matrix n) : matMul one matrix = matrix := by
  ext row column
  simp only [matMul, one]
  rw [Finset.sum_eq_single row]
  · simp
  · intro other _ different
    rw [ite_eq_right different, zero_mul]
  · intro absent
    exact absurd (Finset.mem_univ row) absent

lemma matMul_add_right {n : Nat} (left first second : Matrix n) :
    matMul left (first + second) = matMul left first + matMul left second := by
  ext row column
  simp only [matMul, Pi.add_apply, mul_add, Finset.sum_add_distrib]

lemma matMul_add_left {n : Nat} (first second right : Matrix n) :
    matMul (first + second) right = matMul first right + matMul second right := by
  ext row column
  simp only [matMul, Pi.add_apply, add_mul, Finset.sum_add_distrib]

lemma matMul_sub_left {n : Nat} (first second right : Matrix n) :
    matMul (sub first second) right =
      sub (matMul first right) (matMul second right) := by
  ext row column
  simp only [matMul, sub]
  rw [← Finset.sum_sub_distrib]
  apply Finset.sum_congr rfl
  intro index _
  ring

lemma matMul_sub_right {n : Nat} (left first second : Matrix n) :
    matMul left (sub first second) =
      sub (matMul left first) (matMul left second) := by
  ext row column
  simp only [matMul, sub]
  rw [← Finset.sum_sub_distrib]
  apply Finset.sum_congr rfl
  intro index _
  ring

lemma matMul_zero_right {n : Nat} (matrix : Matrix n) :
    matMul matrix (0 : Matrix n) = 0 := by
  ext row column
  simp [matMul]

lemma zero_matMul {n : Nat} (matrix : Matrix n) :
    matMul (0 : Matrix n) matrix = 0 := by
  ext row column
  simp [matMul]

lemma matNorm_matMul_le {n : Nat} (left right : Matrix (n + 1)) :
    matNorm (matMul left right) ≤ matNorm left * matNorm right := by
  unfold matNorm
  refine Finset.sup'_le Finset.univ_nonempty _ ?_
  intro row _
  exact rowSum_matMul_le left right row

lemma matPow_add {n : Nat} (matrix : Matrix (n + 1)) :
    ∀ k l, matPow matrix (k + l) =
      matMul (matPow matrix k) (matPow matrix l)
  | 0, l => by
      rw [Nat.zero_add, matPow]
      exact (one_matMul (matPow matrix l)).symm
  | k + 1, l => by
      rw [Nat.succ_add, matPow_succ, matPow_add matrix k l, ← matMul_assoc, ← matPow_succ]

lemma matPow_comm {n : Nat} (matrix : Matrix (n + 1)) :
    ∀ k, matMul (matPow matrix k) matrix = matMul matrix (matPow matrix k)
  | 0 => by rw [matPow, one_matMul, matMul_one]
  | k + 1 => by
      rw [matPow_succ, matMul_assoc, matPow_comm matrix k, ← matPow_succ]

lemma matMul_geom_sum {n : Nat} (matrix : Matrix (n + 1)) :
    ∀ k, matMul (sub one matrix) (∑ j ∈ Finset.range k, matPow matrix j)
      = sub one (matPow matrix k)
  | 0 => by
      simp only [Finset.range_zero, Finset.sum_empty, matPow]
      rw [matMul_zero_right]
      ext row column
      simp [sub]
  | k + 1 => by
      rw [Finset.sum_range_succ, matMul_add_right, matMul_geom_sum matrix k]
      have step : matMul (sub one matrix) (matPow matrix k)
          = sub (matPow matrix k) (matPow matrix (k + 1)) := by
        rw [matMul_sub_one, matPow_succ]
        rfl
      rw [step]
      ext row column
      simp only [Pi.add_apply, sub]
      ring

lemma geom_sum_matMul {n : Nat} (matrix : Matrix (n + 1)) :
    ∀ k, matMul (∑ j ∈ Finset.range k, matPow matrix j) (sub one matrix)
      = sub one (matPow matrix k)
  | 0 => by
      simp only [Finset.range_zero, Finset.sum_empty, matPow]
      rw [zero_matMul]
      ext row column
      simp [sub]
  | k + 1 => by
      rw [Finset.sum_range_succ, matMul_add_left, geom_sum_matMul matrix k]
      have step : matMul (matPow matrix k) (sub one matrix)
          = sub (matPow matrix k) (matPow matrix (k + 1)) := by
        rw [matMul_sub_right, matMul_one, matPow_comm matrix k, matPow_succ]
      rw [step]
      ext row column
      simp only [Pi.add_apply, sub]
      ring

/-- Book §2.7: if some power of `E` is a strict contraction, then `I - E` has a
two-sided inverse with a norm bound (the rational form of the spectral-radius
criterion `rho(E) < 1`). -/
theorem neumann_inverse_bound_of_power_contractive {n : Nat}
    (matrix : Matrix (n + 1)) (power : Nat)
    (contractive : matNorm (matPow matrix power) < 1) :
    ∃ inverse : Matrix (n + 1),
      matMul (sub one matrix) inverse = one ∧
      matMul inverse (sub one matrix) = one ∧
      matNorm inverse ≤
        matNorm (∑ j ∈ Finset.range power, matPow matrix j) /
          (1 - matNorm (matPow matrix power)) := by
  let geometric : Matrix (n + 1) :=
    ∑ j ∈ Finset.range power, matPow matrix j
  obtain ⟨power_inverse, power_right, power_left, power_bound⟩ :=
    neumann_inverse_bound (matPow matrix power) contractive
  have right_identity : matMul (sub one matrix) geometric =
      sub one (matPow matrix power) := matMul_geom_sum matrix power
  have left_identity : matMul geometric (sub one matrix) =
      sub one (matPow matrix power) := geom_sum_matMul matrix power
  have right_inverse :
      matMul (sub one matrix) (matMul geometric power_inverse) = one := by
    rw [← matMul_assoc, right_identity, power_right]
  have left_inverse :
      matMul (matMul power_inverse geometric) (sub one matrix) = one := by
    rw [matMul_assoc, left_identity, power_left]
  have equal : matMul geometric power_inverse =
      matMul power_inverse geometric := by
    calc
      matMul geometric power_inverse
          = matMul one (matMul geometric power_inverse) :=
            (one_matMul _).symm
      _ = matMul (matMul (matMul power_inverse geometric) (sub one matrix))
            (matMul geometric power_inverse) := by
            rw [left_inverse]
      _ = matMul (matMul power_inverse geometric)
            (matMul (sub one matrix) (matMul geometric power_inverse)) := by
            rw [matMul_assoc]
      _ = matMul (matMul power_inverse geometric) one := by
            rw [right_inverse]
      _ = matMul power_inverse geometric := matMul_one _
  have bound : matNorm (matMul geometric power_inverse) ≤
      matNorm geometric / (1 - matNorm (matPow matrix power)) := by
    calc
      matNorm (matMul geometric power_inverse)
          ≤ matNorm geometric * matNorm power_inverse := matNorm_matMul_le _ _
      _ ≤ matNorm geometric * (1 / (1 - matNorm (matPow matrix power))) :=
            mul_le_mul_of_nonneg_left power_bound (matNorm_nonneg _)
      _ = matNorm geometric / (1 - matNorm (matPow matrix power)) := by
            rw [one_div, div_eq_mul_inv]
  exact ⟨matMul geometric power_inverse, right_inverse, by rwa [← equal] at left_inverse,
    bound⟩

/-- The Schulz step `X ↦ X (2I − A X)` of (2.43). -/
def schulzStep {n : Nat} (matrix iterate : Matrix (n + 1)) : Matrix (n + 1) :=
  matMul iterate (sub (one + one) (matMul matrix iterate))

/-- Iterates of the Schulz method. -/
def schulzIterate {n : Nat} (matrix start : Matrix (n + 1)) :
    Nat → Matrix (n + 1)
  | 0 => start
  | k + 1 => schulzStep matrix (schulzIterate matrix start k)

/-- The residual `R_k = I − A X_k` of the Schulz method. -/
def schulzRemainder {n : Nat} (matrix start : Matrix (n + 1))
    (k : Nat) : Matrix (n + 1) :=
  sub one (matMul matrix (schulzIterate matrix start k))

lemma schulz_remainder_succ {n : Nat} (matrix start : Matrix (n + 1))
    (k : Nat) :
    schulzRemainder matrix start (k + 1) =
      matMul (schulzRemainder matrix start k) (schulzRemainder matrix start k) := by
  let residual := matMul matrix (schulzIterate matrix start k)
  have iterate_step : schulzIterate matrix start (k + 1) =
      matMul (schulzIterate matrix start k) (sub (one + one) residual) := rfl
  have assoc : matMul matrix
      (matMul (schulzIterate matrix start k) (sub (one + one) residual)) =
      matMul residual (sub (one + one) residual) := by
    rw [matMul_assoc]
  have left_expand : matMul residual (sub (one + one) residual) =
      sub (residual + residual) (matMul residual residual) := by
    rw [matMul_sub_right, matMul_add_right, matMul_one]
  have right_expand :
      matMul (sub one residual) (sub one residual) =
        sub (sub one residual) (sub residual (matMul residual residual)) := by
    rw [matMul_sub_left, one_matMul, matMul_sub_right, matMul_one]
  show sub one (matMul matrix (schulzIterate matrix start (k + 1))) =
    matMul (sub one residual) (sub one residual)
  rw [iterate_step, assoc, left_expand, right_expand]
  ext row column
  simp only [sub, Pi.add_apply]
  ring

lemma le_two_pow : ∀ k : Nat, k ≤ 2 ^ k
  | 0 => by simp
  | k + 1 => by
      have ih := le_two_pow k
      have positive : 0 < 2 ^ k := pow_pos (by norm_num) k
      rw [pow_succ]
      omega

lemma schulz_remainder_pow {n : Nat} (matrix start : Matrix (n + 1)) :
    ∀ k, matNorm (schulzRemainder matrix start k) ≤
      matNorm (schulzRemainder matrix start 0) ^ (2 ^ k)
  | 0 => by simp
  | k + 1 => by
      rw [schulz_remainder_succ]
      have square_bound :
          matNorm (matMul (schulzRemainder matrix start k)
            (schulzRemainder matrix start k))
            ≤ matNorm (schulzRemainder matrix start k) ^ 2 := by
        calc
          matNorm (matMul (schulzRemainder matrix start k)
              (schulzRemainder matrix start k))
              ≤ matNorm (schulzRemainder matrix start k) *
                matNorm (schulzRemainder matrix start k) :=
                matNorm_matMul_le _ _
          _ = matNorm (schulzRemainder matrix start k) ^ 2 := by ring
      calc
        matNorm (matMul (schulzRemainder matrix start k)
            (schulzRemainder matrix start k))
            ≤ matNorm (schulzRemainder matrix start k) ^ 2 := square_bound
        _ ≤ (matNorm (schulzRemainder matrix start 0) ^ (2 ^ k)) ^ 2 :=
            pow_le_pow_left₀ (matNorm_nonneg _) (schulz_remainder_pow matrix start k) 2
        _ = matNorm (schulzRemainder matrix start 0) ^ (2 ^ (k + 1)) := by
            rw [← pow_mul, pow_succ]

/-- Book §2.7: the Schulz iteration (2.43) converges to the inverse.  If the
initial residual is a strict contraction and `left_inverse` is a left inverse
of `A`, then the Schulz iterates approach `left_inverse` in norm. -/
theorem schulz_converges {n : Nat} (matrix start left_inverse : Matrix (n + 1))
    (contractive : matNorm (schulzRemainder matrix start 0) < 1)
    (left : matMul left_inverse matrix = one)
    {epsilon : ℚ} (epsilon_positive : 0 < epsilon) :
    ∃ k, matNorm (sub left_inverse (schulzIterate matrix start k)) ≤ epsilon := by
  have radius_nonnegative :
      0 ≤ matNorm (schulzRemainder matrix start 0) := matNorm_nonneg _
  have radius_le_one :
      matNorm (schulzRemainder matrix start 0) ≤ 1 := le_of_lt contractive
  have error_eq : ∀ k,
      sub left_inverse (schulzIterate matrix start k) =
        matMul left_inverse (schulzRemainder matrix start k) := by
    intro k
    show sub left_inverse (schulzIterate matrix start k) =
      matMul left_inverse
        (sub one (matMul matrix (schulzIterate matrix start k)))
    rw [matMul_sub_right, matMul_one, ← matMul_assoc, left, one_matMul]
  have norm_left_nonnegative : 0 ≤ matNorm left_inverse := matNorm_nonneg _
  by_cases left_zero : matNorm left_inverse = 0
  · refine ⟨0, ?_⟩
    rw [error_eq]
    have bound := matNorm_matMul_le left_inverse (schulzRemainder matrix start 0)
    rw [left_zero, zero_mul] at bound
    linarith
  · have left_positive : 0 < matNorm left_inverse :=
      lt_of_le_of_ne norm_left_nonnegative (Ne.symm left_zero)
    obtain ⟨k, below⟩ := exists_pow_lt_of_lt_one
      (div_pos epsilon_positive left_positive) contractive
    refine ⟨k, ?_⟩
    rw [error_eq]
    have decay := schulz_remainder_pow matrix start k
    have exponent_le : k ≤ 2 ^ k := le_two_pow k
    have remainder_le :
        matNorm (schulzRemainder matrix start 0) ^ (2 ^ k) ≤
          matNorm (schulzRemainder matrix start 0) ^ k :=
      pow_le_pow_of_le_one radius_nonnegative radius_le_one exponent_le
    have product_bound :
        matNorm left_inverse * matNorm (schulzRemainder matrix start 0) ^ (2 ^ k)
          ≤ matNorm left_inverse * matNorm (schulzRemainder matrix start 0) ^ k :=
      mul_le_mul_of_nonneg_left remainder_le norm_left_nonnegative
    have final_bound :
        matNorm left_inverse * matNorm (schulzRemainder matrix start 0) ^ k < epsilon := by
      have := mul_lt_mul_of_pos_left below left_positive
      rwa [mul_div_cancel₀ epsilon (ne_of_gt left_positive)] at this
    calc
      matNorm (matMul left_inverse (schulzRemainder matrix start k))
          ≤ matNorm left_inverse * matNorm (schulzRemainder matrix start k) :=
            matNorm_matMul_le _ _
      _ ≤ matNorm left_inverse *
            matNorm (schulzRemainder matrix start 0) ^ (2 ^ k) :=
            mul_le_mul_of_nonneg_left decay norm_left_nonnegative
      _ ≤ matNorm left_inverse *
            matNorm (schulzRemainder matrix start 0) ^ k := product_bound
      _ ≤ epsilon := le_of_lt final_bound

end

end Inverse

end NeumannRegularity

end IntvalpyKernel
