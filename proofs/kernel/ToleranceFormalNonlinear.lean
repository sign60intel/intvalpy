import kernel.FormalUnitedCore

/-!
Book §11.3, theorem 11.3.2: if a proper interval vector `x*` is a formal
solution of the interval system `F(a, x) = b`, then `x*` is an inner interval
estimate of the tolerance solution set, i.e. `x*` is contained in
`Xi_tol(F, a, b) = { x | (forall a in a) F(a, x) in b }`.

`ToleranceFormalInner` machine-checks the linear case `F(a, x) = a x`.
This file machine-checks the general logical structure:

* `MonotoneMap`: `F` is inclusion monotone in both arguments (the property of
  every interval arithmetic expression);
* `ToleranceMember`: interval membership in the tolerance solution set;
* `formal_solution_subset_tolerance`: a proper formal solution contains only
  tolerance members;
* `point_mem_of_formal_solution`: every point of a formal solution is a
  tolerance point solution;
* `linearMap` and `linear_monotone`: the linear product is a monotone map, so
  the linear case is an instance.

The monotonicity of a concrete nonlinear `F` is a hypothesis, not claimed.
-/

namespace IntvalpyKernel

namespace ToleranceFormalNonlinear

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.ToleranceFunctional (pointInterval)
open _root_.IntvalpyKernel.FormalAECore (productAt Matrix Vector)
open _root_.IntvalpyKernel.FormalAEInnerEstimate
  (PointVector Included_trans included_krMul_both)
open _root_.IntvalpyKernel.FormalUnited (included_interval_sum)

set_option maxHeartbeats 1000000

noncomputable section

/-- A map on interval data that is inclusion monotone in both arguments. -/
def MonotoneMap {m n : Nat}
    (map : Matrix m n → Vector n → Vector m) : Prop :=
  ∀ parameter parameter' box box',
    (∀ i j, Included (parameter i j) (parameter' i j)) →
    (∀ j, Included (box j) (box' j)) →
    ∀ i, Included (map parameter box i) (map parameter' box' i)

/-- Interval membership in the tolerance solution set of `F(a, x) = b`:
every point parameter in `a` maps the box into `b`. -/
def ToleranceMember {m n : Nat} (map : Matrix m n → Vector n → Vector m)
    (parameter : Matrix m n) (rhs : Vector m) (box : Vector n) : Prop :=
  ∀ entry : Fin m → Fin n → ℚ,
    (∀ i j, Included (pointInterval (entry i j)) (parameter i j)) →
    ∀ i, Included (map (fun i j => pointInterval (entry i j)) box i) (rhs i)

/-- Book theorem 11.3.2: a proper formal solution contains only tolerance
members. -/
theorem formal_solution_subset_tolerance {m n : Nat}
    (map : Matrix m n → Vector n → Vector m) (monotone : MonotoneMap map)
    (parameter : Matrix m n) (rhs : Vector m) {star : Vector n}
    (star_proper : ∀ j, (star j).IsProper)
    (formal : ∀ i, map parameter star i = rhs i) :
    ∀ box, (∀ j, Included (box j) (star j)) →
      ToleranceMember map parameter rhs box := by
  intro box within entry member i
  have step : Included
      (map (fun i j => pointInterval (entry i j)) box i)
      (map parameter star i) :=
    monotone _ _ _ _ member within i
  rwa [formal i] at step

/-- Every point of a formal solution is a tolerance point solution. -/
theorem point_mem_of_formal_solution {m n : Nat}
    (map : Matrix m n → Vector n → Vector m) (monotone : MonotoneMap map)
    (parameter : Matrix m n) (rhs : Vector m) {star : Vector n}
    (star_proper : ∀ j, (star j).IsProper)
    (formal : ∀ i, map parameter star i = rhs i)
    {point : Fin n → ℚ}
    (point_member : ∀ j, Included (pointInterval (point j)) (star j)) :
    ∀ entry : Fin m → Fin n → ℚ,
      (∀ i j, Included (pointInterval (entry i j)) (parameter i j)) →
      ∀ i, Included
        (map (fun i j => pointInterval (entry i j)) (PointVector point) i)
        (rhs i) := by
  intro entry member i
  have step : Included
      (map (fun i j => pointInterval (entry i j)) (PointVector point) i)
      (map parameter star i) :=
    monotone _ _ _ _
      member
      (fun j => point_member j) i
  rwa [formal i] at step

/-- The linear product as a map. -/
def linearMap {m n : Nat} (parameter : Matrix m n) (box : Vector n) :
    Vector m :=
  fun row => productAt parameter box row

/-- The linear product is inclusion monotone in both arguments. -/
theorem linear_monotone {m n : Nat} : MonotoneMap
    (linearMap : Matrix m n → Vector n → Vector m) := by
  intro parameter parameter' box box' parameter_order box_order row
  show Included (productAt parameter box row) (productAt parameter' box' row)
  have entries : ∀ column,
      Included (krMul (parameter row column) (box column))
        (krMul (parameter' row column) (box' column)) :=
    fun column => included_krMul_both
      (parameter_order row column) (box_order column)
  have summed := included_interval_sum entries
  exact ⟨summed.1, summed.2⟩

end

end ToleranceFormalNonlinear

end IntvalpyKernel
