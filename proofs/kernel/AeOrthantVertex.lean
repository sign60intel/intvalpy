import kernel.AeOrthant
import kernel.AeKaucher

/-!
Book §5.2, theorem 5.2.5: the intersection of the AE solution set with an
orthant is a convex polyhedron whose vertices solve point systems made of
vertex equations or coordinate hyperplanes.

`AeOrthant` machine-checks the convexity.  This file machine-checks the
vertex-equation part: on an orthant, if one of the two inequalities of the
characteristic inclusion is active (equality), then the equation is a vertex
equation of the characteristic system `Ac x = bc`:

* `vertexSlopeLower` / `vertexSlopeUpper`: the endpoint choices selected by
  the orthant sign;
* `vertexSlopeLower_member` / `vertexSlopeUpper_member`: each selected entry
  is an endpoint of the characteristic row (a vertex row);
* `active_lower_is_vertex_equation` / `active_upper_is_vertex_equation`:
  equality in the lower (upper) inequality gives
  `sum_j vertexSlope_j * x_j = bc endpoint`.

The extraction of `n` determining equations from the active set (rank) and
polyhedral algorithms are not claimed.
-/

namespace IntvalpyKernel

namespace AeOrthantVertex

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.AeCharacterization (rowSum)
open _root_.IntvalpyKernel.AeOrthant (Orthant rowSum_lower_on_orthant
  rowSum_upper_on_orthant)
open _root_.IntvalpyKernel.AeKaucher (characteristicRow characteristicRhs
  characteristic_rhs_lower characteristic_rhs_upper)

set_option maxHeartbeats 800000

noncomputable section

/-- Endpoint choices selected by the orthant sign for the lower inequality. -/
def vertexSlopeLower {n : Nat} (aAll aExist : Fin n → Fin n → Interval)
    (sign : Fin n → Bool) (row : Fin n) : Fin n → ℚ :=
  fun column =>
    if sign column then (aAll row column).lower + (aExist row column).upper
    else (aAll row column).upper + (aExist row column).lower

/-- Endpoint choices selected by the orthant sign for the upper inequality. -/
def vertexSlopeUpper {n : Nat} (aAll aExist : Fin n → Fin n → Interval)
    (sign : Fin n → Bool) (row : Fin n) : Fin n → ℚ :=
  fun column =>
    if sign column then (aAll row column).upper + (aExist row column).lower
    else (aAll row column).lower + (aExist row column).upper

lemma vertexSlopeLower_member {n : Nat}
    (aAll aExist : Fin n → Fin n → Interval) (sign : Fin n → Bool)
    (row column : Fin n) :
    vertexSlopeLower aAll aExist sign row column =
        (characteristicRow (aAll row) (aExist row) column).lower ∨
      vertexSlopeLower aAll aExist sign row column =
        (characteristicRow (aAll row) (aExist row) column).upper := by
  unfold vertexSlopeLower characteristicRow
  by_cases htrue : sign column
  · left
    simp [htrue, add, dual]
  · right
    simp [htrue, add, dual]

lemma vertexSlopeUpper_member {n : Nat}
    (aAll aExist : Fin n → Fin n → Interval) (sign : Fin n → Bool)
    (row column : Fin n) :
    vertexSlopeUpper aAll aExist sign row column =
        (characteristicRow (aAll row) (aExist row) column).lower ∨
      vertexSlopeUpper aAll aExist sign row column =
        (characteristicRow (aAll row) (aExist row) column).upper := by
  unfold vertexSlopeUpper characteristicRow
  by_cases htrue : sign column
  · right
    simp [htrue, add, dual]
  · left
    simp [htrue, add, dual]

/-- An active lower inequality on an orthant is a vertex equation of the
characteristic system. -/
theorem active_lower_is_vertex_equation {n : Nat}
    (aAll aExist : Fin n → Fin n → Interval) (bAll bExist : Fin n → Interval)
    (sign : Fin n → Bool) (point : Fin n → ℚ)
    (orthant : Orthant sign point)
    (properAll : ∀ i j, (aAll i j).IsProper)
    (properExist : ∀ i j, (aExist i j).IsProper)
    (row : Fin n)
    (active : (rowSum (aAll row) point).lower - (bAll row).upper =
      (bExist row).lower - (rowSum (aExist row) point).upper) :
    ∑ column, vertexSlopeLower aAll aExist sign row column * point column =
      (characteristicRhs (bAll row) (bExist row)).lower := by
  have lowerForm := rowSum_lower_on_orthant (aAll row) point sign orthant
    (fun column => properAll row column)
  have upperForm := rowSum_upper_on_orthant (aExist row) point sign orthant
    (fun column => properExist row column)
  have core : (rowSum (aAll row) point).lower + (rowSum (aExist row) point).upper =
      (bAll row).upper + (bExist row).lower := by
    linarith
  rw [lowerForm, upperForm] at core
  have combine :
      ∑ column, (if sign column then (aAll row column).lower
          else (aAll row column).upper) * point column +
        ∑ column, (if sign column then (aExist row column).upper
          else (aExist row column).lower) * point column =
      ∑ column, vertexSlopeLower aAll aExist sign row column * point column := by
    rw [← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro column _
    unfold vertexSlopeLower
    split_ifs <;> ring
  rw [← combine, core, characteristic_rhs_lower]

/-- An active upper inequality on an orthant is a vertex equation of the
characteristic system. -/
theorem active_upper_is_vertex_equation {n : Nat}
    (aAll aExist : Fin n → Fin n → Interval) (bAll bExist : Fin n → Interval)
    (sign : Fin n → Bool) (point : Fin n → ℚ)
    (orthant : Orthant sign point)
    (properAll : ∀ i j, (aAll i j).IsProper)
    (properExist : ∀ i j, (aExist i j).IsProper)
    (row : Fin n)
    (active : (rowSum (aAll row) point).upper - (bAll row).lower =
      (bExist row).upper - (rowSum (aExist row) point).lower) :
    ∑ column, vertexSlopeUpper aAll aExist sign row column * point column =
      (characteristicRhs (bAll row) (bExist row)).upper := by
  have lowerForm := rowSum_lower_on_orthant (aExist row) point sign orthant
    (fun column => properExist row column)
  have upperForm := rowSum_upper_on_orthant (aAll row) point sign orthant
    (fun column => properAll row column)
  have core : (rowSum (aAll row) point).upper + (rowSum (aExist row) point).lower =
      (bAll row).lower + (bExist row).upper := by
    linarith
  rw [upperForm, lowerForm] at core
  have combine :
      ∑ column, (if sign column then (aAll row column).upper
          else (aAll row column).lower) * point column +
        ∑ column, (if sign column then (aExist row column).lower
          else (aExist row column).upper) * point column =
      ∑ column, vertexSlopeUpper aAll aExist sign row column * point column := by
    rw [← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro column _
    unfold vertexSlopeUpper
    split_ifs <;> ring
  rw [← combine, core, characteristic_rhs_upper]

end

end AeOrthantVertex

end IntvalpyKernel
