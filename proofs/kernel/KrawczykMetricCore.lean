import kernel.IntervalMetricCore
import kernel.NeumannInitialEstimate

/-!
Book theorem 7.6.2: the quality estimate for the limit of the Krawczyk
iteration when `eta = ||I - Lambda A|| < 1`.

This file machine-checks the metric part of the theorem over finite rational
endpoint intervals:

* the interval-vector distance `vDist x y` (the multimetric `Dist`) and its
  sup-norm;
* the Lipschitz bound `Dist(C x, C y) <= |C| Dist(x, y)` for the interval
  matrix-vector product, hence
  `||Dist(C x, C y)|| <= |||C||| ||Dist(x, y)||`;
* the same bound for the Krawczyk map `x -> d + C x` of (7.45);
* the a posteriori estimate (7.49) in abstract form: if
  `e <= C e + b` and `||C|| < 1`, then `||e|| <= ||b|| / (1 - ||C||)`,
  and if `b = C step` then `||e|| <= ||C|| / (1 - ||C||) * ||step||`.

The existence of the iteration limit, the two-sided comparison with the exact
solution hull `(1 + eta)/(1 - eta) ||rad hull||`, real completeness and any
binary64 or compiled execution are not claimed.
-/

namespace IntvalpyKernel

namespace KrawczykMetricCore

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalMetricCore
  (dist_triangle dist_nonneg dist_symm)
open _root_.IntvalpyKernel.IntervalNormCore (mag mag_nonneg)
open _root_.IntvalpyKernel.NeumannRegularity
open _root_.IntvalpyKernel.NeumannRegularity.Inverse
open _root_.IntvalpyKernel.NeumannRegularity.InitialEstimate

set_option maxHeartbeats 800000

/-- Endpoint distance, under a local name that does not clash with the
`Dist` typeclass notation. -/
abbrev idist (left right : Interval) : ℚ :=
  IntervalMetricCore.dist left right

/-- Translating both intervals by the same base does not change the distance. -/
lemma idist_add_left (base left right : Interval) :
    idist (add base left) (add base right) = idist left right := by
  show IntervalMetricCore.dist (add base left) (add base right) =
    IntervalMetricCore.dist left right
  unfold IntervalMetricCore.dist add
  rw [show base.lower + left.lower - (base.lower + right.lower) =
        left.lower - right.lower by ring,
      show base.upper + left.upper - (base.upper + right.upper) =
        left.upper - right.upper by ring]

lemma abs_min_sub_min_le (a b c d : ℚ) :
    |min a b - min c d| ≤ max |a - c| |b - d| := by
  rcases le_total a b with hab | hab <;> rcases le_total c d with hcd | hcd
  · rw [min_eq_left hab, min_eq_left hcd]
    exact le_max_left _ _
  · rw [min_eq_left hab, min_eq_right hcd]
    apply abs_le.mpr
    constructor
    · linarith [le_max_left |a - c| |b - d|, neg_abs_le (a - c)]
    · linarith [le_max_right |a - c| |b - d|, le_abs_self (b - d)]
  · rw [min_eq_right hab, min_eq_left hcd]
    apply abs_le.mpr
    constructor
    · linarith [le_max_right |a - c| |b - d|, neg_abs_le (b - d)]
    · linarith [le_max_left |a - c| |b - d|, le_abs_self (a - c)]
  · rw [min_eq_right hab, min_eq_right hcd]
    exact le_max_right _ _

/-- The endpoint distance of two interval products is Lipschitz with the
magnitude of the common factor. -/
lemma idist_irMul_le (entry left right : Interval) :
    idist (irMul entry left) (irMul entry right) ≤
      mag entry * idist left right := by
  have hdistLower : |left.lower - right.lower| ≤ idist left right :=
    le_max_left _ _
  have hdistUpper : |left.upper - right.upper| ≤ idist left right :=
    le_max_right _ _
  have hmagLower : |entry.lower| ≤ mag entry := le_max_left _ _
  have hmagUpper : |entry.upper| ≤ mag entry := le_max_right _ _
  have h11 : |entry.lower * left.lower - entry.lower * right.lower| ≤
      mag entry * idist left right := by
    rw [← mul_sub, abs_mul]
    exact mul_le_mul hmagLower hdistLower (abs_nonneg _)
      (le_trans (abs_nonneg _) hmagLower)
  have h12 : |entry.lower * left.upper - entry.lower * right.upper| ≤
      mag entry * idist left right := by
    rw [← mul_sub, abs_mul]
    exact mul_le_mul hmagLower hdistUpper (abs_nonneg _)
      (le_trans (abs_nonneg _) hmagLower)
  have h21 : |entry.upper * left.lower - entry.upper * right.lower| ≤
      mag entry * idist left right := by
    rw [← mul_sub, abs_mul]
    exact mul_le_mul hmagUpper hdistLower (abs_nonneg _)
      (le_trans (abs_nonneg _) hmagUpper)
  have h22 : |entry.upper * left.upper - entry.upper * right.upper| ≤
      mag entry * idist left right := by
    rw [← mul_sub, abs_mul]
    exact mul_le_mul hmagUpper hdistUpper (abs_nonneg _)
      (le_trans (abs_nonneg _) hmagUpper)
  have hlower : |(irMul entry left).lower - (irMul entry right).lower| ≤
      mag entry * idist left right := by
    have hA := abs_min_sub_min_le (entry.lower * left.lower)
      (entry.lower * left.upper) (entry.lower * right.lower)
      (entry.lower * right.upper)
    have hB := abs_min_sub_min_le (entry.upper * left.lower)
      (entry.upper * left.upper) (entry.upper * right.lower)
      (entry.upper * right.upper)
    exact le_trans (abs_min_sub_min_le _ _ _ _) (max_le
      (le_trans hA (max_le h11 h12))
      (le_trans hB (max_le h21 h22)))
  have hupper : |(irMul entry left).upper - (irMul entry right).upper| ≤
      mag entry * idist left right := by
    have hA := abs_max_sub_max_le_max (entry.lower * left.lower)
      (entry.lower * left.upper) (entry.lower * right.lower)
      (entry.lower * right.upper)
    have hB := abs_max_sub_max_le_max (entry.upper * left.lower)
      (entry.upper * left.upper) (entry.upper * right.lower)
      (entry.upper * right.upper)
    exact le_trans (abs_max_sub_max_le_max _ _ _ _) (max_le
      (le_trans hA (max_le h11 h12))
      (le_trans hB (max_le h21 h22)))
  exact max_le hlower hupper

def magMatrix {n : Nat} (matrix : IMatrix n) : Matrix (n + 1) :=
  fun row column => mag (matrix row column)

def vDist {n : Nat} (left right : IVector n) : Vector (n + 1) :=
  fun index => idist (left index) (right index)

lemma vDist_nonneg {n : Nat} (left right : IVector n) :
    ∀ index, 0 ≤ vDist left right index :=
  fun _ => le_trans (abs_nonneg _) (le_max_left _ _)

lemma abs_lower_iMatVec_sub_le {n : Nat} (matrix : IMatrix n)
    (left right : IVector n) (row : Fin (n + 1)) :
    |(iMatVec matrix left row).lower - (iMatVec matrix right row).lower| ≤
      ∑ column, mag (matrix row column) *
        idist (left column) (right column) := by
  show |∑ column, (Interval.irMul (matrix row column) (left column)).lower -
      ∑ column, (Interval.irMul (matrix row column) (right column)).lower| ≤ _
  rw [← Finset.sum_sub_distrib]
  calc
    |∑ column, ((Interval.irMul (matrix row column) (left column)).lower -
        (Interval.irMul (matrix row column) (right column)).lower)|
        ≤ ∑ column, |(Interval.irMul (matrix row column) (left column)).lower -
            (Interval.irMul (matrix row column) (right column)).lower| :=
          Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ column, mag (matrix row column) *
          idist (left column) (right column) :=
        Finset.sum_le_sum (fun column _ =>
          le_trans (le_max_left _ _) (idist_irMul_le _ _ _))

lemma abs_upper_iMatVec_sub_le {n : Nat} (matrix : IMatrix n)
    (left right : IVector n) (row : Fin (n + 1)) :
    |(iMatVec matrix left row).upper - (iMatVec matrix right row).upper| ≤
      ∑ column, mag (matrix row column) *
        idist (left column) (right column) := by
  show |∑ column, (Interval.irMul (matrix row column) (left column)).upper -
      ∑ column, (Interval.irMul (matrix row column) (right column)).upper| ≤ _
  rw [← Finset.sum_sub_distrib]
  calc
    |∑ column, ((Interval.irMul (matrix row column) (left column)).upper -
        (Interval.irMul (matrix row column) (right column)).upper)|
        ≤ ∑ column, |(Interval.irMul (matrix row column) (left column)).upper -
            (Interval.irMul (matrix row column) (right column)).upper| :=
          Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ column, mag (matrix row column) *
          idist (left column) (right column) :=
        Finset.sum_le_sum (fun column _ =>
          le_trans (le_max_right _ _) (idist_irMul_le _ _ _))

lemma vDist_iMatVec_le {n : Nat} (matrix : IMatrix n)
    (left right : IVector n) :
    vDist (iMatVec matrix left) (iMatVec matrix right) ≤
      matVec (magMatrix matrix) (vDist left right) := by
  intro row
  show idist (iMatVec matrix left row) (iMatVec matrix right row) ≤
    ∑ column, mag (matrix row column) * idist (left column) (right column)
  exact max_le (abs_lower_iMatVec_sub_le matrix left right row)
    (abs_upper_iMatVec_sub_le matrix left right row)

lemma vecNorm_mono {n : Nat} {left right : Vector (n + 1)}
    (h : ∀ index, left index ≤ right index)
    (hleft : ∀ index, 0 ≤ left index)
    (hright : ∀ index, 0 ≤ right index) :
    vecNorm left ≤ vecNorm right := by
  unfold vecNorm
  apply Finset.sup'_le
  intro index _
  rw [abs_of_nonneg (hleft index)]
  calc
    left index ≤ right index := h index
    _ = |right index| := (abs_of_nonneg (hright index)).symm
    _ ≤ Finset.univ.sup' _ (fun other => |right other|) :=
        Finset.le_sup' (fun other => |right other|) (Finset.mem_univ index)

lemma vecNorm_vDist_iMatVec_le {n : Nat} (matrix : IMatrix n)
    (left right : IVector n) :
    vecNorm (vDist (iMatVec matrix left) (iMatVec matrix right)) ≤
      matNorm (magMatrix matrix) * vecNorm (vDist left right) := by
  have hmono : vecNorm (vDist (iMatVec matrix left) (iMatVec matrix right)) ≤
      vecNorm (matVec (magMatrix matrix) (vDist left right)) :=
    vecNorm_mono (vDist_iMatVec_le matrix left right) (vDist_nonneg _ _)
      (fun index => Finset.sum_nonneg (fun column _ =>
        mul_nonneg (mag_nonneg _) (vDist_nonneg left right column)))
  exact le_trans hmono (vecNorm_matVec_le _ _)

def krawczykMap {n : Nat} (matrix : IMatrix n) (rhs : IVector n)
    (box : IVector n) : IVector n :=
  fun index => add (rhs index) (iMatVec matrix box index)

lemma vDist_krawczykMap_le {n : Nat} (matrix : IMatrix n)
    (rhs left right : IVector n) :
    vDist (krawczykMap matrix rhs left) (krawczykMap matrix rhs right) ≤
      matVec (magMatrix matrix) (vDist left right) := by
  intro index
  show idist (add (rhs index) (iMatVec matrix left index))
    (add (rhs index) (iMatVec matrix right index)) ≤ _
  rw [idist_add_left]
  exact vDist_iMatVec_le matrix left right index

theorem krawczyk_metric_contraction {n : Nat} (matrix : IMatrix n)
    (rhs left right : IVector n) :
    vecNorm (vDist (krawczykMap matrix rhs left)
        (krawczykMap matrix rhs right)) ≤
      matNorm (magMatrix matrix) * vecNorm (vDist left right) := by
  have hmono : vecNorm (vDist (krawczykMap matrix rhs left)
        (krawczykMap matrix rhs right)) ≤
      vecNorm (matVec (magMatrix matrix) (vDist left right)) :=
    vecNorm_mono (vDist_krawczykMap_le matrix rhs left right) (vDist_nonneg _ _)
      (fun index => Finset.sum_nonneg (fun column _ =>
        mul_nonneg (mag_nonneg _) (vDist_nonneg left right column)))
  exact le_trans hmono (vecNorm_matVec_le _ _)

lemma vecNorm_le_of_le_mul_add {n : Nat} (matrix : Matrix (n + 1))
    (hmatrix : ∀ row column, 0 ≤ matrix row column)
    (error residual : Vector (n + 1))
    (herror : ∀ index, 0 ≤ error index)
    (hresidual : ∀ index, 0 ≤ residual index)
    (hineq : ∀ index,
      error index ≤ matVec matrix error index + residual index)
    (hcontract : matNorm matrix < 1) :
    vecNorm error ≤ vecNorm residual / (1 - matNorm matrix) := by
  have hbound : vecNorm error ≤
      matNorm matrix * vecNorm error + vecNorm residual := by
    have hle : ∀ index, error index ≤
        (matVec matrix error + residual) index := hineq
    have hnonneg : ∀ index, 0 ≤ (matVec matrix error + residual) index := by
      intro index
      show 0 ≤ matVec matrix error index + residual index
      exact add_nonneg (Finset.sum_nonneg (fun column _ =>
        mul_nonneg (hmatrix index column) (herror column))) (hresidual index)
    have hmono := vecNorm_mono hle herror hnonneg
    have hadd : vecNorm (matVec matrix error + residual) ≤
        vecNorm (matVec matrix error) + vecNorm residual := vecNorm_add_le _ _
    have hmat := vecNorm_matVec_le matrix error
    linarith
  have hpositive : 0 < 1 - matNorm matrix := by
    have := matNorm_nonneg matrix
    linarith
  rw [le_div_iff₀ hpositive]
  nlinarith [hbound]

theorem krawczyk_error_factor {n : Nat} (matrix : Matrix (n + 1))
    (hmatrix : ∀ row column, 0 ≤ matrix row column)
    (error step : Vector (n + 1))
    (herror : ∀ index, 0 ≤ error index)
    (hstep : ∀ index, 0 ≤ step index)
    (hineq : ∀ index,
      error index ≤ matVec matrix error index + matVec matrix step index)
    (hcontract : matNorm matrix < 1) :
    vecNorm error ≤ matNorm matrix / (1 - matNorm matrix) * vecNorm step := by
  have hmain := vecNorm_le_of_le_mul_add matrix hmatrix error
    (matVec matrix step) herror
    (fun index => Finset.sum_nonneg (fun column _ =>
      mul_nonneg (hmatrix index column) (hstep column))) hineq hcontract
  have hstepBound := vecNorm_matVec_le matrix step
  have hpositive : 0 < 1 - matNorm matrix := by
    have := matNorm_nonneg matrix
    linarith
  calc
    vecNorm error ≤
        vecNorm (matVec matrix step) / (1 - matNorm matrix) := hmain
    _ ≤ (matNorm matrix * vecNorm step) / (1 - matNorm matrix) := by
        have hrewrite : (matNorm matrix * vecNorm step) / (1 - matNorm matrix) -
            vecNorm (matVec matrix step) / (1 - matNorm matrix) =
            ((matNorm matrix * vecNorm step) - vecNorm (matVec matrix step)) /
              (1 - matNorm matrix) := by ring
        have hsub : 0 ≤ (matNorm matrix * vecNorm step) / (1 - matNorm matrix) -
            vecNorm (matVec matrix step) / (1 - matNorm matrix) := by
          rw [hrewrite]
          exact div_nonneg (by linarith [hstepBound]) (le_of_lt hpositive)
        linarith
    _ = matNorm matrix / (1 - matNorm matrix) * vecNorm step := by ring

end KrawczykMetricCore

end IntvalpyKernel
