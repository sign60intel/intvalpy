import kernel.PolynomialDagWidthMonotonicity
import kernel.KrawczykMetricCore

/-!
Book theorem 3.2.2: first-order accuracy of the natural interval extension
under form-Lipschitz continuity,

`dist(f♮(x), ran(f, x)) <= C ||wid x||`.

The machine-checked core is the Lipschitz property of the polynomial-DAG
fragment of `f♮`.  For a finite rational polynomial DAG over proper endpoints
this file defines an explicit gradient-magnitude bound `partialBound` and proves

`dist(evaluate dag inner, evaluate dag outer) <=
   sum_j partialBound dag outer j * dist(inner j, outer j)`

for every inner box included in an outer box.  For a point `p` of the box the
right-hand side is at most `sum_j partialBound dag box j * wid(box j)`, which is
the book's estimate with `C = partialBound` in the absolute weighted norm.  The
book's final step uses only that `ran(f, x)` is contained in `f♮(x)` and that
`f♮` is exact at points; both are documented rather than re-proved here.  Real
completeness, norm equivalence, division, powers, transcendental functions,
binary64 and compiled execution are not claimed.
-/

namespace IntvalpyKernel

namespace PolynomialDagLipschitz

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalMetricCore (dist_nonneg)
open _root_.IntvalpyKernel.IntervalNormCore (mag mag_nonneg mag_monotone)
open _root_.IntvalpyKernel.KrawczykMetricCore (idist abs_min_sub_min_le)
open _root_.IntvalpyKernel.RationalExpressionCore
open _root_.IntvalpyKernel.RationalExpressionCore.PolynomialDag

set_option maxHeartbeats 2000000

lemma idist_comm (a b : Interval) : idist a b = idist b a := by
  simp only [idist, IntervalMetricCore.dist]
  rw [abs_sub_comm b.lower a.lower, abs_sub_comm b.upper a.upper]

lemma idist_add_le (a b c d : Interval) :
    idist (add a b) (add c d) ≤ idist a c + idist b d := by
  apply max_le
  · calc
      |(add a b).lower - (add c d).lower|
          = |(a.lower - c.lower) + (b.lower - d.lower)| := by
            show |a.lower + b.lower - (c.lower + d.lower)| = _
            ring_nf
      _ ≤ |a.lower - c.lower| + |b.lower - d.lower| := abs_add_le _ _
      _ ≤ idist a c + idist b d :=
          add_le_add (le_max_left _ _) (le_max_left _ _)
  · calc
      |(add a b).upper - (add c d).upper|
          = |(a.upper - c.upper) + (b.upper - d.upper)| := by
            show |a.upper + b.upper - (c.upper + d.upper)| = _
            ring_nf
      _ ≤ |a.upper - c.upper| + |b.upper - d.upper| := abs_add_le _ _
      _ ≤ idist a c + idist b d :=
          add_le_add (le_max_right _ _) (le_max_right _ _)

lemma idist_neg (a b : Interval) :
    idist (Interval.neg a) (Interval.neg b) = idist a b := by
  rcases a with ⟨al, au⟩
  rcases b with ⟨bl, bu⟩
  have h1 : -al - -bl = -(al - bl) := by ring
  have h2 : -au - -bu = -(au - bu) := by ring
  simp only [idist, IntervalMetricCore.dist, Interval.neg, h1, h2, abs_neg]
  exact max_comm _ _

/-- Scalar product-difference bound. -/
lemma abs_mul_sub_mul_le (x y x' y' dx dy mx my : ℚ)
    (hx : |x - x'| ≤ dx) (hy : |y - y'| ≤ dy)
    (hx' : |x'| ≤ mx) (hy' : |y| ≤ my)
    (hdx : 0 ≤ dx) (_hdy : 0 ≤ dy) (hmx : 0 ≤ mx) :
    |x * y - x' * y'| ≤ dx * my + mx * dy := by
  have hrewrite : x * y - x' * y' = (x - x') * y + x' * (y - y') := by ring
  rw [hrewrite]
  have h1 : |(x - x') * y| ≤ dx * my := by
    rw [abs_mul]
    exact mul_le_mul hx hy' (abs_nonneg _) hdx
  have h2 : |x' * (y - y')| ≤ mx * dy := by
    rw [abs_mul]
    exact mul_le_mul hx' hy (abs_nonneg _) hmx
  exact le_trans (abs_add_le _ _) (add_le_add h1 h2)

lemma idist_nonneg (a b : Interval) : 0 ≤ idist a b :=
  le_trans (abs_nonneg _) (le_max_left _ _)

/-- Lipschitz bound for the interval product. -/
lemma idist_irMul_le (left left' right right' : Interval)
    (left_proper : left.IsProper) (right_proper : right.IsProper)
    (left_inclusion : Included left left')
    (right_inclusion : Included right right') :
    idist (irMul left right) (irMul left' right') ≤
      idist left left' * mag right' + mag left' * idist right right' := by
  have hleftMag : mag left ≤ mag left' := mag_monotone left_proper left_inclusion
  have hrightMag : mag right ≤ mag right' := mag_monotone right_proper right_inclusion
  have h11 : |left.lower * right.lower - left'.lower * right'.lower| ≤
      idist left left' * mag right' + mag left' * idist right right' :=
    abs_mul_sub_mul_le _ _ _ _ _ _ _ _
      (le_max_left _ _) (le_max_left _ _) (le_max_left _ _)
      (le_trans (le_max_left _ _) hrightMag)
      (idist_nonneg _ _) (idist_nonneg _ _) (mag_nonneg _)
  have h12 : |left.lower * right.upper - left'.lower * right'.upper| ≤
      idist left left' * mag right' + mag left' * idist right right' :=
    abs_mul_sub_mul_le _ _ _ _ _ _ _ _
      (le_max_left _ _) (le_max_right _ _) (le_max_left _ _)
      (le_trans (le_max_right _ _) hrightMag)
      (idist_nonneg _ _) (idist_nonneg _ _) (mag_nonneg _)
  have h21 : |left.upper * right.lower - left'.upper * right'.lower| ≤
      idist left left' * mag right' + mag left' * idist right right' :=
    abs_mul_sub_mul_le _ _ _ _ _ _ _ _
      (le_max_right _ _) (le_max_left _ _) (le_max_right _ _)
      (le_trans (le_max_left _ _) hrightMag)
      (idist_nonneg _ _) (idist_nonneg _ _) (mag_nonneg _)
  have h22 : |left.upper * right.upper - left'.upper * right'.upper| ≤
      idist left left' * mag right' + mag left' * idist right right' :=
    abs_mul_sub_mul_le _ _ _ _ _ _ _ _
      (le_max_right _ _) (le_max_right _ _) (le_max_right _ _)
      (le_trans (le_max_right _ _) hrightMag)
      (idist_nonneg _ _) (idist_nonneg _ _) (mag_nonneg _)
  apply max_le
  · have hA : |min (left.lower * right.lower) (left.lower * right.upper) -
        min (left'.lower * right'.lower) (left'.lower * right'.upper)| ≤
        idist left left' * mag right' + mag left' * idist right right' :=
      le_trans (abs_min_sub_min_le _ _ _ _) (max_le h11 h12)
    have hB : |min (left.upper * right.lower) (left.upper * right.upper) -
        min (left'.upper * right'.lower) (left'.upper * right'.upper)| ≤
        idist left left' * mag right' + mag left' * idist right right' :=
      le_trans (abs_min_sub_min_le _ _ _ _) (max_le h21 h22)
    exact le_trans (abs_min_sub_min_le _ _ _ _) (max_le hA hB)
  · have hA : |max (left.lower * right.lower) (left.lower * right.upper) -
        max (left'.lower * right'.lower) (left'.lower * right'.upper)| ≤
        idist left left' * mag right' + mag left' * idist right right' :=
      le_trans (abs_max_sub_max_le_max _ _ _ _) (max_le h11 h12)
    have hB : |max (left.upper * right.lower) (left.upper * right.upper) -
        max (left'.upper * right'.lower) (left'.upper * right'.upper)| ≤
        idist left left' * mag right' + mag left' * idist right right' :=
      le_trans (abs_max_sub_max_le_max _ _ _ _) (max_le h21 h22)
    exact le_trans (abs_max_sub_max_le_max _ _ _ _) (max_le hA hB)

/-- Explicit gradient-magnitude bound of a polynomial DAG on a box. -/
def partialBound {n : Nat} (dag : PolynomialDag n) (box : Fin n → Interval) :
    Fin n → ℚ :=
  match dag with
  | const _ => fun _ => 0
  | var index => fun other => if other = index then 1 else 0
  | plus left right =>
      fun index => partialBound left box index + partialBound right box index
  | minus left right =>
      fun index => partialBound left box index + partialBound right box index
  | times left right =>
      fun index =>
        mag (evaluate right box) * partialBound left box index +
          mag (evaluate left box) * partialBound right box index
  | opposite operand => partialBound operand box

lemma partialBound_nonneg {n : Nat} (dag : PolynomialDag n)
    (box : Fin n → Interval) (index : Fin n) : 0 ≤ partialBound dag box index := by
  induction dag with
  | const value => simp [partialBound]
  | var other => by_cases same : index = other <;> simp [partialBound, same]
  | plus left right ih_left ih_right =>
      simp only [partialBound]
      exact add_nonneg ih_left ih_right
  | minus left right ih_left ih_right =>
      simp only [partialBound]
      exact add_nonneg ih_left ih_right
  | times left right ih_left ih_right =>
      simp only [partialBound]
      exact add_nonneg (mul_nonneg (mag_nonneg _) ih_left)
        (mul_nonneg (mag_nonneg _) ih_right)
  | opposite operand ih_operand => simpa [partialBound] using ih_operand

/-- Form-Lipschitz bound for the polynomial-DAG fragment of the natural
interval extension. -/
theorem rational_polynomial_dag_lipschitz {n : Nat} (dag : PolynomialDag n) :
    constantsProper dag →
    ∀ {inner outer : Fin n → Interval},
      boxProper inner →
      boxProper outer →
      boxIncluded inner outer →
      idist (evaluate dag inner) (evaluate dag outer) ≤
        ∑ index, partialBound dag outer index * idist (inner index) (outer index) := by
  induction dag with
  | const value =>
      intro constants_proper inner outer inner_proper outer_proper box_inclusion
      simp [evaluate, partialBound, idist, IntervalMetricCore.dist]
  | var position =>
      intro constants_proper inner outer inner_proper outer_proper box_inclusion
      simp only [evaluate, partialBound]
      rw [Finset.sum_eq_single position]
      · simp
      · intro other _ different
        simp [different]
      · intro absent
        exact absurd (Finset.mem_univ position) absent
  | plus left right ih_left ih_right =>
      intro constants_proper inner outer inner_proper outer_proper box_inclusion
      rcases constants_proper with ⟨left_constants, right_constants⟩
      have left_bound :=
        ih_left left_constants inner_proper outer_proper box_inclusion
      have right_bound :=
        ih_right right_constants inner_proper outer_proper box_inclusion
      calc
        idist (evaluate (plus left right) inner)
            (evaluate (plus left right) outer)
            = idist (add (evaluate left inner) (evaluate right inner))
                (add (evaluate left outer) (evaluate right outer)) := rfl
        _ ≤ idist (evaluate left inner) (evaluate left outer) +
              idist (evaluate right inner) (evaluate right outer) :=
            idist_add_le _ _ _ _
        _ ≤ (∑ index, partialBound left outer index *
                idist (inner index) (outer index)) +
              ∑ index, partialBound right outer index *
                idist (inner index) (outer index) :=
            add_le_add left_bound right_bound
        _ = ∑ index, (partialBound left outer index +
                partialBound right outer index) *
              idist (inner index) (outer index) := by
            rw [← Finset.sum_add_distrib]
            apply Finset.sum_congr rfl
            intro index _
            ring
  | minus left right ih_left ih_right =>
      intro constants_proper inner outer inner_proper outer_proper box_inclusion
      rcases constants_proper with ⟨left_constants, right_constants⟩
      have left_bound :=
        ih_left left_constants inner_proper outer_proper box_inclusion
      have right_bound :=
        ih_right right_constants inner_proper outer_proper box_inclusion
      calc
        idist (evaluate (minus left right) inner)
            (evaluate (minus left right) outer)
            = idist (add (evaluate left inner) (neg (evaluate right inner)))
                (add (evaluate left outer) (neg (evaluate right outer))) := rfl
        _ ≤ idist (evaluate left inner) (evaluate left outer) +
              idist (neg (evaluate right inner)) (neg (evaluate right outer)) :=
            idist_add_le _ _ _ _
        _ = idist (evaluate left inner) (evaluate left outer) +
              idist (evaluate right inner) (evaluate right outer) := by
            rw [idist_neg]
        _ ≤ (∑ index, partialBound left outer index *
                idist (inner index) (outer index)) +
              ∑ index, partialBound right outer index *
                idist (inner index) (outer index) :=
            add_le_add left_bound right_bound
        _ = ∑ index, (partialBound left outer index +
                partialBound right outer index) *
              idist (inner index) (outer index) := by
            rw [← Finset.sum_add_distrib]
            apply Finset.sum_congr rfl
            intro index _
            ring
  | times left right ih_left ih_right =>
      intro constants_proper inner outer inner_proper outer_proper box_inclusion
      rcases constants_proper with ⟨left_constants, right_constants⟩
      have left_inclusion : Included (evaluate left inner) (evaluate left outer) :=
        rational_polynomial_dag_inclusion_core left left_constants
          inner_proper outer_proper box_inclusion
      have right_inclusion : Included (evaluate right inner) (evaluate right outer) :=
        rational_polynomial_dag_inclusion_core right right_constants
          inner_proper outer_proper box_inclusion
      have left_bound :=
        ih_left left_constants inner_proper outer_proper box_inclusion
      have right_bound :=
        ih_right right_constants inner_proper outer_proper box_inclusion
      have left_inner_proper := evaluate_proper left left_constants inner_proper
      have right_inner_proper := evaluate_proper right right_constants inner_proper
      have product_bound :=
        idist_irMul_le (evaluate left inner) (evaluate left outer)
          (evaluate right inner) (evaluate right outer)
          left_inner_proper right_inner_proper left_inclusion right_inclusion
      calc
        idist (evaluate (times left right) inner)
            (evaluate (times left right) outer)
            = idist (irMul (evaluate left inner) (evaluate right inner))
                (irMul (evaluate left outer) (evaluate right outer)) := rfl
        _ ≤ idist (evaluate left inner) (evaluate left outer) *
              mag (evaluate right outer) +
            mag (evaluate left outer) *
              idist (evaluate right inner) (evaluate right outer) :=
            product_bound
        _ ≤ (∑ index, partialBound left outer index *
                idist (inner index) (outer index)) *
              mag (evaluate right outer) +
            mag (evaluate left outer) *
              (∑ index, partialBound right outer index *
                idist (inner index) (outer index)) := by
            apply add_le_add
            · exact mul_le_mul_of_nonneg_right left_bound (mag_nonneg _)
            · exact mul_le_mul_of_nonneg_left right_bound (mag_nonneg _)
        _ = ∑ index, (mag (evaluate right outer) *
                partialBound left outer index +
              mag (evaluate left outer) *
                partialBound right outer index) *
              idist (inner index) (outer index) := by
            rw [Finset.sum_mul, Finset.mul_sum, ← Finset.sum_add_distrib]
            apply Finset.sum_congr rfl
            intro index _
            ring
  | opposite operand ih_operand =>
      intro constants_proper inner outer inner_proper outer_proper box_inclusion
      have operand_bound :=
        ih_operand constants_proper inner_proper outer_proper box_inclusion
      calc
        idist (evaluate (opposite operand) inner)
            (evaluate (opposite operand) outer)
            = idist (neg (evaluate operand inner))
                (neg (evaluate operand outer)) := rfl
        _ = idist (evaluate operand inner) (evaluate operand outer) := idist_neg _ _
        _ ≤ ∑ index, partialBound operand outer index *
              idist (inner index) (outer index) := operand_bound

/-- Point-box corollary: the distance from the natural extension to the value
at any point of the box is bounded by the gradient bound times the width. -/
theorem rational_polynomial_dag_point_distance {n : Nat} (dag : PolynomialDag n)
    (constants_proper : constantsProper dag) {box : Fin n → Interval}
    (box_proper : boxProper box) (point : Fin n → ℚ)
    (point_member : ∀ index,
      (box index).lower ≤ point index ∧ point index ≤ (box index).upper) :
    idist (evaluate dag box)
        (evaluate dag (fun index => ⟨point index, point index⟩)) ≤
      ∑ index, partialBound dag box index *
        ((box index).upper - (box index).lower) := by
  have point_proper : boxProper (fun index => (⟨point index, point index⟩ : Interval)) :=
    fun _ => le_rfl
  have point_included :
      boxIncluded (fun index => (⟨point index, point index⟩ : Interval)) box :=
    fun index => ⟨(point_member index).1, (point_member index).2⟩
  rw [idist_comm]
  refine le_trans
    (rational_polynomial_dag_lipschitz dag constants_proper point_proper
      box_proper point_included) ?_
  apply Finset.sum_le_sum
  intro index _
  apply mul_le_mul_of_nonneg_left ?_ (partialBound_nonneg dag box index)
  show max |point index - (box index).lower|
      |point index - (box index).upper| ≤
    (box index).upper - (box index).lower
  have member := point_member index
  apply max_le
  · rw [abs_of_nonneg (by linarith [member.1])]
    linarith [member.2]
  · rw [abs_of_nonpos (by linarith [member.2])]
    linarith [member.1]

end PolynomialDagLipschitz

end IntvalpyKernel
