import kernel.NeumannInverse
import kernel.IntervalNormCore
import kernel.CenteredFormCore

/-!
Book §5.8: the explicit initial estimate for a solution of `A x = b` under a
Neumann contraction `η = ‖I − ΛA‖∞ < 1` (proposition 5.8.1).

For point rational matrices `A`, `Λ` and vectors `b`, `x` with `A x = b`, if
`‖I − ΛA‖∞ < 1` then `‖x‖∞ ≤ ‖Λb‖∞ / (1 − ‖I − ΛA‖∞)`, where `‖·‖∞` is the
Chebyshev vector norm and the row-sum matrix norm of `kernel.NeumannRegularity`.

This file machine-checks proposition 5.8.1 over finite rational data and the
interval version of proposition 5.8.2: for a proper interval matrix `A` and
interval right-hand side `b`, if the Chebyshev norm of `I − ΛA` (the maximum
row sum of magnitudes) is below one, then every point of `Ξuni(A, b)` lies in
the box `[−θ, θ]` with `θ = ‖Λb‖∞ / (1 − ‖I − ΛA‖∞)`. The proof bounds the
point norms of a member system by the interval norms and applies 5.8.1. The
Krawczyk refinement, the choice of the optimal norm, and any binary64 or
compiled execution are not claimed.
-/

namespace IntvalpyKernel

namespace NeumannRegularity

namespace InitialEstimate

open BigOperators
open _root_.IntvalpyKernel.NeumannRegularity.Inverse
  (sub_one_matVec matVec_matMul matNorm_nonneg)

set_option maxHeartbeats 800000

lemma vecNorm_add_le {n : Nat} (left right : Vector (n + 1)) :
    vecNorm (left + right) ≤ vecNorm left + vecNorm right := by
  have hle : ∀ index : Fin (n + 1),
      |(left + right) index| ≤ vecNorm left + vecNorm right := by
    intro index
    have hleft := le_vecNorm left index
    have hright := le_vecNorm right index
    calc
      |(left + right) index| = |left index + right index| := rfl
      _ ≤ |left index| + |right index| := abs_add_le _ _
      _ ≤ vecNorm left + vecNorm right := add_le_add hleft hright
  unfold vecNorm
  exact Finset.sup'_le _ _ (fun index _ => hle index)

lemma vecNorm_sub_le {n : Nat} (left right : Vector (n + 1)) :
    vecNorm (left - right) ≤ vecNorm left + vecNorm right := by
  have hneg : vecNorm (-right) = vecNorm right := by
    unfold vecNorm
    apply Finset.sup'_congr _ rfl
    intro index _
    rw [Pi.neg_apply, abs_neg]
  have hrewrite : left - right = left + -right := sub_eq_add_neg _ _
  rw [hrewrite]
  calc
    vecNorm (left + -right) ≤ vecNorm left + vecNorm (-right) := vecNorm_add_le _ _
    _ = vecNorm left + vecNorm right := by rw [hneg]

/-- Proposition 5.8.1: the explicit norm estimate under a Neumann
contraction. -/
theorem neumann_initial_estimate {n : Nat} (matrix precondition : Matrix (n + 1))
    (rhs point : Vector (n + 1))
    (solves : matVec matrix point = rhs)
    (contractive : matNorm (sub one (matMul precondition matrix)) < 1) :
    vecNorm point ≤ vecNorm (matVec precondition rhs) /
      (1 - matNorm (sub one (matMul precondition matrix))) := by
  set contraction := sub one (matMul precondition matrix) with hcontraction_def
  have hdecompose : point = matVec precondition rhs + matVec contraction point := by
    have hunfold : matVec contraction point =
        point - matVec (matMul precondition matrix) point :=
      sub_one_matVec (matMul precondition matrix) point
    rw [hunfold, matVec_matMul, solves]
    abel
  have hnorm : vecNorm point ≤ vecNorm (matVec precondition rhs) +
      matNorm contraction * vecNorm point := by
    calc
      vecNorm point = vecNorm (matVec precondition rhs + matVec contraction point) :=
        congrArg vecNorm hdecompose
      _ ≤ vecNorm (matVec precondition rhs) + vecNorm (matVec contraction point) :=
        vecNorm_add_le _ _
      _ ≤ vecNorm (matVec precondition rhs) + matNorm contraction * vecNorm point := by
        have := vecNorm_matVec_le contraction point
        linarith
  have hnonnegative : 0 ≤ matNorm contraction := matNorm_nonneg contraction
  have hcontraction : matNorm contraction < 1 := contractive
  have hpositive : 0 < 1 - matNorm contraction := by linarith
  rw [le_div_iff₀ hpositive]
  linarith

open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalNormCore (mag)
open _root_.IntvalpyKernel.CenteredFormCore
  (standardLower_le_mul mul_le_standardUpper)

abbrev IMatrix (n : Nat) := Fin (n + 1) → Fin (n + 1) → Interval
abbrev IVector (n : Nat) := Fin (n + 1) → Interval

/-- Interval matrix times interval vector. -/
def iMatVec {n : Nat} (matrix : IMatrix n) (vector : IVector n) : IVector n :=
  fun row =>
    { lower := ∑ column, (Interval.irMul (matrix row column) (vector column)).lower,
      upper := ∑ column, (Interval.irMul (matrix row column) (vector column)).upper }

/-- Interval matrix times interval matrix. -/
def iMatMul {n : Nat} (left right : IMatrix n) : IMatrix n :=
  fun row column =>
    { lower := ∑ index, (Interval.irMul (left row index) (right index column)).lower,
      upper := ∑ index, (Interval.irMul (left row index) (right index column)).upper }

/-- Endpointwise difference of interval matrices. -/
def iSub {n : Nat} (left right : IMatrix n) : IMatrix n :=
  fun row column => Interval.sub (left row column) (right row column)

/-- The interval identity matrix. -/
def iOne (n : Nat) : IMatrix n :=
  fun row column =>
    if column = row then ⟨1, 1⟩ else ⟨0, 0⟩

/-- Chebyshev norm of an interval matrix: the maximum row sum of magnitudes. -/
def iMatNorm {n : Nat} (matrix : IMatrix n) : ℚ :=
  Finset.univ.sup' Finset.univ_nonempty
    (fun row => ∑ column, mag (matrix row column))

/-- Chebyshev norm of an interval vector: the maximum magnitude. -/
def iVecNorm {n : Nat} (vector : IVector n) : ℚ :=
  Finset.univ.sup' Finset.univ_nonempty (fun row => mag (vector row))

/-- Entrywise membership in an interval matrix. -/
def IMatrixMember {n : Nat} (outer : IMatrix n) (inner : Matrix (n + 1)) : Prop :=
  ∀ row column,
    (outer row column).lower ≤ inner row column ∧
      inner row column ≤ (outer row column).upper

/-- Entrywise membership in an interval vector. -/
def IVectorMember {n : Nat} (outer : IVector n) (inner : Vector (n + 1)) : Prop :=
  ∀ row, (outer row).lower ≤ inner row ∧ inner row ≤ (outer row).upper

lemma iOne_proper {n : Nat} (row column : Fin (n + 1)) :
    (iOne n row column).IsProper := by
  unfold iOne
  by_cases h : column = row
  · rw [ite_eq_left h]
    exact le_rfl
  · rw [ite_eq_right h]
    exact le_rfl

lemma iMatNorm_nonneg {n : Nat} (matrix : IMatrix n) : 0 ≤ iMatNorm matrix :=
  le_trans
    (Finset.sum_nonneg (fun _ _ =>
      le_trans (abs_nonneg _) (le_max_left _ _)))
    (Finset.le_sup' (fun row => ∑ column, mag (matrix row column))
      (Finset.mem_univ (0 : Fin (n + 1))))

lemma iVecNorm_nonneg {n : Nat} (vector : IVector n) : 0 ≤ iVecNorm vector :=
  le_trans (le_trans (abs_nonneg _) (le_max_left _ _))
    (Finset.le_sup' (fun row => mag (vector row))
      (Finset.mem_univ (0 : Fin (n + 1))))

lemma le_iVecNorm {n : Nat} (vector : IVector n) (row : Fin (n + 1)) :
    mag (vector row) ≤ iVecNorm vector :=
  Finset.le_sup' (fun index => mag (vector index)) (Finset.mem_univ row)

lemma abs_le_mag {interval : Interval} (proper : interval.IsProper)
    {value : ℚ} (member : interval.lower ≤ value ∧ value ≤ interval.upper) :
    |value| ≤ mag interval := by
  have hproper : interval.lower ≤ interval.upper := proper
  rw [mag]
  apply abs_le.mpr
  constructor
  · have h1 := neg_abs_le interval.lower
    have h2 := le_max_left |interval.lower| |interval.upper|
    linarith [member.1]
  · have h1 := le_abs_self interval.upper
    have h2 := le_max_right |interval.lower| |interval.upper|
    linarith [member.2]

lemma vecNorm_member_le {n : Nat} (outer : IVector n) (inner : Vector (n + 1))
    (proper : ∀ row, (outer row).IsProper)
    (member : IVectorMember outer inner) :
    vecNorm inner ≤ iVecNorm outer := by
  unfold vecNorm
  apply Finset.sup'_le
  intro row _
  exact le_trans (abs_le_mag (proper row) (member row))
    (Finset.le_sup' (fun index => mag (outer index)) (Finset.mem_univ row))

lemma matNorm_member_le {n : Nat} (outer : IMatrix n) (inner : Matrix (n + 1))
    (proper : ∀ row column, (outer row column).IsProper)
    (member : IMatrixMember outer inner) :
    matNorm inner ≤ iMatNorm outer := by
  unfold matNorm rowSum iMatNorm
  apply Finset.sup'_le
  intro row _
  calc ∑ column, |inner row column|
      ≤ ∑ column, mag (outer row column) :=
        Finset.sum_le_sum (fun column _ =>
          abs_le_mag (proper row column) (member row column))
    _ ≤ Finset.univ.sup' Finset.univ_nonempty
          (fun index => ∑ column, mag (outer index column)) :=
        Finset.le_sup' (fun index => ∑ column, mag (outer index column))
          (Finset.mem_univ row)

lemma iMatMul_proper {n : Nat} (left right : IMatrix n) :
    ∀ row column, (iMatMul left right row column).IsProper := by
  intro row column
  show (∑ index, (Interval.irMul (left row index) (right index column)).lower) ≤
    ∑ index, (Interval.irMul (left row index) (right index column)).upper
  exact Finset.sum_le_sum (fun index _ => by
    change Interval.standardLower (left row index) (right index column) ≤
      Interval.standardUpper (left row index) (right index column)
    unfold Interval.standardLower Interval.standardUpper
    exact le_trans (min_le_left _ _)
      (le_trans (min_le_left _ _)
        (le_trans (le_max_left _ _) (le_max_left _ _))))

lemma iSub_iOne_proper {n : Nat} (matrix : IMatrix n)
    (hmatrix : ∀ row column, (matrix row column).IsProper) :
    ∀ row column, (iSub (iOne n) matrix row column).IsProper := by
  intro row column
  show (iOne n row column).lower - (matrix row column).upper ≤
    (iOne n row column).upper - (matrix row column).lower
  have hone := iOne_proper row column
  have hmatrix' := hmatrix row column
  change (iOne n row column).lower ≤ (iOne n row column).upper at hone
  change (matrix row column).lower ≤ (matrix row column).upper at hmatrix'
  linarith

lemma iMatVec_proper {n : Nat} (matrix : IMatrix n) (vector : IVector n) :
    ∀ row, (iMatVec matrix vector row).IsProper := by
  intro row
  show (∑ column, (Interval.irMul (matrix row column) (vector column)).lower) ≤
    ∑ column, (Interval.irMul (matrix row column) (vector column)).upper
  exact Finset.sum_le_sum (fun column _ => by
    change Interval.standardLower (matrix row column) (vector column) ≤
      Interval.standardUpper (matrix row column) (vector column)
    unfold Interval.standardLower Interval.standardUpper
    exact le_trans (min_le_left _ _)
      (le_trans (min_le_left _ _)
        (le_trans (le_max_left _ _) (le_max_left _ _))))

lemma iMatVec_member {n : Nat} (matrix : IMatrix n) (vector : IVector n)
    (innerMatrix : Matrix (n + 1)) (innerVector : Vector (n + 1))
    (memberMatrix : IMatrixMember matrix innerMatrix)
    (memberVector : IVectorMember vector innerVector) :
    IVectorMember (iMatVec matrix vector) (matVec innerMatrix innerVector) := by
  intro row
  constructor
  · show (∑ column, (Interval.irMul (matrix row column) (vector column)).lower) ≤
      ∑ column, innerMatrix row column * innerVector column
    apply Finset.sum_le_sum
    intro column _
    exact standardLower_le_mul
      (memberMatrix row column) (memberVector column)
  · show (∑ column, innerMatrix row column * innerVector column) ≤
      ∑ column, (Interval.irMul (matrix row column) (vector column)).upper
    apply Finset.sum_le_sum
    intro column _
    exact mul_le_standardUpper
      (memberMatrix row column) (memberVector column)

lemma iMatMul_member {n : Nat} (left right : IMatrix n)
    (innerLeft innerRight : Matrix (n + 1))
    (memberLeft : IMatrixMember left innerLeft)
    (memberRight : IMatrixMember right innerRight) :
    IMatrixMember (iMatMul left right) (matMul innerLeft innerRight) := by
  intro row column
  constructor
  · show (∑ index, (Interval.irMul (left row index) (right index column)).lower) ≤
      ∑ index, innerLeft row index * innerRight index column
    apply Finset.sum_le_sum
    intro index _
    exact standardLower_le_mul
      (memberLeft row index) (memberRight index column)
  · show (∑ index, innerLeft row index * innerRight index column) ≤
      ∑ index, (Interval.irMul (left row index) (right index column)).upper
    apply Finset.sum_le_sum
    intro index _
    exact mul_le_standardUpper
      (memberLeft row index) (memberRight index column)

lemma iSub_member {n : Nat} (left right : IMatrix n)
    (innerLeft innerRight : Matrix (n + 1))
    (memberLeft : IMatrixMember left innerLeft)
    (memberRight : IMatrixMember right innerRight) :
    IMatrixMember (iSub left right) (sub innerLeft innerRight) := by
  intro row column
  constructor
  · show (left row column).lower - (right row column).upper ≤
      innerLeft row column - innerRight row column
    linarith [(memberLeft row column).1, (memberRight row column).2]
  · show innerLeft row column - innerRight row column ≤
      (left row column).upper - (right row column).lower
    linarith [(memberLeft row column).2, (memberRight row column).1]

lemma iOne_member {n : Nat} : IMatrixMember (iOne n) (one) := by
  intro row column
  unfold iOne one
  by_cases h : column = row
  · simp only [h, ite_true]
    constructor <;> norm_num
  · simp only [h, ite_false]
    constructor <;> norm_num

/-- Proposition 5.8.2: the union solution set is enclosed in the box
`[−θ, θ]` with `θ = ‖Λ b‖∞ / (1 − ‖I − Λ A‖∞)`. -/
theorem interval_initial_estimate {n : Nat} (A : IMatrix n) (b : IVector n)
    (Lambda : Matrix (n + 1))
    (contractive :
      iMatNorm (iSub (iOne n) (iMatMul (fun i j => ⟨Lambda i j, Lambda i j⟩) A)) < 1)
    {x : Vector (n + 1)}
    (member : ∃ (Ap : Matrix (n + 1)) (bp : Vector (n + 1)),
      IMatrixMember A Ap ∧ IVectorMember b bp ∧ matVec Ap x = bp) :
    vecNorm x ≤
      iVecNorm (iMatVec (fun i j => ⟨Lambda i j, Lambda i j⟩) b) /
        (1 - iMatNorm
          (iSub (iOne n) (iMatMul (fun i j => ⟨Lambda i j, Lambda i j⟩) A))) := by
  obtain ⟨Ap, bp, hAp, hbp, hsolves⟩ := member
  set condition := sub one (matMul Lambda Ap) with hcondition
  set icondition := iSub (iOne n)
    (iMatMul (fun i j => ⟨Lambda i j, Lambda i j⟩) A) with hicondition
  have hproductProper : ∀ row column,
      (iMatMul (fun i j => ⟨Lambda i j, Lambda i j⟩) A row column).IsProper :=
    iMatMul_proper _ _
  have hmemberCondition : IMatrixMember icondition condition := by
    rw [hicondition, hcondition]
    exact iSub_member _ _ _ _ iOne_member
      (iMatMul_member _ _ _ _ (fun row column => ⟨le_rfl, le_rfl⟩) hAp)
  have hproperCondition : ∀ row column,
      (icondition row column).IsProper := by
    rw [hicondition]
    exact iSub_iOne_proper _ hproductProper
  have hnormCondition : matNorm condition ≤ iMatNorm icondition :=
    matNorm_member_le icondition condition hproperCondition hmemberCondition
  have hcontractCondition : matNorm condition < 1 :=
    lt_of_le_of_lt hnormCondition contractive
  have hestimate := neumann_initial_estimate Ap Lambda bp x hsolves hcontractCondition
  have hmemberVec : IVectorMember
      (iMatVec (fun i j => ⟨Lambda i j, Lambda i j⟩) b) (matVec Lambda bp) :=
    iMatVec_member _ _ _ _ (fun row column => ⟨le_rfl, le_rfl⟩) hbp
  have hproperVec : ∀ row,
      (iMatVec (fun i j => ⟨Lambda i j, Lambda i j⟩) b row).IsProper :=
    iMatVec_proper _ _
  have hnumer : vecNorm (matVec Lambda bp) ≤
      iVecNorm (iMatVec (fun i j => ⟨Lambda i j, Lambda i j⟩) b) :=
    vecNorm_member_le _ _ hproperVec hmemberVec
  have hdenominator : 1 - iMatNorm icondition ≤ 1 - matNorm condition := by
    linarith
  have hpositive : 0 < 1 - iMatNorm icondition := by linarith
  have hpositiveCondition : 0 < 1 - matNorm condition := by linarith
  have hnumerNonneg : 0 ≤ vecNorm (matVec Lambda bp) :=
    le_trans (abs_nonneg _) (le_vecNorm (matVec Lambda bp) 0)
  have hcompare : vecNorm (matVec Lambda bp) / (1 - matNorm condition) ≤
      iVecNorm (iMatVec (fun i j => ⟨Lambda i j, Lambda i j⟩) b) /
        (1 - iMatNorm icondition) := by
    rw [div_le_div_iff₀ hpositiveCondition hpositive]
    have hleft : 0 ≤ vecNorm (matVec Lambda bp) := hnumerNonneg
    have hden : 0 ≤ 1 - iMatNorm icondition := le_of_lt hpositive
    have houter : 0 ≤ iVecNorm (iMatVec (fun i j => ⟨Lambda i j, Lambda i j⟩) b) :=
      iVecNorm_nonneg _
    nlinarith [hnumer, hdenominator, hleft, hden, houter]
  exact le_trans hestimate hcompare

end InitialEstimate

end NeumannRegularity

end IntvalpyKernel
