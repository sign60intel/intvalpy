import kernel.FormalNewtonInclusionCore

/-!
Book §10.1, theorem 10.1.3: let `Xi_A beta(A, b)` be the AE solution set of an
interval linear system, `Ac, bc` its characteristic matrix and right-hand side,
and assume `rho(|I - Ac|) < 1`.  Then the (unique) formal solution `x*` of

`x = (I - Ac) x + bc`

is a proper interval vector containing `Xi_A beta(A, b)`.

This file machine-checks the rational kernel of the proof:

* `rowDist` and `Dist`: the componentwise Kaucher distance of intervals and
  its sup over a vector, with `|x_k - y_k| <= Dist x y`;
* `invariant_iterates`: if `F` is inclusion-monotone and `seed included F seed`,
  then `seed included F^[k] seed` for every `k` (the induction (10.7)-(10.9));
  this part uses no spectral-radius condition;
* `le_of_forall_pow_mul_le`: an Archimedean limit step for `0 <= q < 1`;
* `invariant_subset_fixed_point`: a fixed point of a `q`-contracting monotone
  map contains every invariant seed (the limit passage of 10.1.3);
* `newtonMap` and `ae_point_subset_formal_solution`: the Newton map of (10.5)
  and theorem 10.1.3 for every AE point, using `ae_member_iff_newton_inclusion`
  (theorem 10.1.1) to turn AE membership into the invariant inclusion;
* `formal_solution_proper`: the fixed point is a proper interval vector.

The existence and uniqueness of the formal solution `x*` (theorem 10.1.2,
Schroeder's fixed-point theorem and `rho(|I - Ac|) < 1`) and the derivation of
the contraction factor from the spectral radius (Perron-Frobenius) remain
external hypotheses.  Improper source data, binary64 arithmetic and compiled
execution are not claimed.
-/

namespace IntvalpyKernel

namespace FormalNewtonFixedPoint

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.ToleranceFunctional (pointInterval)
open _root_.IntvalpyKernel.FormalAECore (productAt Matrix Vector)
open _root_.IntvalpyKernel.FormalAEInnerEstimate
  (PointVector Included_trans included_krMul_of_right
    productAt_point_eq_kaucherRowSum)
open _root_.IntvalpyKernel.AeKaucher (characteristicRow characteristicRhs)
open _root_.IntvalpyKernel.AeCharacterization (rowSum)
open _root_.IntvalpyKernel.FormalNewtonInclusion
  (kaucherSub identityRow ae_member_iff_newton_inclusion)

set_option maxHeartbeats 1000000

noncomputable section

/-- Componentwise Kaucher distance of two intervals: the larger of the two
endpoint deviations. -/
def rowDist (left right : Interval) : ℚ :=
  max |left.lower - right.lower| |left.upper - right.upper|

/-- Sup metric on interval vectors, the norm of the componentwise Kaucher
distance. -/
def Dist {n : Nat} (left right : Vector n) : ℚ :=
  (List.finRange n).foldr
    (fun row accumulated => max (rowDist (left row) (right row)) accumulated) 0

lemma rowDist_nonneg (left right : Interval) : 0 ≤ rowDist left right :=
  le_trans (abs_nonneg _) (le_max_left _ _)

lemma rowDist_lower_le (left right : Interval) :
    |left.lower - right.lower| ≤ rowDist left right :=
  le_max_left _ _

lemma rowDist_upper_le (left right : Interval) :
    |left.upper - right.upper| ≤ rowDist left right :=
  le_max_right _ _

lemma rowDist_self (interval : Interval) : rowDist interval interval = 0 := by
  simp [rowDist]

/-- A member of a list is bounded by the folded maximum. -/
lemma foldr_max_mem {n : Nat} {list : List (Fin n)} {value : Fin n → ℚ}
    {row : Fin n} (member : row ∈ list) :
    value row ≤ list.foldr (fun index accumulated => max (value index) accumulated) 0 := by
  induction list with
  | nil => exact absurd member (List.not_mem_nil)
  | cons head tail induction =>
    show value row ≤ max (value head)
      (List.foldr (fun index accumulated => max (value index) accumulated) 0 tail)
    rcases List.mem_cons.mp member with same | later
    · subst same
      exact le_max_left _ _
    · exact le_trans (induction later) (le_max_right _ _)

/-- The folded maximum is bounded by any bound of its entries. -/
lemma foldr_max_le {n : Nat} {list : List (Fin n)} {value : Fin n → ℚ}
    {bound : ℚ} (rows : ∀ row ∈ list, value row ≤ bound) (bound_nonneg : 0 ≤ bound) :
    list.foldr (fun index accumulated => max (value index) accumulated) 0 ≤ bound := by
  induction list with
  | nil => simpa using bound_nonneg
  | cons head tail induction =>
    show max (value head)
      (List.foldr (fun index accumulated => max (value index) accumulated) 0 tail) ≤ bound
    exact max_le (rows head (List.mem_cons_self ..))
      (induction (fun row member => rows row (List.mem_cons_of_mem head member)))

lemma Dist_nonneg {n : Nat} (left right : Vector n) : 0 ≤ Dist left right := by
  unfold Dist
  induction List.finRange n with
  | nil => exact le_rfl
  | cons head tail induction =>
    show 0 ≤ max (rowDist (left head) (right head))
      (List.foldr
        (fun row accumulated => max (rowDist (left row) (right row)) accumulated) 0 tail)
    exact le_trans (rowDist_nonneg _ _) (le_max_left _ _)

lemma rowDist_le_Dist {n : Nat} (left right : Vector n) (row : Fin n) :
    rowDist (left row) (right row) ≤ Dist left right :=
  foldr_max_mem (List.mem_finRange row)

lemma Dist_le_of_rows {n : Nat} {left right : Vector n} {bound : ℚ}
    (rows : ∀ row, rowDist (left row) (right row) ≤ bound) (bound_nonneg : 0 ≤ bound) :
    Dist left right ≤ bound :=
  foldr_max_le (fun row _ => rows row) bound_nonneg

lemma Dist_self {n : Nat} (vector : Vector n) : Dist vector vector = 0 := by
  apply le_antisymm
  · apply Dist_le_of_rows
    · intro row
      simp [rowDist]
    · exact le_rfl
  · exact Dist_nonneg vector vector

/-- Kaucher inclusion is reflexive. -/
lemma Included_refl (interval : Interval) : Included interval interval :=
  ⟨le_rfl, le_rfl⟩

/-- Kaucher addition is inclusion monotone. -/
lemma included_add {innerLeft outerLeft innerRight outerRight : Interval}
    (left : Included innerLeft outerLeft)
    (right : Included innerRight outerRight) :
    Included (add innerLeft innerRight) (add outerLeft outerRight) := by
  rcases left with ⟨leftLow, leftUp⟩
  rcases right with ⟨rightLow, rightUp⟩
  exact ⟨by simp only [add]; linarith, by simp only [add]; linarith⟩

/-- A finite sum of intervals is inclusion monotone. -/
lemma included_sum {n : Nat} {left right : Fin n → Interval}
    (rows : ∀ index, Included (left index) (right index)) :
    Included
      ⟨∑ index, (left index).lower, ∑ index, (left index).upper⟩
      ⟨∑ index, (right index).lower, ∑ index, (right index).upper⟩ :=
  ⟨Finset.sum_le_sum (fun index _ => (rows index).1),
    Finset.sum_le_sum (fun index _ => (rows index).2)⟩

/-- The Kaucher matrix-vector product is inclusion monotone in the vector. -/
lemma included_productAt {m n : Nat} {matrix : Matrix m n} {left right : Vector n}
    (within : ∀ column, Included (left column) (right column)) (row : Fin m) :
    Included (productAt matrix left row) (productAt matrix right row) := by
  constructor
  · show (∑ column, (krMul (matrix row column) (right column)).lower) ≤
      ∑ column, (krMul (matrix row column) (left column)).lower
    exact Finset.sum_le_sum
      (fun column _ => (included_krMul_of_right (within column)).1)
  · show (∑ column, (krMul (matrix row column) (left column)).upper) ≤
      ∑ column, (krMul (matrix row column) (right column)).upper
    exact Finset.sum_le_sum
      (fun column _ => (included_krMul_of_right (within column)).2)

/-- Induction (10.7)-(10.9) of theorem 10.1.3: a seed contained in its image
under an inclusion-monotone map stays contained in every iterate.  No
spectral-radius condition is used. -/
theorem invariant_iterates {n : Nat} {map : Vector n → Vector n}
    (monotone : ∀ left right, (∀ row, Included (left row) (right row)) →
      ∀ row, Included (map left row) (map right row))
    {seed : Vector n} (invariant : ∀ row, Included (seed row) (map seed row)) :
    ∀ steps row, Included (seed row) ((map^[steps]) seed row) := by
  have chain : ∀ steps row,
      Included ((map^[steps]) seed row) ((map^[steps + 1]) seed row) := by
    intro steps
    induction steps with
    | zero => simpa using invariant
    | succ steps induction =>
      have := monotone _ _ induction
      simpa [Function.iterate_succ_apply'] using this
  intro steps
  induction steps with
  | zero => intro row; exact Included_refl _
  | succ steps induction =>
    intro row
    exact Included_trans (induction row) (chain steps row)

/-- Archimedean limit step: if `a <= b + q^k d` for all `k`, `0 <= q < 1` and
`0 <= d`, then `a <= b`. -/
lemma le_of_forall_pow_mul_le {a b d q : ℚ}
    (q_nonneg : 0 ≤ q) (q_lt_one : q < 1) (d_nonneg : 0 ≤ d)
    (bound : ∀ steps, a ≤ b + q ^ steps * d) : a ≤ b := by
  by_contra not_le
  push_neg at not_le
  have positive : 0 < a - b := by linarith
  rcases eq_or_lt_of_le d_nonneg with d_zero | d_positive
  · have := bound 0
    simp [← d_zero] at this
    linarith
  · have ratio_positive : 0 < (a - b) / d := div_pos positive d_positive
    obtain ⟨steps, small⟩ := exists_pow_lt_of_lt_one ratio_positive q_lt_one
    have scaled : q ^ steps * d < a - b := by
      have := (lt_div_iff₀ d_positive).mp small
      simpa [mul_comm] using this
    have := bound steps
    linarith

/-- The contraction limit passage of theorem 10.1.3: a fixed point of a
`q`-contracting monotone map contains every invariant seed. -/
theorem invariant_subset_fixed_point {n : Nat} {map : Vector n → Vector n}
    (monotone : ∀ left right, (∀ row, Included (left row) (right row)) →
      ∀ row, Included (map left row) (map right row))
    {q : ℚ} (q_nonneg : 0 ≤ q) (q_lt_one : q < 1)
    (contracting : ∀ left right, Dist (map left) (map right) ≤ q * Dist left right)
    {star : Vector n} (fixed : map star = star)
    {seed : Vector n} (invariant : ∀ row, Included (seed row) (map seed row)) :
    ∀ row, Included (seed row) (star row) := by
  have distance : ∀ steps, Dist ((map^[steps]) seed) star ≤
      q ^ steps * Dist seed star := by
    intro steps
    induction steps with
    | zero => simp
    | succ steps induction =>
      have step : Dist ((map^[steps + 1]) seed) star ≤
          q * Dist ((map^[steps]) seed) star := by
        rw [Function.iterate_succ_apply']
        simpa [fixed] using contracting ((map^[steps]) seed) star
      calc Dist ((map^[steps + 1]) seed) star
          ≤ q * Dist ((map^[steps]) seed) star := step
        _ ≤ q * (q ^ steps * Dist seed star) :=
            mul_le_mul_of_nonneg_left induction q_nonneg
        _ = q ^ (steps + 1) * Dist seed star := by ring
  have iterates := invariant_iterates monotone invariant
  have d_nonneg : 0 ≤ Dist seed star := Dist_nonneg _ _
  intro row
  constructor
  · -- lower endpoint: star.lower is bounded by seed.lower
    apply le_of_forall_pow_mul_le q_nonneg q_lt_one d_nonneg
    intro steps
    have within := (iterates steps row).1
    have deviation : |(star row).lower - ((map^[steps]) seed row).lower| ≤
        q ^ steps * Dist seed star := by
      have := rowDist_lower_le ((map^[steps]) seed row) (star row)
      rw [abs_sub_comm] at this
      exact le_trans this (le_trans (rowDist_le_Dist _ _ _) (distance steps))
    have triangle := le_abs_self
      ((star row).lower - ((map^[steps]) seed row).lower)
    linarith
  · -- upper endpoint: seed.upper is bounded by star.upper
    apply le_of_forall_pow_mul_le q_nonneg q_lt_one d_nonneg
    intro steps
    have within := (iterates steps row).2
    have deviation : |(star row).upper - ((map^[steps]) seed row).upper| ≤
        q ^ steps * Dist seed star := by
      have := rowDist_upper_le ((map^[steps]) seed row) (star row)
      rw [abs_sub_comm] at this
      exact le_trans this (le_trans (rowDist_le_Dist _ _ _) (distance steps))
    have triangle := le_abs_self
      ((star row).upper - ((map^[steps]) seed row).upper)
    have triangle_neg := neg_le_abs
      ((star row).upper - ((map^[steps]) seed row).upper)
    linarith

/-- The Kaucher Newton matrix `I ⊖ Ac`. -/
def newtonMatrix {n : Nat} (aAll aExist : Fin n → Fin n → Interval) :
    Fin n → Fin n → Interval :=
  fun row column =>
    kaucherSub (identityRow row column) (characteristicRow (aAll row) (aExist row) column)

/-- The Kaucher Newton map `x ↦ (I ⊖ Ac) x + bc` of (10.5). -/
def newtonMap {n : Nat} (aAll aExist : Fin n → Fin n → Interval)
    (bAll bExist : Fin n → Interval) (vector : Vector n) : Vector n :=
  fun row =>
    add (productAt (newtonMatrix aAll aExist) vector row)
      (characteristicRhs (bAll row) (bExist row))

/-- The Newton map is inclusion monotone. -/
lemma newtonMap_monotone {n : Nat} (aAll aExist : Fin n → Fin n → Interval)
    (bAll bExist : Fin n → Interval) :
    ∀ left right, (∀ row, Included (left row) (right row)) →
      ∀ row, Included (newtonMap aAll aExist bAll bExist left row)
        (newtonMap aAll aExist bAll bExist right row) := by
  intro left right within row
  exact included_add (included_productAt within row) (Included_refl _)

/-- Theorem 10.1.1 in point form: AE membership implies the Newton inclusion. -/
lemma ae_point_invariant {n : Nat}
    (aAll aExist : Fin n → Fin n → Interval) (bAll bExist : Fin n → Interval)
    (properAll : ∀ i j, (aAll i j).IsProper)
    (properExist : ∀ i j, (aExist i j).IsProper)
    {point : Fin n → ℚ}
    (ae : ∀ row, Included (sub (rowSum (aAll row) point) (bAll row))
      (sub (bExist row) (rowSum (aExist row) point))) :
    ∀ row, Included (PointVector point row)
      (newtonMap aAll aExist bAll bExist (PointVector point) row) := by
  intro row
  have membership :=
    (ae_member_iff_newton_inclusion aAll aExist bAll bExist point
      properAll properExist).mp ae row
  show Included (PointVector point row)
    (add (productAt (newtonMatrix aAll aExist) (PointVector point) row)
      (characteristicRhs (bAll row) (bExist row)))
  rw [productAt_point_eq_kaucherRowSum]
  exact membership

/-- Book theorem 10.1.3, rational kernel: every point of the AE solution set
lies in a fixed point of the contracting Newton map `x ↦ (I ⊖ Ac) x + bc`. -/
theorem ae_point_subset_formal_solution {n : Nat}
    (aAll aExist : Fin n → Fin n → Interval) (bAll bExist : Fin n → Interval)
    (properAll : ∀ i j, (aAll i j).IsProper)
    (properExist : ∀ i j, (aExist i j).IsProper)
    {q : ℚ} (q_nonneg : 0 ≤ q) (q_lt_one : q < 1)
    (contracting : ∀ left right,
      Dist (newtonMap aAll aExist bAll bExist left)
        (newtonMap aAll aExist bAll bExist right) ≤ q * Dist left right)
    {star : Vector n} (fixed : newtonMap aAll aExist bAll bExist star = star)
    {point : Fin n → ℚ}
    (ae : ∀ row, Included (sub (rowSum (aAll row) point) (bAll row))
      (sub (bExist row) (rowSum (aExist row) point))) :
    ∀ row, Included (pointInterval (point row)) (star row) :=
  invariant_subset_fixed_point (newtonMap_monotone aAll aExist bAll bExist)
    q_nonneg q_lt_one contracting fixed
    (ae_point_invariant aAll aExist bAll bExist properAll properExist ae)

/-- The formal solution containing an AE point is a proper interval vector. -/
theorem formal_solution_proper {n : Nat} {star : Vector n}
    {point : Fin n → ℚ}
    (within : ∀ row, Included (pointInterval (point row)) (star row)) :
    ∀ row, (star row).IsProper := by
  intro row
  have bounds := within row
  exact le_trans bounds.1 bounds.2

end

end FormalNewtonFixedPoint

end IntvalpyKernel
