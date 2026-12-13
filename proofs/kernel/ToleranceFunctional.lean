import kernel.Basic
import kernel.IntervalNormCore

/-!
Book §6.5: the recognizing functional `Tol` for the tolerance solution set.

For a rational interval matrix `A` (`m × n` proper intervals), a rational
interval right-hand side `b` and a point `x ∈ ℚ^n`, the tolerance set is

`Ξtol(A, b) = { x | A x ⊆ b }`

and theorem 6.5.1 of the book states that `x ∈ Ξtol(A, b)` is equivalent to
`Tol(x) ≥ 0`, where

`Tol(x) = min_i (rad b_i - |mid b_i - Σ_j A_ij x_j|)`
       `= min_i (rad b_i - Σ_j rad A_ij |x_j| - |Σ_j mid A_ij x_j - mid b_i|)`.

This file machine-checks the membership characterization and the concavity of
the functional (proposition 6.5.1) over finite rational data.  Piecewise
polyhedrality (proposition 6.5.2), attainment of the maximum (proposition
6.5.3), the interior statements (propositions 6.5.4–6.5.5), interval matrix
`(mid A)⁻¹ A` construction, solution-set enumeration, optimality and any
binary64/compiled execution are not claimed.
-/

namespace IntvalpyKernel

namespace ToleranceFunctional

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalNormCore (mag)

set_option maxHeartbeats 800000

/-- The point interval `[value, value]`. -/
def pointInterval (value : ℚ) : Interval := ⟨value, value⟩

/-- Midpoint of a rational interval. -/
def mid (interval : Interval) : ℚ := (interval.lower + interval.upper) / 2

/-- Radius of a rational interval. -/
def rad (interval : Interval) : ℚ := (interval.upper - interval.lower) / 2

@[simp] lemma mid_pointInterval (value : ℚ) : mid (pointInterval value) = value := by
  show (value + value) / 2 = value
  ring

@[simp] lemma rad_pointInterval (value : ℚ) : rad (pointInterval value) = 0 := by
  show (value - value) / 2 = 0
  ring

lemma mid_add (left right : Interval) :
    mid (add left right) = mid left + mid right := by
  show ((left.lower + right.lower) + (left.upper + right.upper)) / 2 =
    (left.lower + left.upper) / 2 + (right.lower + right.upper) / 2
  ring

lemma rad_add (left right : Interval) :
    rad (add left right) = rad left + rad right := by
  show ((left.upper + right.upper) - (left.lower + right.lower)) / 2 =
    (left.upper - left.lower) / 2 + (right.upper - right.lower) / 2
  ring

/-- Interval row times a point vector: lower endpoints sum and upper endpoints
sum.  This is the endpoint form of `Σ_j A_ij x_j`. -/
def rowProduct {m n : Nat} (matrix : Fin (m + 1) → Fin n → Interval)
    (point : Fin n → ℚ) (row : Fin (m + 1)) : Interval where
  lower := ∑ column, (irMul (matrix row column) (pointInterval (point column))).lower
  upper := ∑ column, (irMul (matrix row column) (pointInterval (point column))).upper

/-- The tolerance solution set `Ξtol(A, b)`, as row-wise inclusion. -/
def toleranceMember {m n : Nat} (matrix : Fin (m + 1) → Fin n → Interval)
    (rhs : Fin (m + 1) → Interval) (point : Fin n → ℚ) : Prop :=
  ∀ row, Included (rowProduct matrix point row) (rhs row)

/-- Row value of the recognizing functional in the book's interval form:
`rad b_i - mag(mid b_i - (A x)_i)`. -/
def tolRow {m n : Nat} (matrix : Fin (m + 1) → Fin n → Interval)
    (rhs : Fin (m + 1) → Interval) (point : Fin n → ℚ) (row : Fin (m + 1)) : ℚ :=
  rad (rhs row) -
    mag (sub (pointInterval (mid (rhs row))) (rowProduct matrix point row))

/-- Row value of the recognizing functional in the endpoint form used by the
Python checker: `rad b_i - Σ_j rad A_ij |x_j| - |Σ_j mid A_ij x_j - mid b_i|`. -/
def tolRowPoint {m n : Nat} (matrix : Fin (m + 1) → Fin n → Interval)
    (rhs : Fin (m + 1) → Interval) (point : Fin n → ℚ) (row : Fin (m + 1)) : ℚ :=
  rad (rhs row) - ∑ column, rad (matrix row column) * |point column| -
    |∑ column, mid (matrix row column) * point column - mid (rhs row)|

/-- The recognizing functional itself: the minimum over all rows, in the
endpoint form used by the checker (`tolRowPoint`). -/
def tolValue {m n : Nat} (matrix : Fin (m + 1) → Fin n → Interval)
    (rhs : Fin (m + 1) → Interval) (point : Fin n → ℚ) : ℚ :=
  Finset.univ.inf' Finset.univ_nonempty (fun row => tolRowPoint matrix rhs point row)

lemma standardLower_pointInterval (interval : Interval) (value : ℚ) :
    standardLower interval (pointInterval value) =
      min (interval.lower * value) (interval.upper * value) := by
  simp [standardLower, pointInterval]

lemma standardUpper_pointInterval (interval : Interval) (value : ℚ) :
    standardUpper interval (pointInterval value) =
      max (interval.lower * value) (interval.upper * value) := by
  simp [standardUpper, pointInterval]

/-- Midpoint of an interval multiplied by a point scalar. -/
lemma mid_pointMul (interval : Interval) (value : ℚ) :
    mid (irMul interval (pointInterval value)) = mid interval * value := by
  show (standardLower interval (pointInterval value) +
    standardUpper interval (pointInterval value)) / 2 = mid interval * value
  rw [standardLower_pointInterval, standardUpper_pointInterval, mid]
  have hminmax :
      min (interval.lower * value) (interval.upper * value) +
        max (interval.lower * value) (interval.upper * value) =
      interval.lower * value + interval.upper * value :=
    min_add_max _ _
  linarith

/-- Radius of an interval multiplied by a point scalar, for a proper interval. -/
lemma rad_pointMul (interval : Interval) (value : ℚ) (proper : interval.IsProper) :
    rad (irMul interval (pointInterval value)) = rad interval * |value| := by
  show (standardUpper interval (pointInterval value) -
    standardLower interval (pointInterval value)) / 2 = rad interval * |value|
  rw [standardLower_pointInterval, standardUpper_pointInterval, rad]
  have hmax :
      max (interval.lower * value) (interval.upper * value) -
        min (interval.lower * value) (interval.upper * value) =
      |interval.upper * value - interval.lower * value| :=
    max_sub_min_eq_abs _ _
  have hfactor : interval.upper * value - interval.lower * value =
      (interval.upper - interval.lower) * value := by
    ring
  have habs : |interval.upper - interval.lower| = interval.upper - interval.lower := by
    apply abs_of_nonneg
    exact sub_nonneg.mpr proper
  rw [hmax, hfactor, abs_mul, habs]
  ring

lemma lower_eq_mid_sub_rad (interval : Interval) :
    interval.lower = mid interval - rad interval := by
  show interval.lower =
    (interval.lower + interval.upper) / 2 - (interval.upper - interval.lower) / 2
  ring

lemma upper_eq_mid_add_rad (interval : Interval) :
    interval.upper = mid interval + rad interval := by
  show interval.upper =
    (interval.lower + interval.upper) / 2 + (interval.upper - interval.lower) / 2
  ring

/-- Inclusion of intervals is exactly the point inequality
`|mid outer - mid inner| + rad inner ≤ rad outer`. -/
lemma included_iff_abs_mid_add_rad (inner outer : Interval) :
    Included inner outer ↔
      |mid outer - mid inner| + rad inner ≤ rad outer := by
  rw [Included, lower_eq_mid_sub_rad outer, upper_eq_mid_add_rad outer,
    lower_eq_mid_sub_rad inner, upper_eq_mid_add_rad inner]
  constructor
  · intro hbound
    have hleft : mid outer - mid inner ≤ rad outer - rad inner := by
      linarith [hbound.1]
    have hright : mid inner - mid outer ≤ rad outer - rad inner := by
      linarith [hbound.2]
    have habs : |mid outer - mid inner| ≤ rad outer - rad inner := by
      rw [abs_le]
      constructor
      · linarith
      · linarith
    linarith
  · intro hbound
    have hdiff : |mid outer - mid inner| ≤ rad outer - rad inner := by
      linarith
    have habs := abs_le.mp hdiff
    constructor <;> linarith [habs.1, habs.2]

lemma mid_rowProduct {m n : Nat} (matrix : Fin (m + 1) → Fin n → Interval)
    (point : Fin n → ℚ) (row : Fin (m + 1)) :
    mid (rowProduct matrix point row) =
      ∑ column, mid (matrix row column) * point column := by
  show ((∑ column, (irMul (matrix row column) (pointInterval (point column))).lower) +
      (∑ column, (irMul (matrix row column) (pointInterval (point column))).upper)) / 2 =
    ∑ column, mid (matrix row column) * point column
  rw [← Finset.sum_add_distrib, Finset.sum_div]
  apply Finset.sum_congr rfl
  intro column _
  exact mid_pointMul (matrix row column) (point column)

lemma rad_rowProduct {m n : Nat} (matrix : Fin (m + 1) → Fin n → Interval)
    (point : Fin n → ℚ) (row : Fin (m + 1))
    (proper : ∀ row column, (matrix row column).IsProper) :
    rad (rowProduct matrix point row) =
      ∑ column, rad (matrix row column) * |point column| := by
  show ((∑ column, (irMul (matrix row column) (pointInterval (point column))).upper) -
      (∑ column, (irMul (matrix row column) (pointInterval (point column))).lower)) / 2 =
    ∑ column, rad (matrix row column) * |point column|
  rw [← Finset.sum_sub_distrib, Finset.sum_div]
  apply Finset.sum_congr rfl
  intro column _
  exact rad_pointMul (matrix row column) (point column) (proper row column)

lemma rowProduct_proper {m n : Nat} (matrix : Fin (m + 1) → Fin n → Interval)
    (point : Fin n → ℚ) (proper : ∀ row column, (matrix row column).IsProper)
    (row : Fin (m + 1)) : (rowProduct matrix point row).IsProper := by
  have hrad := rad_rowProduct matrix point row proper
  have hnonnegative :
      0 ≤ ∑ column, rad (matrix row column) * |point column| := by
    apply Finset.sum_nonneg
    intro column _
    have hproper : 0 ≤ rad (matrix row column) := by
      show 0 ≤ ((matrix row column).upper - (matrix row column).lower) / 2
      have hle : (matrix row column).lower ≤ (matrix row column).upper := proper row column
      linarith
    exact mul_nonneg hproper (abs_nonneg _)
  have hradius : 0 ≤ rad (rowProduct matrix point row) := by
    rw [hrad]
    exact hnonnegative
  show (rowProduct matrix point row).lower ≤ (rowProduct matrix point row).upper
  have hunfolded : rad (rowProduct matrix point row) =
      ((rowProduct matrix point row).upper - (rowProduct matrix point row).lower) / 2 := rfl
  rw [hunfolded] at hradius
  linarith

/-- The maximum of `|d - r|` and `|d + r|` is `|d| + r` for a nonnegative
radius. -/
lemma max_abs_sub_add (distance radius : ℚ) (hradius : 0 ≤ radius) :
    max |distance - radius| |distance + radius| = |distance| + radius := by
  rcases le_total 0 distance with hnonnegative | hnonpositive
  · have habs : |distance| = distance := abs_of_nonneg hnonnegative
    have hsum : |distance + radius| = distance + radius :=
      abs_of_nonneg (by linarith)
    have hle : |distance - radius| ≤ |distance + radius| := by
      rw [hsum, abs_le]
      constructor <;> linarith
    rw [max_eq_right hle, hsum, habs]
  · have habs : |distance| = -distance := abs_of_nonpos hnonpositive
    have hdiff : |distance - radius| = -distance + radius := by
      have hnonpos : distance - radius ≤ 0 := by linarith
      rw [abs_of_nonpos hnonpos]
      ring
    have hle : |distance + radius| ≤ |distance - radius| := by
      rw [hdiff, abs_le]
      constructor <;> linarith
    rw [max_eq_left hle, hdiff, habs]

lemma mag_sub_pointInterval_eq (base : ℚ) (other : Interval)
    (proper : other.IsProper) :
    mag (sub (pointInterval base) other) = |base - mid other| + rad other := by
  have hradius : 0 ≤ rad other := by
    show 0 ≤ (other.upper - other.lower) / 2
    have hle : other.lower ≤ other.upper := proper
    linarith
  have hlower : base - other.lower = (base - mid other) + rad other := by
    rw [lower_eq_mid_sub_rad]
    ring
  have hupper : base - other.upper = (base - mid other) - rad other := by
    rw [upper_eq_mid_add_rad]
    ring
  show max |base - other.upper| |base - other.lower| = _
  rw [hupper, hlower]
  exact max_abs_sub_add _ _ hradius

lemma tolRow_eq_tolRowPoint {m n : Nat}
    (matrix : Fin (m + 1) → Fin n → Interval)
    (rhs : Fin (m + 1) → Interval) (point : Fin n → ℚ)
    (proper : ∀ row column, (matrix row column).IsProper) (row : Fin (m + 1)) :
    tolRow matrix rhs point row = tolRowPoint matrix rhs point row := by
  unfold tolRow tolRowPoint
  rw [mag_sub_pointInterval_eq (mid (rhs row)) (rowProduct matrix point row)
    (rowProduct_proper matrix point proper row)]
  rw [mid_rowProduct, rad_rowProduct matrix point row proper]
  rw [abs_sub_comm]
  ring

/-- Theorem 6.5.1: the tolerance solution set is the nonnegative level set of
the recognizing functional. -/
theorem tolerance_membership_iff_nonnegative {m n : Nat}
    (matrix : Fin (m + 1) → Fin n → Interval)
    (rhs : Fin (m + 1) → Interval) (point : Fin n → ℚ)
    (proper : ∀ row column, (matrix row column).IsProper) :
    toleranceMember matrix rhs point ↔
      ∀ row, 0 ≤ tolRowPoint matrix rhs point row := by
  constructor
  · intro hmember row
    have hrow := hmember row
    rw [included_iff_abs_mid_add_rad, mid_rowProduct,
      rad_rowProduct matrix point row proper] at hrow
    rw [abs_sub_comm] at hrow
    unfold tolRowPoint
    linarith
  · intro hnonnegative row
    rw [included_iff_abs_mid_add_rad, mid_rowProduct,
      rad_rowProduct matrix point row proper]
    unfold tolRowPoint at hnonnegative
    have hrow := hnonnegative row
    rw [abs_sub_comm] at hrow
    linarith

/-- Theorem 6.5.1 at the level of the minimum: `Tol(x) ≥ 0` exactly on the
tolerance set. -/
theorem tolerance_membership_iff_value_nonnegative {m n : Nat}
    (matrix : Fin (m + 1) → Fin n → Interval)
    (rhs : Fin (m + 1) → Interval) (point : Fin n → ℚ)
    (proper : ∀ row column, (matrix row column).IsProper) :
    toleranceMember matrix rhs point ↔ 0 ≤ tolValue matrix rhs point := by
  rw [tolerance_membership_iff_nonnegative matrix rhs point proper]
  constructor
  · intro hnonnegative
    exact Finset.le_inf' Finset.univ_nonempty _
      (fun row _ => hnonnegative row)
  · intro hvalue row
    exact le_trans hvalue (Finset.inf'_le _ (Finset.mem_univ row))

/-- Convexity of the absolute value along a convex combination. -/
lemma abs_weighted_le {weight : ℚ} (hnonnegative : 0 ≤ weight)
    (hupper : weight ≤ 1) (left right : ℚ) :
    |weight * left + (1 - weight) * right| ≤
      weight * |left| + (1 - weight) * |right| := by
  have hleft : |weight * left| = weight * |left| := by
    rw [abs_mul, abs_of_nonneg hnonnegative]
  have hright : |(1 - weight) * right| = (1 - weight) * |right| := by
    rw [abs_mul, abs_of_nonneg (by linarith)]
  calc
    |weight * left + (1 - weight) * right|
        ≤ |weight * left| + |(1 - weight) * right| := abs_add_le _ _
    _ = weight * |left| + (1 - weight) * |right| := by rw [hleft, hright]

/-- Proposition 6.5.1 at row level: each row of `Tol` is concave in the point.
-/
lemma tolRowPoint_concave {m n : Nat}
    (matrix : Fin (m + 1) → Fin n → Interval)
    (rhs : Fin (m + 1) → Interval)
    (proper : ∀ row column, (matrix row column).IsProper)
    (row : Fin (m + 1)) {weight : ℚ} (hnonnegative : 0 ≤ weight)
    (hupper : weight ≤ 1) (left right : Fin n → ℚ) :
    weight * tolRowPoint matrix rhs left row +
        (1 - weight) * tolRowPoint matrix rhs right row ≤
      tolRowPoint matrix rhs
        (fun column => weight * left column + (1 - weight) * right column) row := by
  unfold tolRowPoint
  dsimp only
  have hcomplement : 0 ≤ 1 - weight := by linarith
  have hsum :
      ∑ column,
        rad (matrix row column) *
          |weight * left column + (1 - weight) * right column| ≤
      weight * (∑ column, rad (matrix row column) * |left column|) +
        (1 - weight) * (∑ column, rad (matrix row column) * |right column|) := by
    rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
    apply Finset.sum_le_sum
    intro column _
    have hproper : 0 ≤ rad (matrix row column) := by
      show 0 ≤ ((matrix row column).upper - (matrix row column).lower) / 2
      have hle : (matrix row column).lower ≤ (matrix row column).upper :=
        proper row column
      linarith
    have hconvex := abs_weighted_le hnonnegative hupper
      (left column) (right column)
    have hfactor :
        weight * (rad (matrix row column) * |left column|) +
            (1 - weight) * (rad (matrix row column) * |right column|) =
          rad (matrix row column) *
            (weight * |left column| + (1 - weight) * |right column|) := by
      ring
    rw [hfactor]
    exact mul_le_mul_of_nonneg_left hconvex hproper
  have hsum_mid :
      (∑ column, mid (matrix row column) *
          (weight * left column + (1 - weight) * right column)) =
        weight * (∑ column, mid (matrix row column) * left column) +
          (1 - weight) * (∑ column, mid (matrix row column) * right column) := by
    rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro column _
    ring
  have hlinear :
      (∑ column, mid (matrix row column) *
          (weight * left column + (1 - weight) * right column)) - mid (rhs row) =
        weight * ((∑ column, mid (matrix row column) * left column) - mid (rhs row)) +
          (1 - weight) *
            ((∑ column, mid (matrix row column) * right column) - mid (rhs row)) := by
    rw [hsum_mid]
    ring
  have hdiff :
      |(∑ column, mid (matrix row column) *
          (weight * left column + (1 - weight) * right column)) - mid (rhs row)| ≤
        weight * |(∑ column, mid (matrix row column) * left column) - mid (rhs row)| +
          (1 - weight) *
            |(∑ column, mid (matrix row column) * right column) - mid (rhs row)| := by
    rw [hlinear]
    exact abs_weighted_le hnonnegative hupper _ _
  linarith [hsum, hdiff]

/-- Proposition 6.5.1: the recognizing functional `Tol` is concave. -/
theorem tolerance_functional_concave {m n : Nat}
    (matrix : Fin (m + 1) → Fin n → Interval)
    (rhs : Fin (m + 1) → Interval)
    (proper : ∀ row column, (matrix row column).IsProper) :
    ∀ (weight : ℚ), 0 ≤ weight → weight ≤ 1 → ∀ left right : Fin n → ℚ,
      weight * tolValue matrix rhs left + (1 - weight) * tolValue matrix rhs right ≤
        tolValue matrix rhs
          (fun column => weight * left column + (1 - weight) * right column) := by
  intro weight hnonnegative hupper left right
  have hcomplement : 0 ≤ 1 - weight := by linarith
  apply Finset.le_inf'
  intro row _
  have hleft : tolValue matrix rhs left ≤ tolRowPoint matrix rhs left row :=
    Finset.inf'_le _ (Finset.mem_univ row)
  have hright : tolValue matrix rhs right ≤ tolRowPoint matrix rhs right row :=
    Finset.inf'_le _ (Finset.mem_univ row)
  have hweighted := add_le_add
    (mul_le_mul_of_nonneg_left hleft hnonnegative)
    (mul_le_mul_of_nonneg_left hright hcomplement)
  exact le_trans hweighted
    (tolRowPoint_concave matrix rhs proper row hnonnegative hupper left right)
