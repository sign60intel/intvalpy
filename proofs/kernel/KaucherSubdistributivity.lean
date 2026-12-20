import kernel.KaucherStrictMonotonicity

/-!
Book §1.4/§2: the first case of subdistributivity of the Kaucher product,
`a (x + y) included a x + a y`, for a nonnegative left factor `a`.

* `krMul_lower_of_nonneg` and `krMul_upper_of_nonneg`: for `a >= 0` the
  Kaucher product has the exact endpoint formulas
  `lower = min (a_l x_l) (a_u x_l)` and `upper = max (a_l x_u) (a_u x_u)`;
* `krMul_add_subdistributive_of_nonneg`: subdistributivity for `a >= 0`.

The nonpositive case is also machine-checked (`krMul_lower_of_nonpos`,
`krMul_upper_of_nonpos`, `krMul_add_subdistributive_of_nonpos`), and so is
the straddling type (`krMul_lower_of_straddle`, `krMul_upper_of_straddle`,
`krMul_add_subdistributive_of_straddle`).  Hence subdistributivity holds for
every proper left factor.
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

lemma krMul_lower_of_nonpos {a x : Interval} (proper : a.IsProper) (hau : a.upper ≤ 0) :
    (krMul a x).lower = max (a.upper * x.upper) 0 - max (-a.lower * x.upper) 0 := by
  have hal : a.lower ≤ 0 := le_trans proper hau
  have h1 : max a.lower 0 = 0 := max_eq_right hal
  have h2 : max a.upper 0 = 0 := max_eq_right hau
  have h3 : max a.lower 0 - a.lower = -a.lower := by rw [h1]; ring
  have h4 : max a.upper 0 - a.upper = -a.upper := by rw [h2]; ring
  simp only [krMul, Interval.posPart, Interval.negPart, h1, h2, h3, h4]
  rw [zero_mul, zero_mul]
  simp only [zero_sub]
  by_cases hxu : 0 ≤ x.upper
  · have hx1 : max x.upper 0 = x.upper := max_eq_left hxu
    have hx2 : max x.upper 0 - x.upper = 0 := by rw [hx1]; ring
    rw [hx2, hx1]
    simp only [mul_zero, max_self]
    have hright : 0 ≤ -a.lower * x.upper := mul_nonneg (by linarith) hxu
    have hup' : x.upper * a.upper ≤ 0 := mul_nonpos_of_nonneg_of_nonpos hxu hau
    have hup : a.upper * x.upper ≤ 0 := mul_nonpos_of_nonpos_of_nonneg hau hxu
    rw [max_eq_right hright, max_eq_left hright, max_eq_right hup]
  · have hxneg : x.upper ≤ 0 := le_of_lt (lt_of_not_ge hxu)
    have hx1 : max x.upper 0 = 0 := max_eq_right hxneg
    have hx2 : max x.upper 0 - x.upper = -x.upper := by rw [hx1]; ring
    rw [hx2, hx1]
    simp only [mul_zero, zero_mul, sub_zero, max_self]
    have hup : 0 ≤ a.upper * x.upper := mul_nonneg_of_nonpos_of_nonpos hau hxneg
    have hright : 0 ≤ -a.upper * -x.upper := mul_nonneg (by linarith) (by linarith)
    rw [max_eq_right hright, max_eq_left hup, max_eq_right (mul_nonpos_of_nonneg_of_nonpos (by linarith) hxneg)]
    ring

lemma krMul_upper_of_nonpos {a x : Interval} (proper : a.IsProper) (hau : a.upper ≤ 0) :
    (krMul a x).upper = max (a.lower * x.lower) 0 - max (-a.upper * x.lower) 0 := by
  have hal : a.lower ≤ 0 := le_trans proper hau
  have h1 : max a.lower 0 = 0 := max_eq_right hal
  have h2 : max a.upper 0 = 0 := max_eq_right hau
  have h3 : max a.lower 0 - a.lower = -a.lower := by rw [h1]; ring
  have h4 : max a.upper 0 - a.upper = -a.upper := by rw [h2]; ring
  simp only [krMul, Interval.posPart, Interval.negPart, h1, h2, h3, h4]
  rw [zero_mul, zero_mul]
  simp only [zero_sub]
  by_cases hxl : 0 ≤ x.lower
  · have hx1 : max x.lower 0 = x.lower := max_eq_left hxl
    have hx2 : max x.lower 0 - x.lower = 0 := by rw [hx1]; ring
    rw [hx2, hx1]
    simp only [mul_zero, max_self]
    have hright : 0 ≤ -a.upper * x.lower := mul_nonneg (by linarith) hxl
    have hup : a.lower * x.lower ≤ 0 := mul_nonpos_of_nonpos_of_nonneg hal hxl
    rw [max_eq_right hright, max_eq_left hright, max_eq_right hup]
  · have hxneg : x.lower ≤ 0 := le_of_lt (lt_of_not_ge hxl)
    have hx1 : max x.lower 0 = 0 := max_eq_right hxneg
    have hx2 : max x.lower 0 - x.lower = -x.lower := by rw [hx1]; ring
    rw [hx2, hx1]
    simp only [mul_zero, zero_mul, sub_zero, max_self]
    have hright : 0 ≤ -a.lower * -x.lower := mul_nonneg (by linarith) (by linarith)
    have hlow : 0 ≤ a.lower * x.lower := mul_nonneg_of_nonpos_of_nonpos hal hxneg
    rw [max_eq_right hright, max_eq_left hlow]
    have hright' : -a.upper * x.lower ≤ 0 := mul_nonpos_of_nonneg_of_nonpos (by linarith) hxneg
    rw [max_eq_right hright']
    ring

theorem krMul_add_subdistributive_of_nonpos {a x y : Interval}
    (proper : a.IsProper) (hau : a.upper ≤ 0) :
    Included (krMul a (add x y)) (add (krMul a x) (krMul a y)) := by
  have hal : a.lower ≤ 0 := le_trans proper hau
  have hproper : a.lower ≤ a.upper := proper
  have g_le_lower : ∀ z : ℚ, max (a.upper * z) 0 - max (-a.lower * z) 0 ≤ a.lower * z := by
    intro z
    by_cases hz : 0 ≤ z
    · rw [max_eq_right (mul_nonpos_of_nonpos_of_nonneg hau hz),
        max_eq_left (mul_nonneg (by linarith) hz)]
      linarith
    · have hz' : z ≤ 0 := le_of_lt (lt_of_not_ge hz)
      rw [max_eq_left (mul_nonneg_of_nonpos_of_nonpos hau hz'),
        max_eq_right (mul_nonpos_of_nonneg_of_nonpos (by linarith) hz')]
      nlinarith [hproper, hz']
  have g_le_upper : ∀ z : ℚ, max (a.upper * z) 0 - max (-a.lower * z) 0 ≤ a.upper * z := by
    intro z
    by_cases hz : 0 ≤ z
    · rw [max_eq_right (mul_nonpos_of_nonpos_of_nonneg hau hz),
        max_eq_left (mul_nonneg (by linarith) hz)]
      nlinarith [hproper, hz]
    · have hz' : z ≤ 0 := le_of_lt (lt_of_not_ge hz)
      rw [max_eq_left (mul_nonneg_of_nonpos_of_nonpos hau hz'),
        max_eq_right (mul_nonpos_of_nonneg_of_nonpos (by linarith) hz')]
      linarith
  have h_ge_lower : ∀ z : ℚ, a.lower * z ≤ max (a.lower * z) 0 - max (-a.upper * z) 0 := by
    intro z
    by_cases hz : 0 ≤ z
    · rw [max_eq_right (mul_nonpos_of_nonpos_of_nonneg (by linarith) hz),
        max_eq_left (mul_nonneg (by linarith) hz)]
      nlinarith [hproper, hz]
    · have hz' : z ≤ 0 := le_of_lt (lt_of_not_ge hz)
      rw [max_eq_left (mul_nonneg_of_nonpos_of_nonpos (by linarith) hz'),
        max_eq_right (mul_nonpos_of_nonneg_of_nonpos (by linarith) hz')]
      linarith
  have h_ge_upper : ∀ z : ℚ, a.upper * z ≤ max (a.lower * z) 0 - max (-a.upper * z) 0 := by
    intro z
    by_cases hz : 0 ≤ z
    · rw [max_eq_right (mul_nonpos_of_nonpos_of_nonneg (by linarith) hz),
        max_eq_left (mul_nonneg (by linarith) hz)]
      linarith
    · have hz' : z ≤ 0 := le_of_lt (lt_of_not_ge hz)
      rw [max_eq_left (mul_nonneg_of_nonpos_of_nonpos (by linarith) hz'),
        max_eq_right (mul_nonpos_of_nonneg_of_nonpos (by linarith) hz')]
      nlinarith [hproper, hz']
  constructor
  · show (krMul a x).lower + (krMul a y).lower ≤ (krMul a (add x y)).lower
    rw [krMul_lower_of_nonpos proper hau, krMul_lower_of_nonpos proper hau,
      krMul_lower_of_nonpos proper hau]
    simp only [add]
    by_cases hs : 0 ≤ x.upper + y.upper
    · have hs_form :
          max (a.upper * (x.upper + y.upper)) 0 -
            max (-a.lower * (x.upper + y.upper)) 0 = a.lower * (x.upper + y.upper) := by
        rw [max_eq_right (mul_nonpos_of_nonpos_of_nonneg hau hs),
          max_eq_left (mul_nonneg (by linarith) hs)]
        ring
      rw [hs_form]
      have hx := g_le_lower x.upper
      have hy := g_le_lower y.upper
      linarith
    · have hs' : x.upper + y.upper ≤ 0 := le_of_lt (lt_of_not_ge hs)
      have hs_form :
          max (a.upper * (x.upper + y.upper)) 0 -
            max (-a.lower * (x.upper + y.upper)) 0 = a.upper * (x.upper + y.upper) := by
        rw [max_eq_left (mul_nonneg_of_nonpos_of_nonpos hau hs'),
          max_eq_right (mul_nonpos_of_nonneg_of_nonpos (by linarith) hs')]
        ring
      rw [hs_form]
      have hx := g_le_upper x.upper
      have hy := g_le_upper y.upper
      linarith
  · show (krMul a (add x y)).upper ≤ (krMul a x).upper + (krMul a y).upper
    rw [krMul_upper_of_nonpos proper hau, krMul_upper_of_nonpos proper hau,
      krMul_upper_of_nonpos proper hau]
    simp only [add]
    by_cases hs : 0 ≤ x.lower + y.lower
    · have hs_form :
          max (a.lower * (x.lower + y.lower)) 0 -
            max (-a.upper * (x.lower + y.lower)) 0 = a.upper * (x.lower + y.lower) := by
        rw [max_eq_right (mul_nonpos_of_nonpos_of_nonneg (by linarith) hs),
          max_eq_left (mul_nonneg (by linarith) hs)]
        ring
      rw [hs_form]
      have hx := h_ge_upper x.lower
      have hy := h_ge_upper y.lower
      linarith
    · have hs' : x.lower + y.lower ≤ 0 := le_of_lt (lt_of_not_ge hs)
      have hs_form :
          max (a.lower * (x.lower + y.lower)) 0 -
            max (-a.upper * (x.lower + y.lower)) 0 = a.lower * (x.lower + y.lower) := by
        rw [max_eq_left (mul_nonneg_of_nonpos_of_nonpos (by linarith) hs'),
          max_eq_right (mul_nonpos_of_nonneg_of_nonpos (by linarith) hs')]
        ring
      rw [hs_form]
      have hx := h_ge_lower x.lower
      have hy := h_ge_lower y.lower
      linarith

lemma krMul_lower_of_straddle {a x : Interval} (hal : a.lower ≤ 0) (hau : 0 ≤ a.upper) :
    (krMul a x).lower = min (min (a.upper * x.lower) (a.lower * x.upper)) 0 := by
  have h1 : max a.lower 0 = 0 := max_eq_right hal
  have h2 : max a.upper 0 = a.upper := max_eq_left hau
  have h3 : max a.lower 0 - a.lower = -a.lower := by rw [h1]; ring
  have h4 : max a.upper 0 - a.upper = 0 := by rw [h2]; ring
  simp only [krMul, Interval.posPart, Interval.negPart, h1, h2, h3, h4]
  simp only [mul_zero, zero_mul, sub_zero, zero_sub, sub_self, max_self]
  simp only [min_def, max_def]
  split_ifs <;> nlinarith [hal, hau]

lemma krMul_upper_of_straddle {a x : Interval} (hal : a.lower ≤ 0) (hau : 0 ≤ a.upper) :
    (krMul a x).upper = max (max (a.upper * x.upper) (a.lower * x.lower)) 0 := by
  have h1 : max a.lower 0 = 0 := max_eq_right hal
  have h2 : max a.upper 0 = a.upper := max_eq_left hau
  have h3 : max a.lower 0 - a.lower = -a.lower := by rw [h1]; ring
  have h4 : max a.upper 0 - a.upper = 0 := by rw [h2]; ring
  simp only [krMul, Interval.posPart, Interval.negPart, h1, h2, h3, h4]
  simp only [mul_zero, zero_mul, sub_zero, zero_sub, sub_self, max_self]
  simp only [min_def, max_def]
  split_ifs <;> nlinarith [hal, hau]

theorem krMul_add_subdistributive_of_straddle {a x y : Interval}
    (proper : a.IsProper) (hal : a.lower ≤ 0) (hau : 0 ≤ a.upper) :
    Included (krMul a (add x y)) (add (krMul a x) (krMul a y)) := by
  constructor
  · show (krMul a x).lower + (krMul a y).lower ≤ (krMul a (add x y)).lower
    rw [krMul_lower_of_straddle hal hau, krMul_lower_of_straddle hal hau,
      krMul_lower_of_straddle hal hau]
    simp only [add]
    simp only [min_def]
    split_ifs <;> nlinarith [hal, hau]
  · show (krMul a (add x y)).upper ≤ (krMul a x).upper + (krMul a y).upper
    rw [krMul_upper_of_straddle hal hau, krMul_upper_of_straddle hal hau,
      krMul_upper_of_straddle hal hau]
    simp only [add]
    simp only [max_def]
    split_ifs <;> nlinarith [hal, hau]

end

end KaucherSubdistributivity

end IntvalpyKernel
