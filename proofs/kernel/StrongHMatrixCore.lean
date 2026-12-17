import kernel.NeumannInverse
import kernel.StrongRegularity

/-!
Book §2.9, theorem 2.9.4: algebraic core of
"`A` is strongly nonsingular iff `(mid A)^{-1} A` is an H-matrix".

For a point matrix `mid` with two-sided rational inverse `inverseMid` and a
nonnegative radius matrix `radius`, the members of the normalized interval
matrix `inverseMid (mid + [-radius, radius])` are `I + inverseMid * D` with
`|D| <= radius`, and its comparison matrix is `I - Q` with
`Q = |inverseMid| * radius` (definition 2.9.4 of the comparant).

This file proves the rational part of the equivalence:

* `I - Q` is an M-matrix (equivalently it has a positive vector `w` with
  `Q w < w`) implies that every `mid + D` with `|D| <= radius` has a
  two-sided rational inverse.  This is the book direction
  "`(mid A)^{-1} A` H-matrix implies `A` strongly nonsingular", with the
  H-matrix criterion expressed by Fan Tzu's positive-vector criterion.
* Conversely, strong nonsingularity implies that every normalized matrix
  `I + inverseMid * D` is nonsingular.

The reverse implication "strongly nonsingular implies `I - Q` is an
M-matrix" goes in the book through proposition 2.6.1 and
Perron-Frobenius (a positive invariant vector of `Q` below `1`); it is not
claimed here.  The statement is over finite rational matrices only and says
nothing about binary64 or compiled execution.
-/

namespace IntvalpyKernel

namespace StrongHMatrix

open BigOperators
open IntvalpyKernel.NeumannRegularity
open IntvalpyKernel.MMatrix
open IntvalpyKernel.StrongRegularity (absMatrix)

set_option maxHeartbeats 4000000

noncomputable section

/-- The contraction matrix `Q = |C| R` of the normalized interval matrix
`C (M + [-R, R])`, where `C` is the inverse of `M`. -/
def contractionMatrix {n : Nat}
    (inverseMid radius : Matrix (n + 1)) : Matrix (n + 1) :=
  matMul (absMatrix inverseMid) radius

lemma contractionMatrix_nonnegative {n : Nat}
    (inverseMid radius : Matrix (n + 1))
    (radius_nonneg : ∀ row column, 0 ≤ radius row column) :
    ∀ row column, 0 ≤ contractionMatrix inverseMid radius row column := by
  intro row column
  show 0 ≤ ∑ index, |inverseMid row index| * radius index column
  exact Finset.sum_nonneg (fun index _ =>
    mul_nonneg (abs_nonneg _) (radius_nonneg index column))

/-- Fan Tzu's criterion for the normalized comparant `I - Q`: it is an
M-matrix exactly when some positive `w` satisfies `Q w < w`. -/
lemma isMMatrix_iff_positive_witness {n : Nat}
    (inverseMid radius : Matrix (n + 1))
    (radius_nonneg : ∀ row column, 0 ≤ radius row column) :
    IsMMatrix (sub one (contractionMatrix inverseMid radius)) ↔
      ∃ weight : Vector (n + 1), (∀ index, 0 < weight index) ∧
        ∀ row,
          matVec (contractionMatrix inverseMid radius) weight row < weight row := by
  constructor
  · rintro ⟨_, weight, positive, image⟩
    refine ⟨weight, positive, fun row => ?_⟩
    have image_row := image row
    rw [Inverse.sub_one_matVec] at image_row
    simp only [Pi.sub_apply] at image_row
    show matVec (contractionMatrix inverseMid radius) weight row < weight row
    linarith
  · rintro ⟨weight, positive, contraction⟩
    refine ⟨?_, weight, positive, fun row => ?_⟩
    · intro row column different
      show one row column - contractionMatrix inverseMid radius row column ≤ 0
      rw [show one row column = (if column = row then (1 : ℚ) else 0) from rfl,
        if_neg (fun equal => different equal.symm)]
      have := contractionMatrix_nonnegative inverseMid radius radius_nonneg
        row column
      linarith
    · rw [Inverse.sub_one_matVec]
      show 0 < weight row - matVec (contractionMatrix inverseMid radius) weight row
      have := contraction row
      linarith

/-- Pointwise sum of matrix-vector products. -/
lemma matVec_add {n : Nat} (first second : Matrix n) (vector : Vector n) :
    matVec (fun row column => first row column + second row column) vector =
      matVec first vector + matVec second vector := by
  funext row
  show (∑ index, (first row index + second row index) * vector index) =
    (∑ index, first row index * vector index) +
      ∑ index, second row index * vector index
  rw [← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro index _
  rw [add_mul]

/-- Scaling a matrix-vector product. -/
lemma matVec_smul {n : Nat} (matrix : Matrix n) (scalar : ℚ)
    (vector : Vector n) :
    matVec matrix (fun index => scalar * vector index) =
      fun row => scalar * matVec matrix vector row := by
  funext row
  show (∑ index, matrix row index * (scalar * vector index)) =
    scalar * ∑ index, matrix row index * vector index
  rw [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro index _
  ring

/-- Weighted maximum principle: a nonnegative vector `|x|` dominated by
`Q |x|`, together with a positive `w` and `Q w < w`, must vanish. -/
lemma eq_zero_of_abs_le_matVec {n : Nat}
    (matrix : Matrix (n + 1))
    (matrix_nonneg : ∀ row column, 0 ≤ matrix row column)
    (weight : Vector (n + 1))
    (weight_positive : ∀ index, 0 < weight index)
    (contraction : ∀ row, matVec matrix weight row < weight row)
    (vector : Vector (n + 1))
    (bound : ∀ index,
      |vector index| ≤ matVec matrix (fun other => |vector other|) index) :
    vector = 0 := by
  by_contra nonzero
  have some_nonzero : ∃ index, vector index ≠ 0 := by
    by_contra absent
    apply nonzero
    funext index
    by_contra different
    exact absent ⟨index, different⟩
  obtain ⟨seed, seed_nonzero⟩ := some_nonzero
  have seed_positive : 0 < |vector seed| := abs_pos.mpr seed_nonzero
  let ratio := fun index => |vector index| / weight index
  obtain ⟨witness, _, maximal⟩ :=
    Finset.exists_max_image Finset.univ ratio Finset.univ_nonempty
  have witness_positive : 0 < ratio witness :=
    lt_of_lt_of_le
      (div_pos seed_positive (weight_positive seed))
      (maximal seed (Finset.mem_univ seed))
  have vector_bound : ∀ index,
      |vector index| ≤ ratio witness * weight index := by
    intro index
    have := maximal index (Finset.mem_univ index)
    have weight_one := weight_positive index
    calc
      |vector index|
          = ratio index * weight index := by
            show _ = (|vector index| / weight index) * weight index
            rw [div_mul_cancel₀ _ (ne_of_gt weight_one)]
      _ ≤ ratio witness * weight index :=
          mul_le_mul_of_nonneg_right this (le_of_lt weight_one)
  have witness_abs :
      |vector witness| = ratio witness * weight witness := by
    show _ = (|vector witness| / weight witness) * weight witness
    rw [div_mul_cancel₀ _ (ne_of_gt (weight_positive witness))]
  have monotone :
      matVec matrix (fun other => |vector other|) witness ≤
        matVec matrix (fun other => ratio witness * weight other) witness := by
    show (∑ other, matrix witness other * |vector other|) ≤
      ∑ other, matrix witness other * (ratio witness * weight other)
    apply Finset.sum_le_sum
    intro other _
    exact mul_le_mul_of_nonneg_left (vector_bound other)
      (matrix_nonneg witness other)
  have strict : |vector witness| < ratio witness * weight witness := by
    calc
      |vector witness|
          ≤ matVec matrix (fun other => |vector other|) witness :=
            bound witness
      _ ≤ matVec matrix (fun other => ratio witness * weight other) witness :=
            monotone
      _ = ratio witness * matVec matrix weight witness := by
            rw [matVec_smul]
      _ < ratio witness * weight witness :=
            mul_lt_mul_of_pos_left (contraction witness) witness_positive
  rw [witness_abs] at strict
  exact lt_irrefl _ strict

/-- A square rational matrix whose attached linear map is injective has a
two-sided rational inverse. -/
theorem injective_regular {n : Nat} (matrix : Matrix (n + 1))
    (injective : Function.Injective (Inverse.toLin matrix)) :
    ∃ inverse : Matrix (n + 1),
      matMul matrix inverse = one ∧ matMul inverse matrix = one := by
  let map := Inverse.toLin matrix
  have map_injective : Function.Injective map := injective
  have surjective : Function.Surjective map :=
    (LinearMap.injective_iff_surjective (f := map)).mp map_injective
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
  have left_inverse : matMul inverse matrix = one := by
    funext row column
    have fixed : matVec matrix
        (matVec inverse (matVec matrix (Pi.single column (1 : ℚ)))) =
        matVec matrix (Pi.single column (1 : ℚ)) := by
      calc
        matVec matrix
            (matVec inverse (matVec matrix (Pi.single column (1 : ℚ))))
            = matVec (matMul matrix inverse)
                (matVec matrix (Pi.single column (1 : ℚ))) := by
                rw [Inverse.matVec_matMul]
        _ = matVec one
              (matVec matrix (Pi.single column (1 : ℚ))) := by
                rw [right_inverse]
        _ = matVec matrix (Pi.single column (1 : ℚ)) :=
              Inverse.matVec_one _
    have solved : matVec inverse (matVec matrix (Pi.single column (1 : ℚ))) =
        (Pi.single column (1 : ℚ) : Inverse.RVector (n + 1)) := injective fixed
    have column_entry : matVec (matMul inverse matrix)
        (Pi.single column (1 : ℚ)) =
          (Pi.single column (1 : ℚ) : Inverse.RVector (n + 1)) := by
      rw [Inverse.matVec_matMul]
      exact solved
    have entry := congrFun column_entry row
    rw [matVec, Finset.sum_eq_single column] at entry
    · have simplified : matMul inverse matrix row column =
          (Pi.single column (1 : ℚ) : Inverse.RVector (n + 1)) row := by
        simpa using entry
      calc
        matMul inverse matrix row column
            = (Pi.single column (1 : ℚ) : Inverse.RVector (n + 1)) row :=
                simplified
        _ = one row column := Inverse.pi_single_eq_one row column
    · intro other _ different
      rw [Pi.single_eq_of_ne different]
      simp
    · intro absent
      exact absurd (Finset.mem_univ column) absent
  exact ⟨inverse, right_inverse, left_inverse⟩

/-- Positive weighted contraction: if `w > 0` and `Q w < w`, then every
`I + X` with `|X| <= Q` has a two-sided rational inverse. -/
theorem invertible_of_weighted_contraction {n : Nat}
    (inverseMid radius : Matrix (n + 1))
    (radius_nonneg : ∀ row column, 0 ≤ radius row column)
    (weight : Vector (n + 1))
    (weight_positive : ∀ index, 0 < weight index)
    (contraction : ∀ row,
      matVec (contractionMatrix inverseMid radius) weight row < weight row)
    (deviation : Matrix (n + 1))
    (deviation_bound : ∀ row column, |deviation row column| ≤
      contractionMatrix inverseMid radius row column) :
    ∃ inverse : Matrix (n + 1),
      matMul (fun row column => one row column + deviation row column)
        inverse = one ∧
      matMul inverse
        (fun row column => one row column + deviation row column) = one := by
  have injective : Function.Injective
      (Inverse.toLin (fun row column => one row column + deviation row column)) := by
    intro left right equal
    have difference :
      matVec (fun row column => one row column + deviation row column)
        (left - right) = 0 := by
      have applied : Inverse.toLin
          (fun row column => one row column + deviation row column)
          (left - right) = 0 := by
        rw [map_sub, equal, sub_self]
      simpa using applied
    have expanded : (left - right) + matVec deviation (left - right) = 0 := by
      have := difference
      rw [matVec_add, Inverse.matVec_one] at this
      exact this
    have fixed : matVec deviation (left - right) = -(left - right) := by
      funext index
      have := congrFun expanded index
      simp only [Pi.add_apply, Pi.zero_apply] at this
      show matVec deviation (left - right) index = -((left - right) index)
      linarith
    have abs_bound : ∀ index, |(left - right) index| ≤
        matVec (contractionMatrix inverseMid radius)
          (fun other => |(left - right) other|) index := by
      intro index
      calc
        |(left - right) index|
            = |matVec deviation (left - right) index| := by
              rw [fixed]
              simp only [Pi.neg_apply, abs_neg]
        _ = |∑ other, deviation index other * (left - right) other| := rfl
        _ ≤ ∑ other, |deviation index other * (left - right) other| :=
            Finset.abs_sum_le_sum_abs _ _
        _ = ∑ other, |deviation index other| * |(left - right) other| := by
            apply Finset.sum_congr rfl
            intro other _
            rw [abs_mul]
        _ ≤ ∑ other, contractionMatrix inverseMid radius index other *
              |(left - right) other| := by
            apply Finset.sum_le_sum
            intro other _
            exact mul_le_mul_of_nonneg_right (deviation_bound index other)
              (abs_nonneg _)
        _ = matVec (contractionMatrix inverseMid radius)
              (fun other => |(left - right) other|) index := rfl
    have zero : left - right = 0 :=
      eq_zero_of_abs_le_matVec (contractionMatrix inverseMid radius)
        (contractionMatrix_nonnegative inverseMid radius radius_nonneg)
        weight weight_positive contraction (left - right) abs_bound
    exact sub_eq_zero.mp zero
  exact injective_regular _ injective

/-- Book theorem 2.9.4, H-matrix direction: if the comparison matrix
`I - Q` of the normalized interval matrix is an M-matrix, then `A` is
strongly nonsingular. -/
theorem m_matrix_implies_strongly_nonsingular {n : Nat}
    (mid inverseMid radius : Matrix (n + 1))
    (mid_left : matMul inverseMid mid = one)
    (mid_right : matMul mid inverseMid = one)
    (radius_nonneg : ∀ row column, 0 ≤ radius row column)
    (criterion : IsMMatrix (sub one (contractionMatrix inverseMid radius))) :
    ∀ deviation : Matrix (n + 1),
      (∀ row column, |deviation row column| ≤ radius row column) →
      ∃ inverse : Matrix (n + 1),
        matMul (fun row column => mid row column + deviation row column)
          inverse = one ∧
        matMul inverse
          (fun row column => mid row column + deviation row column) = one := by
  obtain ⟨weight, weight_positive, contraction⟩ :=
    (isMMatrix_iff_positive_witness inverseMid radius radius_nonneg).mp
      criterion
  intro deviation deviation_bound
  have normalized_bound : ∀ row column,
      |matMul inverseMid deviation row column| ≤
        contractionMatrix inverseMid radius row column :=
    StrongRegularity.abs_matMul_le inverseMid deviation radius deviation_bound
  obtain ⟨normalized_inverse, normalized_right, normalized_left⟩ :=
    invertible_of_weighted_contraction inverseMid radius radius_nonneg weight
      weight_positive contraction (matMul inverseMid deviation) normalized_bound
  have expand : (fun row column => mid row column + deviation row column) =
      matMul mid (fun row column => one row column +
        matMul inverseMid deviation row column) := by
    funext row column
    show mid row column + deviation row column =
      ∑ index, mid row index *
        (one index column + matMul inverseMid deviation index column)
    rw [show (∑ index, mid row index *
          (one index column + matMul inverseMid deviation index column))
        = (∑ index, mid row index * one index column) +
          ∑ index, mid row index * matMul inverseMid deviation index column
        from by
          rw [← Finset.sum_add_distrib]
          apply Finset.sum_congr rfl
          intro index _
          ring]
    have first : (∑ index, mid row index * one index column) = mid row column := by
      rw [Finset.sum_eq_single column]
      · show mid row column * (if column = column then (1 : ℚ) else 0) =
          mid row column
        rw [if_pos rfl, mul_one]
      · intro other _ different
        have : one other column = 0 := by
          show (if column = other then (1 : ℚ) else 0) = 0
          exact if_neg (Ne.symm different)
        rw [this, mul_zero]
      · intro absent
        exact absurd (Finset.mem_univ column) absent
    have second : (∑ index, mid row index *
        matMul inverseMid deviation index column) = deviation row column := by
      show matMul mid (matMul inverseMid deviation) row column =
        deviation row column
      rw [← matMul_assoc, mid_right, Inverse.one_matMul]
    rw [first, second]
  refine ⟨matMul normalized_inverse inverseMid, ?_, ?_⟩
  · rw [expand]
    calc
      matMul (matMul mid (fun row column => one row column +
          matMul inverseMid deviation row column))
          (matMul normalized_inverse inverseMid)
          = matMul mid (matMul (fun row column => one row column +
              matMul inverseMid deviation row column)
              (matMul normalized_inverse inverseMid)) :=
            matMul_assoc _ _ _
      _ = matMul mid (matMul (matMul (fun row column => one row column +
              matMul inverseMid deviation row column) normalized_inverse)
              inverseMid) := by rw [matMul_assoc]
      _ = matMul mid (matMul one inverseMid) := by rw [normalized_right]
      _ = matMul mid inverseMid := by rw [Inverse.one_matMul]
      _ = one := mid_right
  · rw [expand]
    calc
      matMul (matMul normalized_inverse inverseMid)
          (matMul mid (fun row column => one row column +
            matMul inverseMid deviation row column))
          = matMul normalized_inverse (matMul inverseMid
              (matMul mid (fun row column => one row column +
                matMul inverseMid deviation row column))) := by
            rw [matMul_assoc]
      _ = matMul normalized_inverse (matMul (matMul inverseMid mid)
              (fun row column => one row column +
                matMul inverseMid deviation row column)) := by
            rw [matMul_assoc]
      _ = matMul normalized_inverse (matMul one (fun row column =>
              one row column + matMul inverseMid deviation row column)) := by
            rw [mid_left]
      _ = matMul normalized_inverse (fun row column =>
              one row column + matMul inverseMid deviation row column) := by
            rw [Inverse.one_matMul]
      _ = one := normalized_left

/-- Book theorem 2.9.4, forward half: strong nonsingularity of
`M + [-R, R]` implies that every normalized matrix `I + C D` is
nonsingular. -/
theorem strongly_nonsingular_normalized_nonsingular {n : Nat}
    (mid inverseMid radius : Matrix (n + 1))
    (mid_left : matMul inverseMid mid = one)
    (mid_right : matMul mid inverseMid = one)
    (strong : ∀ deviation : Matrix (n + 1),
      (∀ row column, |deviation row column| ≤ radius row column) →
      ∃ inverse : Matrix (n + 1),
        matMul (fun row column => mid row column + deviation row column)
          inverse = one ∧
        matMul inverse
          (fun row column => mid row column + deviation row column) = one)
    (deviation : Matrix (n + 1))
    (deviation_bound : ∀ row column, |deviation row column| ≤ radius row column) :
    ∃ inverse : Matrix (n + 1),
      matMul (fun row column => one row column +
        matMul inverseMid deviation row column) inverse = one ∧
      matMul inverse (fun row column => one row column +
        matMul inverseMid deviation row column) = one := by
  obtain ⟨point_inverse, point_right, point_left⟩ :=
    strong deviation deviation_bound
  have expand : (fun row column => one row column +
      matMul inverseMid deviation row column) =
      matMul inverseMid (fun row column => mid row column +
        deviation row column) := by
    funext row column
    show one row column + ∑ index,
        inverseMid row index * deviation index column =
      ∑ index, inverseMid row index *
        (mid index column + deviation index column)
    rw [show (∑ index, inverseMid row index *
          (mid index column + deviation index column))
        = (∑ index, inverseMid row index * mid index column) +
          ∑ index, inverseMid row index * deviation index column
        from by
          rw [← Finset.sum_add_distrib]
          apply Finset.sum_congr rfl
          intro index _
          ring]
    have first : (∑ index, inverseMid row index * mid index column) =
        one row column := by
      show matMul inverseMid mid row column = one row column
      rw [mid_left]
    rw [first]
  refine ⟨matMul point_inverse mid, ?_, ?_⟩
  · rw [expand]
    calc
      matMul (matMul inverseMid (fun row column => mid row column +
          deviation row column)) (matMul point_inverse mid)
          = matMul inverseMid (matMul (fun row column => mid row column +
              deviation row column) (matMul point_inverse mid)) :=
            matMul_assoc _ _ _
      _ = matMul inverseMid (matMul (matMul (fun row column => mid row column +
              deviation row column) point_inverse) mid) := by rw [matMul_assoc]
      _ = matMul inverseMid (matMul one mid) := by rw [point_right]
      _ = matMul inverseMid mid := by rw [Inverse.one_matMul]
      _ = one := mid_left
  · rw [expand]
    calc
      matMul (matMul point_inverse mid) (matMul inverseMid
          (fun row column => mid row column + deviation row column))
          = matMul point_inverse (matMul mid (matMul inverseMid
              (fun row column => mid row column + deviation row column))) := by
            rw [matMul_assoc]
      _ = matMul point_inverse (matMul (matMul mid inverseMid)
              (fun row column => mid row column + deviation row column)) := by
            rw [matMul_assoc]
      _ = matMul point_inverse (matMul one (fun row column => mid row column +
              deviation row column)) := by rw [mid_right]
      _ = matMul point_inverse (fun row column => mid row column +
              deviation row column) := by rw [Inverse.one_matMul]
      _ = one := point_left

end

end StrongHMatrix

end IntvalpyKernel
