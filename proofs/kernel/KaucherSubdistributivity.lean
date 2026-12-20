import kernel.KaucherStrictMonotonicity

/-!
Book §1.4/§2: the first case of subdistributivity of the Kaucher product,
`a (x + y) included a x + a y`, for a nonnegative left factor `a`.

* `krMul_lower_of_nonneg` and `krMul_upper_of_nonneg`: for `a >= 0` the
  Kaucher product has the exact endpoint formulas
  `lower = min (a_l x_l) (a_u x_l)` and `upper = max (a_l x_u) (a_u x_u)`;
* `krMul_add_subdistributive_of_nonneg`: subdistributivity for `a >= 0`.

The remaining Kaucher types of `a` (nonpositive and straddling zero) are not
claimed here.
-/

namespace IntvalpyKernel

namespace KaucherSubdistributivity

open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.KaucherStrictMonotonicity
  (krMul_lower_eq_of_pos krMul_upper_eq_of_pos)

set_option maxHeartbeats 800000

noncomputable section

/-- Lower endpoint of the Kaucher product for a nonnegative left factor. -/
lemma krMul_lower_of_nonneg {a x : Interval} (proper : a.IsProper)
    (hal : 0 ≤ a.lower) (hau : 0 ≤ a.upper) :
    (krMul a x).lower = min (a.lower * x.lower) (a.upper * x.lower) := by
  have hproper : a.lower ≤ a.upper := proper
  rw [krMul_lower_eq_of_pos hal hau]
  by_cases h : 0 ≤ x.lower
  · rw [if_pos h, min_eq_left (mul_le_mul_of_nonneg_right (by linarith) h)]
  · rw [if_neg h, min_eq_right]
    have hxl : x.lower ≤ 0 := le_of_lt (lt_of_not_ge h)
    exact mul_le_mul_of_nonpos_right hproper hxl

/-- Upper endpoint of the Kaucher product for a nonnegative left factor. -/
lemma krMul_upper_of_nonneg {a x : Interval} (proper : a.IsProper)
    (hal : 0 ≤ a.lower) (hau : 0 ≤ a.upper) :
    (krMul a x).upper = max (a.lower * x.upper) (a.upper * x.upper) := by
  have hproper : a.lower ≤ a.upper := proper
  rw [krMul_upper_eq_of_pos hal hau]
  by_cases h : 0 ≤ x.upper
  · rw [if_pos h, max_eq_right (mul_le_mul_of_nonneg_right (by linarith) h)]
  · rw [if_neg h, max_eq_left]
    have hxu : x.upper ≤ 0 := le_of_lt (lt_of_not_ge h)
    exact mul_le_mul_of_nonpos_right hproper hxu

/-- Subdistributivity of the Kaucher product for a nonnegative left
factor. -/
theorem krMul_add_subdistributive_of_nonneg {a x y : Interval}
    (proper : a.IsProper) (hal : 0 ≤ a.lower) (hau : 0 ≤ a.upper) :
    Included (krMul a (add x y)) (add (krMul a x) (krMul a y)) := by
  have hproper : a.lower ≤ a.upper := proper
  constructor
  · show (krMul a x).lower + (krMul a y).lower ≤ (krMul a (add x y)).lower
    rw [krMul_lower_of_nonneg proper hal hau,
      krMul_lower_of_nonneg proper hal hau,
      krMul_lower_of_nonneg proper hal hau]
    show min (a.lower * x.lower) (a.upper * x.lower) +
        min (a.lower * y.lower) (a.upper * y.lower) ≤
      min (a.lower * (x.lower + y.lower))
        (a.upper * (x.lower + y.lower))
    by_cases hsum : 0 ≤ x.lower + y.lower
    · have cross : a.lower * (x.lower + y.lower) ≤
          a.upper * (x.lower + y.lower) :=
        mul_le_mul_of_nonneg_right hproper hsum
      rw [min_eq_left cross]
      have first : min (a.lower * x.lower) (a.upper * x.lower) ≤
          a.lower * x.lower := min_le_left _ _
      have second : min (a.lower * y.lower) (a.upper * y.lower) ≤
          a.lower * y.lower := min_le_left _ _
      linarith
    · have cross : a.upper * (x.lower + y.lower) ≤
          a.lower * (x.lower + y.lower) :=
        mul_le_mul_of_nonpos_right hproper (le_of_lt (lt_of_not_ge hsum))
      rw [min_eq_right cross]
      have first : min (a.lower * x.lower) (a.upper * x.lower) ≤
          a.upper * x.lower := min_le_right _ _
      have second : min (a.lower * y.lower) (a.upper * y.lower) ≤
          a.upper * y.lower := min_le_right _ _
      linarith
  · show (krMul a (add x y)).upper ≤ (krMul a x).upper + (krMul a y).upper
    rw [krMul_upper_of_nonneg proper hal hau,
      krMul_upper_of_nonneg proper hal hau,
      krMul_upper_of_nonneg proper hal hau]
    show max (a.lower * (x.upper + y.upper))
        (a.upper * (x.upper + y.upper)) ≤
      max (a.lower * x.upper) (a.upper * x.upper) +
        max (a.lower * y.upper) (a.upper * y.upper)
    by_cases hsum : 0 ≤ x.upper + y.upper
    · have cross : a.lower * (x.upper + y.upper) ≤
          a.upper * (x.upper + y.upper) :=
        mul_le_mul_of_nonneg_right hproper hsum
      rw [max_eq_right cross]
      have first : a.upper * x.upper ≤
          max (a.lower * x.upper) (a.upper * x.upper) := le_max_right _ _
      have second : a.upper * y.upper ≤
          max (a.lower * y.upper) (a.upper * y.upper) := le_max_right _ _
      linarith
    · have cross : a.upper * (x.upper + y.upper) ≤
          a.lower * (x.upper + y.upper) :=
        mul_le_mul_of_nonpos_right hproper (le_of_lt (lt_of_not_ge hsum))
      rw [max_eq_left cross]
      have first : a.lower * x.upper ≤
          max (a.lower * x.upper) (a.upper * x.upper) := le_max_left _ _
      have second : a.lower * y.upper ≤
          max (a.lower * y.upper) (a.upper * y.upper) := le_max_left _ _
      linarith

end

end KaucherSubdistributivity

end IntvalpyKernel
