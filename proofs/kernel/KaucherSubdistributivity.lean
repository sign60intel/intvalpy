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
`krMul_add_subdistributive_of_straddle`).  Hence subdistributivity
(`krMul_add_subdistributive`) holds for every proper left factor.  For a
proper `a` the product with a symmetric interval is exact:
`krMul a [-d, d] = [-d |a|, d |a|]` for `d >= 0` (`krMul_symmetric_eq`), hence
`krMul a [-d, d]` is included in `[-d |a|, d |a|]`
(`krMul_symmetric_included`).  Finally `krMul_member`: a product of members
of two proper intervals is a member of their Kaucher product, from the
bilinear corner bound `mul_mem_corners` (the extremum of a bilinear function
on a rectangle is at a corner).
-/

namespace IntvalpyKernel

namespace KaucherSubdistributivity

open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalNormCore (mag)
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

lemma krMul_symmetric_eq {a : Interval} (proper : a.IsProper) {d : ℚ} (hd : 0 ≤ d) :
    krMul a ⟨-d, d⟩ = ⟨-(d * mag a), d * mag a⟩ := by
  have hd' : -d ≤ 0 := by linarith
  have hproper : a.lower ≤ a.upper := proper
  rcases le_total 0 a.lower with hal | hal
  · have hau : 0 ≤ a.upper := le_trans hal proper
    have hmag : mag a = a.upper := by
      unfold mag
      rw [abs_of_nonneg hal, abs_of_nonneg hau, max_eq_right proper]
    apply Interval.ext
    · show (krMul a ⟨-d, d⟩).lower = -(d * mag a)
      rw [krMul_lower_of_nonneg proper hal hau]
      change min (a.lower * -d) (a.upper * -d) = -(d * mag a)
      rw [hmag, min_eq_right (mul_le_mul_of_nonpos_right proper hd')]
      ring
    · show (krMul a ⟨-d, d⟩).upper = d * mag a
      rw [krMul_upper_of_nonneg proper hal hau]
      change max (a.lower * d) (a.upper * d) = d * mag a
      rw [hmag, max_eq_right (mul_le_mul_of_nonneg_right proper hd)]
      ring
  · rcases le_total 0 a.upper with hau | hau
    · have hmag : mag a = max (-a.lower) a.upper := by
        unfold mag
        rw [abs_of_nonpos hal, abs_of_nonneg hau]
      have inner_nonpos : min (a.upper * -d) (a.lower * d) ≤ 0 :=
        le_trans (min_le_left _ _) (mul_nonpos_of_nonneg_of_nonpos hau hd')
      have outer_nonneg : 0 ≤ max (a.upper * d) (a.lower * -d) :=
        le_trans (mul_nonneg hau hd) (le_max_left _ _)
      apply Interval.ext
      · show (krMul a ⟨-d, d⟩).lower = -(d * mag a)
        rw [krMul_lower_of_straddle hal hau]
        change min (min (a.upper * -d) (a.lower * d)) 0 = -(d * mag a)
        rw [hmag, min_eq_left inner_nonpos]
        rcases le_total (-a.lower) a.upper with h | h
        · have hsum : 0 ≤ (a.lower + a.upper) * d := mul_nonneg (by linarith) hd
          rw [max_eq_right h, min_eq_left (by nlinarith [hsum])]
          ring
        · have hsum : (a.lower + a.upper) * d ≤ 0 :=
            mul_nonpos_of_nonpos_of_nonneg (by linarith) hd
          rw [max_eq_left h, min_eq_right (by nlinarith [hsum])]
          ring
      · show (krMul a ⟨-d, d⟩).upper = d * mag a
        rw [krMul_upper_of_straddle hal hau]
        change max (max (a.upper * d) (a.lower * -d)) 0 = d * mag a
        rw [hmag, max_eq_left outer_nonneg]
        rcases le_total (-a.lower) a.upper with h | h
        · have hmul : a.lower * -d ≤ a.upper * d := by
            rw [mul_neg]
            have h' := mul_le_mul_of_nonneg_right h hd
            rwa [neg_mul] at h'
          rw [max_eq_right h, max_eq_left hmul]
          ring
        · have hmul : a.upper * d ≤ a.lower * -d := by
            rw [mul_neg]
            have h' := mul_le_mul_of_nonneg_right h hd
            rwa [neg_mul] at h'
          rw [max_eq_left h, max_eq_right hmul]
          ring
    · have hmag : mag a = -a.lower := by
        unfold mag
        rw [abs_of_nonpos hal, abs_of_nonpos hau, max_eq_left]
        linarith
      apply Interval.ext
      · show (krMul a ⟨-d, d⟩).lower = -(d * mag a)
        rw [krMul_lower_of_nonpos proper hau]
        change max (a.upper * d) 0 - max (-a.lower * d) 0 = -(d * mag a)
        rw [hmag, max_eq_right (mul_nonpos_of_nonpos_of_nonneg hau hd),
          max_eq_left (mul_nonneg (by linarith) hd)]
        ring
      · show (krMul a ⟨-d, d⟩).upper = d * mag a
        rw [krMul_upper_of_nonpos proper hau]
        change max (a.lower * -d) 0 - max (-a.upper * -d) 0 = d * mag a
        rw [hmag, max_eq_left (mul_nonneg_of_nonpos_of_nonpos hal hd'),
          max_eq_right (mul_nonpos_of_nonneg_of_nonpos (by linarith) hd')]
        ring

lemma krMul_symmetric_included {a : Interval} (proper : a.IsProper) {d : ℚ} (hd : 0 ≤ d) :
    Included (krMul a ⟨-d, d⟩) ⟨-(d * mag a), d * mag a⟩ := by
  rw [krMul_symmetric_eq proper hd]
  exact ⟨le_refl _, le_refl _⟩

theorem krMul_add_subdistributive {a x y : Interval} (proper : a.IsProper) :
    Included (krMul a (add x y)) (add (krMul a x) (krMul a y)) := by
  rcases le_total 0 a.lower with hal | hal
  · exact krMul_add_subdistributive_of_nonneg proper hal (le_trans hal proper)
  · rcases le_total 0 a.upper with hau | hau
    · exact krMul_add_subdistributive_of_straddle proper hal hau
    · exact krMul_add_subdistributive_of_nonpos proper hau

lemma linear_corner_bounds {a b t x : ℚ} (hab : a ≤ b) (hax : a ≤ x)
    (hxb : x ≤ b) :
    min (t * a) (t * b) ≤ t * x ∧ t * x ≤ max (t * a) (t * b) := by
  rcases le_total 0 t with ht | ht
  · exact ⟨le_trans (min_le_left _ _) (mul_le_mul_of_nonneg_left hax ht),
      le_trans (mul_le_mul_of_nonneg_left hxb ht) (le_max_right _ _)⟩
  · constructor
    · have key : t * b ≤ t * x := by nlinarith
      exact le_trans (min_le_right _ _) key
    · have key : t * x ≤ t * a := by nlinarith
      exact le_trans key (le_max_left _ _)

lemma mul_mem_corners {xl xu yl yu x' y' : ℚ} (hxl : xl ≤ x') (hxu : x' ≤ xu)
    (hyl : yl ≤ y') (hyu : y' ≤ yu) :
    min (min (xl * yl) (xl * yu)) (min (xu * yl) (xu * yu)) ≤ x' * y' ∧
      x' * y' ≤ max (max (xl * yl) (xl * yu)) (max (xu * yl) (xu * yu)) := by
  have hx := linear_corner_bounds (le_trans hxl hxu) hxl hxu (t := y')
  have hy1 := linear_corner_bounds (le_trans hyl hyu) hyl hyu (t := xl)
  have hy2 := linear_corner_bounds (le_trans hyl hyu) hyl hyu (t := xu)
  constructor
  · have lower : min (min (xl * yl) (xl * yu)) (min (xu * yl) (xu * yu)) ≤
        min (y' * xl) (y' * xu) := by
      apply le_min
      · rw [mul_comm y' xl]
        exact le_trans (min_le_left _ _) hy1.1
      · rw [mul_comm y' xu]
        exact le_trans (min_le_right _ _) hy2.1
    have bound : min (y' * xl) (y' * xu) ≤ x' * y' := by
      have := hx.1
      rwa [mul_comm y' x'] at this
    exact le_trans lower bound
  · have lower : y' * x' ≤ max (y' * xl) (y' * xu) := hx.2
    have bound : max (y' * xl) (y' * xu) ≤
        max (max (xl * yl) (xl * yu)) (max (xu * yl) (xu * yu)) := by
      apply max_le
      · rw [mul_comm y' xl]
        exact le_trans hy1.2 (le_max_left _ _)
      · rw [mul_comm y' xu]
        exact le_trans hy2.2 (le_max_right _ _)
    rw [mul_comm y' x'] at lower
    exact le_trans lower bound

/-- A product of members of two proper intervals is a member of their
Kaucher product. -/
lemma krMul_member {x y : Interval} (hx : x.IsProper) (hy : y.IsProper)
    {x' y' : ℚ} (hx' : x.lower ≤ x' ∧ x' ≤ x.upper)
    (hy' : y.lower ≤ y' ∧ y' ≤ y.upper) :
    (krMul x y).lower ≤ x' * y' ∧ x' * y' ≤ (krMul x y).upper := by
  have corners := mul_mem_corners hx'.1 hx'.2 hy'.1 hy'.2
  rw [krMul_lower_eq_standardLower hx hy, krMul_upper_eq_standardUpper hx hy]
  exact corners



end

end KaucherSubdistributivity

end IntvalpyKernel
