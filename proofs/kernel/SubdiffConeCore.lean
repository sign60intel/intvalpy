import kernel.KrawczykMetricCore

/-!
Book §12.5, theorem 12.5.1: the subdifferential Newton method for formal
solutions.  The book assumes row-wise homogeneity (12.35) of the Kaucher
matrix `C`, nonsingularity of the induced `2n x 2n` matrix
`[[(pro C)+, (pro C)-], [(pro C)-, (pro C)+]] - I` and sufficient narrowness,
which is the requirement that the convex hull in (12.59) of the cones
`S^{-1} K<<` is itself a cone.

This file machine-checks the rational algebraic core:

* `properProjection_proper`, `properProjection_of_proper`,
  `properProjection_of_improper` and `rowHomogeneous_projection`: the proper
  projection is proper, and for a row-wise homogeneous matrix it acts on each
  row as the identity or the duality map (12.35);
* `cone_combination_add`, `cone_combination_smul` and
  `pointed_of_positive_witness`: a finitely generated cone
  `{sum_k lambda_k g_k | lambda_k >= 0}` with a vector `c` positive on every
  generator is pointed (`y` and `-y` in the cone imply `y = 0`);
* `cone_order_antisymmetric`: consequently the relation `y <= z` given by
  `z - y` in the cone is antisymmetric, i.e. defines a partial order;
* `midpoint_generator_margin`: for a nonsingular point matrix `S0` and a
  sign vector `s` with `s_j^2 = 1`, the dual witness `c = S0^T s` has
  product `1` with every generator `S0^{-1} (s_j e_j)` of `S0^{-1} K<<`.

The induced `2n x 2n` interval matrix itself, the Neumann bound extending
the margin to all point matrices of a narrow interval matrix, convergence of
the SubDiff iteration and the real-valued interior of the cone are not
claimed.
-/

namespace IntvalpyKernel

namespace SubdiffCone

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.NeumannRegularity

set_option maxHeartbeats 1000000

noncomputable section

/-- Proper projection: an improper interval is replaced by its dual. -/
def properProjection (interval : Interval) : Interval :=
  if interval.lower ≤ interval.upper then interval else dual interval

lemma properProjection_proper (interval : Interval) :
    (properProjection interval).IsProper := by
  show (properProjection interval).lower ≤ (properProjection interval).upper
  unfold properProjection
  split_ifs with proper
  · exact proper
  · show interval.upper ≤ interval.lower
    exact le_of_not_ge proper

lemma properProjection_of_proper {interval : Interval}
    (proper : interval.IsProper) :
    properProjection interval = interval := by
  unfold properProjection
  rw [if_pos (show interval.lower ≤ interval.upper from proper)]

lemma properProjection_of_improper {interval : Interval}
    (improper : ¬ interval.IsProper) :
    properProjection interval = dual interval := by
  unfold properProjection
  rw [if_neg (show ¬ interval.lower ≤ interval.upper from improper)]

/-- Row-wise homogeneity (12.35): every row consists of proper intervals or
of improper ones. -/
def RowHomogeneous {n : Nat} (matrix : Fin n → Fin n → Interval) : Prop :=
  ∀ row, (∀ column, (matrix row column).IsProper) ∨
    ∀ column, ¬ (matrix row column).IsProper

lemma rowHomogeneous_projection {n : Nat}
    (matrix : Fin n → Fin n → Interval)
    (homogeneous : RowHomogeneous matrix) :
    ∀ row column,
      properProjection (matrix row column) = matrix row column ∨
      properProjection (matrix row column) = dual (matrix row column) := by
  intro row column
  rcases homogeneous row with proper | improper
  · left
    exact properProjection_of_proper (proper column)
  · right
    exact properProjection_of_improper (improper column)

/-- The rational dot product of two vectors. -/
def dot {m : Nat} (left right : Vector m) : ℚ :=
  ∑ index, left index * right index

/-- Transpose of a rational matrix. -/
def transpose {n : Nat} (matrix : Matrix n) : Matrix n :=
  fun row column => matrix column row

lemma dot_comm {m : Nat} (left right : Vector m) :
    dot left right = dot right left := by
  show (∑ index, left index * right index) =
    ∑ index, right index * left index
  apply Finset.sum_congr rfl
  intro index _
  ring

lemma dot_sum_smul {ι : Type} [Fintype ι] {m : Nat}
    (witness : Vector m) (weight : ι → ℚ) (generators : ι → Vector m) :
    dot witness (∑ index, weight index • generators index) =
      ∑ index, weight index * dot witness (generators index) := by
  unfold dot
  simp only [Finset.sum_apply, Pi.smul_apply, smul_eq_mul]
  have left_expand :
      (∑ coordinate, witness coordinate *
        ∑ index, weight index * generators index coordinate) =
      ∑ coordinate, ∑ index,
        witness coordinate * (weight index * generators index coordinate) := by
    apply Finset.sum_congr rfl
    intro coordinate _
    rw [Finset.mul_sum]
  have right_expand :
      (∑ index, weight index *
        ∑ coordinate, witness coordinate * generators index coordinate) =
      ∑ index, ∑ coordinate,
        weight index * (witness coordinate * generators index coordinate) := by
    apply Finset.sum_congr rfl
    intro index _
    rw [Finset.mul_sum]
  rw [left_expand, right_expand, Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro index _
  apply Finset.sum_congr rfl
  intro coordinate _
  ring

lemma dot_matVec_transpose {n : Nat} (matrix : Matrix n)
    (left right : Vector n) :
    dot (matVec (transpose matrix) left) right =
      dot left (matVec matrix right) := by
  show (∑ index, (∑ other, matrix other index * left other) * right index) =
    ∑ index, left index * ∑ other, matrix index other * right other
  calc
    (∑ index, (∑ other, matrix other index * left other) * right index)
        = ∑ index, ∑ other,
            (matrix other index * left other) * right index := by
          apply Finset.sum_congr rfl
          intro index _
          rw [Finset.sum_mul]
    _ = ∑ other, ∑ index,
            (matrix other index * left other) * right index :=
          Finset.sum_comm
    _ = ∑ other, left other *
            ∑ index, matrix other index * right index := by
          apply Finset.sum_congr rfl
          intro other _
          rw [Finset.mul_sum]
          apply Finset.sum_congr rfl
          intro index _
          ring

/-- A vector is a nonnegative combination of the generators. -/
def ConeCombination {ι : Type} [Fintype ι] {m : Nat}
    (generators : ι → Vector m) (vector : Vector m) : Prop :=
  ∃ weight : ι → ℚ, (∀ index, 0 ≤ weight index) ∧
    vector = ∑ index, weight index • generators index

lemma cone_combination_zero {ι : Type} [Fintype ι] {m : Nat}
    (generators : ι → Vector m) :
    ConeCombination generators 0 := by
  refine ⟨fun _ => 0, fun _ => le_rfl, ?_⟩
  funext index
  simp

lemma cone_combination_add {ι : Type} [Fintype ι] {m : Nat}
    {generators : ι → Vector m} {left right : Vector m}
    (left_member : ConeCombination generators left)
    (right_member : ConeCombination generators right) :
    ConeCombination generators (left + right) := by
  obtain ⟨left_weight, left_nonneg, left_eq⟩ := left_member
  obtain ⟨right_weight, right_nonneg, right_eq⟩ := right_member
  refine ⟨fun index => left_weight index + right_weight index,
    fun index => add_nonneg (left_nonneg index) (right_nonneg index), ?_⟩
  rw [left_eq, right_eq]
  funext coordinate
  simp only [Pi.add_apply, Finset.sum_apply, Pi.smul_apply, smul_eq_mul,
    add_mul]
  rw [← Finset.sum_add_distrib]

lemma cone_combination_smul {ι : Type} [Fintype ι] {m : Nat}
    {generators : ι → Vector m} {vector : Vector m} (scalar : ℚ)
    (nonnegative : 0 ≤ scalar)
    (member : ConeCombination generators vector) :
    ConeCombination generators (scalar • vector) := by
  obtain ⟨weight, weight_nonneg, vector_eq⟩ := member
  refine ⟨fun index => scalar * weight index,
    fun index => mul_nonneg nonnegative (weight_nonneg index), ?_⟩
  rw [vector_eq, Finset.smul_sum]
  apply Finset.sum_congr rfl
  intro index _
  show scalar • (weight index • generators index) =
    (scalar * weight index) • generators index
  rw [smul_smul]

/-- A finitely generated cone with a vector positive on every generator is
pointed: it contains no opposite pair except zero. -/
theorem pointed_of_positive_witness {ι : Type} [Fintype ι] {m : Nat}
    (generators : ι → Vector m) (witness : Vector m)
    (positive : ∀ index, 0 < dot witness (generators index))
    {vector : Vector m}
    (inside : ConeCombination generators vector)
    (opposite : ConeCombination generators (fun index => -vector index)) :
    vector = 0 := by
  obtain ⟨left_weight, left_nonneg, left_eq⟩ := inside
  obtain ⟨right_weight, right_nonneg, right_eq⟩ := opposite
  have left_dot : dot witness vector =
      ∑ index, left_weight index * dot witness (generators index) := by
    rw [left_eq]
    exact dot_sum_smul witness left_weight generators
  have right_dot : dot witness (fun index => -vector index) =
      ∑ index, right_weight index * dot witness (generators index) := by
    rw [right_eq]
    exact dot_sum_smul witness right_weight generators
  have dot_nonneg : 0 ≤ dot witness vector := by
    rw [left_dot]
    exact Finset.sum_nonneg (fun index _ =>
      mul_nonneg (left_nonneg index) (le_of_lt (positive index)))
  have dot_nonpositive : dot witness vector ≤ 0 := by
    have negated : dot witness (fun index => -vector index) =
        -dot witness vector := by
      show (∑ index, witness index * -vector index) =
        -(∑ index, witness index * vector index)
      rw [← Finset.sum_neg_distrib]
      apply Finset.sum_congr rfl
      intro index _
      ring
    have opposite_nonneg : 0 ≤ dot witness (fun index => -vector index) := by
      rw [right_dot]
      exact Finset.sum_nonneg (fun index _ =>
        mul_nonneg (right_nonneg index) (le_of_lt (positive index)))
    linarith
  have dot_zero : dot witness vector = 0 :=
    le_antisymm dot_nonpositive dot_nonneg
  have weight_zero : ∀ index, left_weight index = 0 := by
    intro index
    have sum_zero : (∑ other,
        left_weight other * dot witness (generators other)) = 0 := by
      rw [← left_dot]
      exact dot_zero
    have term_nonneg : ∀ other,
        0 ≤ left_weight other * dot witness (generators other) := fun other =>
      mul_nonneg (left_nonneg other) (le_of_lt (positive other))
    have term_le : left_weight index * dot witness (generators index) ≤
        ∑ other, left_weight other * dot witness (generators other) :=
      Finset.single_le_sum (fun other _ => term_nonneg other)
        (Finset.mem_univ index)
    rw [sum_zero] at term_le
    have term_zero : left_weight index * dot witness (generators index) = 0 :=
      le_antisymm term_le (term_nonneg index)
    exact (mul_eq_zero.mp term_zero).resolve_right
      (ne_of_gt (positive index))
  rw [left_eq]
  funext coordinate
  simp only [weight_zero, zero_smul, Finset.sum_const_zero, Pi.zero_apply]

/-- The order relation induced by a cone: `y` precedes `z` when `z - y` lies
in the cone. -/
def ConeOrder {ι : Type} [Fintype ι] {m : Nat}
    (generators : ι → Vector m) (lower upper : Vector m) : Prop :=
  ConeCombination generators (fun index => upper index - lower index)

/-- The order of a pointed cone is antisymmetric. -/
theorem cone_order_antisymmetric {ι : Type} [Fintype ι] {m : Nat}
    (generators : ι → Vector m) (witness : Vector m)
    (positive : ∀ index, 0 < dot witness (generators index))
    {lower upper : Vector m}
    (forward : ConeOrder generators lower upper)
    (backward : ConeOrder generators upper lower) :
    lower = upper := by
  have difference_zero : (fun index => upper index - lower index) = 0 :=
    pointed_of_positive_witness generators witness positive forward (by
      have opposite : (fun index => -((fun coordinate =>
          upper coordinate - lower coordinate) index)) =
          (fun index => lower index - upper index) := by
        funext index
        simp only [Pi.neg_apply]
        ring
      rw [opposite]
      exact backward)
  funext index
  have := congrFun difference_zero index
  simp only [Pi.zero_apply] at this
  linarith

/-- At the midpoint matrix, the dual witness `S0^T s` has product `1` with
every generator `S0^{-1} (s_j e_j)` of the cone `S0^{-1} K<<`. -/
theorem midpoint_generator_margin {n : Nat}
    (mid inverseMid : Matrix (n + 1))
    (mid_right : matMul mid inverseMid = one)
    (sign : Vector (n + 1)) (unit : ∀ index, sign index * sign index = 1)
    (column : Fin (n + 1)) :
    dot (matVec (transpose mid) sign)
      (matVec inverseMid
        (fun index => if index = column then sign column else 0)) = 1 := by
  have basis : (fun index : Fin (n + 1) =>
      if index = column then sign column else 0) =
      (Pi.single column (sign column) : Vector (n + 1)) := by
    funext index
    by_cases same : index = column
    · rw [same, if_pos rfl, Pi.single_eq_same]
    · rw [if_neg same, Pi.single_eq_of_ne same]
  rw [basis, dot_matVec_transpose, ← Inverse.matVec_matMul, mid_right,
    Inverse.matVec_one]
  show (∑ index, sign index * (Pi.single column (sign column) :
    Vector (n + 1)) index) = 1
  rw [Finset.sum_eq_single column]
  · rw [Pi.single_eq_same]
    exact unit column
  · intro other _ different
    rw [Pi.single_eq_of_ne different, mul_zero]
  · intro absent
    exact absurd (Finset.mem_univ column) absent

end

end SubdiffCone

end IntvalpyKernel
