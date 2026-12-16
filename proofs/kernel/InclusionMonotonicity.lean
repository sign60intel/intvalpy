import kernel.Basic
import kernel.KRMultiplication

/-!
Book proposition 1.2.2: the interval arithmetic operations are isotone with
respect to inclusion. The file machine-checks inclusion isotonicity for the
Kaucher sum, difference and product, and for Kaucher division by a zero-free
outer divisor (the book's formula (1.5) is defined only then).

The statements are machine-checked for rational endpoints only; they do not
cover floating-point evaluation or the compiled Cython kernel.
-/

namespace IntvalpyKernel

set_option maxHeartbeats 800000

namespace Interval

/-- The classical lower endpoint of the outer product bounds every product of
a point from the left interval and a point from the right interval. -/
private lemma standardLower_le_corner_product
    (a b c d x y : ℚ)
    (hax : a ≤ x) (hxb : x ≤ b) (hcy : c ≤ y) (hyd : y ≤ d) :
    standardLower ({ lower := a, upper := b } : Interval)
      ({ lower := c, upper := d } : Interval) ≤ x * y := by
  change min (min (a * c) (a * d)) (min (b * c) (b * d)) ≤ x * y
  by_cases hx : 0 ≤ x
  · by_cases hy : 0 ≤ y
    · by_cases hc : 0 ≤ c
      · have hac : a * c ≤ x * y := by
          calc
            a * c ≤ x * c := mul_le_mul_of_nonneg_right hax hc
            _ ≤ x * y := mul_le_mul_of_nonneg_left hcy hx
        exact le_trans (le_trans (min_le_left _ _) (min_le_left _ _)) hac
      · have hc_nonpos : c ≤ 0 := le_of_lt (lt_of_not_ge hc)
        have hbc : b * c ≤ x * y := by
          calc
            b * c ≤ x * c := mul_le_mul_of_nonpos_right hxb hc_nonpos
            _ ≤ x * y := mul_le_mul_of_nonneg_left hcy hx
        exact le_trans (le_trans (min_le_right _ _) (min_le_left _ _)) hbc
    · have hy_neg : y < 0 := lt_of_not_ge hy
      have hc_nonpos : c ≤ 0 := le_of_lt (lt_of_le_of_lt hcy hy_neg)
      have hbc : b * c ≤ x * y := by
        calc
          b * c ≤ x * c := mul_le_mul_of_nonpos_right hxb hc_nonpos
          _ ≤ x * y := mul_le_mul_of_nonneg_left hcy hx
      exact le_trans (le_trans (min_le_right _ _) (min_le_left _ _)) hbc
  · have hx_neg : x < 0 := lt_of_not_ge hx
    by_cases hy : 0 ≤ y
    · have hd_nonneg : 0 ≤ d := le_trans hy hyd
      have had : a * d ≤ x * y := by
        calc
          a * d ≤ x * d := mul_le_mul_of_nonneg_right hax hd_nonneg
          _ ≤ x * y := mul_le_mul_of_nonpos_left hyd (le_of_lt hx_neg)
      exact le_trans (le_trans (min_le_left _ _) (min_le_right _ _)) had
    · by_cases hd : 0 ≤ d
      · have had : a * d ≤ x * y := by
          calc
            a * d ≤ x * d := mul_le_mul_of_nonneg_right hax hd
            _ ≤ x * y := mul_le_mul_of_nonpos_left hyd (le_of_lt hx_neg)
        exact le_trans (le_trans (min_le_left _ _) (min_le_right _ _)) had
      · have hd_nonpos : d ≤ 0 := le_of_lt (lt_of_not_ge hd)
        have hbd : b * d ≤ x * y := by
          calc
            b * d ≤ x * d := mul_le_mul_of_nonpos_right hxb hd_nonpos
            _ ≤ x * y := mul_le_mul_of_nonpos_left hyd (le_of_lt hx_neg)
        exact le_trans (le_trans (min_le_right _ _) (min_le_right _ _)) hbd

/-- Every product of a point from each interval is bounded above by the
classical upper endpoint of the outer product. -/
private lemma corner_product_le_standardUpper
    (a b c d x y : ℚ)
    (hax : a ≤ x) (hxb : x ≤ b) (hcy : c ≤ y) (hyd : y ≤ d) :
    x * y ≤ standardUpper ({ lower := a, upper := b } : Interval)
      ({ lower := c, upper := d } : Interval) := by
  change x * y ≤ max (max (a * c) (a * d)) (max (b * c) (b * d))
  by_cases hx : 0 ≤ x
  · by_cases hy : 0 ≤ y
    · have hb_nonneg : 0 ≤ b := le_trans hx hxb
      have hbd : x * y ≤ b * d := by
        calc
          x * y ≤ b * y := mul_le_mul_of_nonneg_right hxb hy
          _ ≤ b * d := mul_le_mul_of_nonneg_left hyd hb_nonneg
      exact le_trans hbd (le_trans (le_max_right _ _) (le_max_right _ _))
    · have hy_neg : y < 0 := lt_of_not_ge hy
      by_cases ha : 0 ≤ a
      · have had : x * y ≤ a * d := by
          calc
            x * y ≤ a * y := mul_le_mul_of_nonpos_right hax (le_of_lt hy_neg)
            _ ≤ a * d := mul_le_mul_of_nonneg_left hyd ha
        exact le_trans had (le_trans (le_max_right _ _) (le_max_left _ _))
      · have ha_neg : a < 0 := lt_of_not_ge ha
        have hac : x * y ≤ a * c := by
          calc
            x * y ≤ a * y := mul_le_mul_of_nonpos_right hax (le_of_lt hy_neg)
            _ ≤ a * c := mul_le_mul_of_nonpos_left hcy (le_of_lt ha_neg)
        exact le_trans hac (le_trans (le_max_left _ _) (le_max_left _ _))
  · have hx_neg : x < 0 := lt_of_not_ge hx
    by_cases hy : 0 ≤ y
    · by_cases hb : 0 ≤ b
      · have hbd : x * y ≤ b * d := by
          calc
            x * y ≤ b * y := mul_le_mul_of_nonneg_right hxb hy
            _ ≤ b * d := mul_le_mul_of_nonneg_left hyd hb
        exact le_trans hbd (le_trans (le_max_right _ _) (le_max_right _ _))
      · have hb_neg : b < 0 := lt_of_not_ge hb
        have hbc : x * y ≤ b * c := by
          calc
            x * y ≤ b * y := mul_le_mul_of_nonneg_right hxb hy
            _ ≤ b * c := mul_le_mul_of_nonpos_left hcy (le_of_lt hb_neg)
        exact le_trans hbc (le_trans (le_max_left _ _) (le_max_right _ _))
    · have hy_neg : y < 0 := lt_of_not_ge hy
      have ha_neg : a < 0 := lt_of_le_of_lt hax hx_neg
      have hac : x * y ≤ a * c := by
        calc
          x * y ≤ a * y := mul_le_mul_of_nonpos_right hax (le_of_lt hy_neg)
          _ ≤ a * c := mul_le_mul_of_nonpos_left hcy (le_of_lt ha_neg)
      exact le_trans hac (le_trans (le_max_left _ _) (le_max_left _ _))

/-- Inclusion isotonicity for the rational Kaucher product formula. -/
theorem included_krMul
    {inner_left outer_left inner_right outer_right : Interval}
    (inner_left_proper : IsProper inner_left)
    (inner_right_proper : IsProper inner_right)
    (outer_left_proper : IsProper outer_left)
    (outer_right_proper : IsProper outer_right)
    (left_inclusion : Included inner_left outer_left)
    (right_inclusion : Included inner_right outer_right) :
    Included (krMul inner_left inner_right) (krMul outer_left outer_right) := by
  rcases inner_left with ⟨il, iu⟩
  rcases inner_right with ⟨irl, iru⟩
  rcases outer_left with ⟨ol, ou⟩
  rcases outer_right with ⟨orl, oru⟩
  change il ≤ iu at inner_left_proper
  change irl ≤ iru at inner_right_proper
  change ol ≤ ou at outer_left_proper
  change orl ≤ oru at outer_right_proper
  rcases left_inclusion with ⟨ol_le_il, iu_le_ou⟩
  rcases right_inclusion with ⟨orl_le_irl, iru_le_oru⟩
  change ol ≤ il at ol_le_il
  change iu ≤ ou at iu_le_ou
  change orl ≤ irl at orl_le_irl
  change iru ≤ oru at iru_le_oru
  have il_le_ou : il ≤ ou := le_trans inner_left_proper iu_le_ou
  have ol_le_iu : ol ≤ iu := le_trans ol_le_il inner_left_proper
  have irl_le_oru : irl ≤ oru := le_trans inner_right_proper iru_le_oru
  have orl_le_iru : orl ≤ iru := le_trans orl_le_irl inner_right_proper
  constructor
  · rw [krMul_lower_eq_standardLower
        (show IsProper ({ lower := ol, upper := ou } : Interval) from outer_left_proper)
        (show IsProper ({ lower := orl, upper := oru } : Interval) from outer_right_proper),
        krMul_lower_eq_standardLower
        (show IsProper ({ lower := il, upper := iu } : Interval) from inner_left_proper)
        (show IsProper ({ lower := irl, upper := iru } : Interval) from inner_right_proper)]
    apply le_min
    · apply le_min
      · exact standardLower_le_corner_product ol ou orl oru il irl
          ol_le_il il_le_ou orl_le_irl irl_le_oru
      · exact standardLower_le_corner_product ol ou orl oru il iru
          ol_le_il il_le_ou orl_le_iru iru_le_oru
    · apply le_min
      · exact standardLower_le_corner_product ol ou orl oru iu irl
          ol_le_iu iu_le_ou orl_le_irl irl_le_oru
      · exact standardLower_le_corner_product ol ou orl oru iu iru
          ol_le_iu iu_le_ou orl_le_iru iru_le_oru
  · rw [krMul_upper_eq_standardUpper
        (show IsProper ({ lower := il, upper := iu } : Interval) from inner_left_proper)
        (show IsProper ({ lower := irl, upper := iru } : Interval) from inner_right_proper),
        krMul_upper_eq_standardUpper
        (show IsProper ({ lower := ol, upper := ou } : Interval) from outer_left_proper)
        (show IsProper ({ lower := orl, upper := oru } : Interval) from outer_right_proper)]
    apply max_le
    · apply max_le
      · exact corner_product_le_standardUpper ol ou orl oru il irl
          ol_le_il il_le_ou orl_le_irl irl_le_oru
      · exact corner_product_le_standardUpper ol ou orl oru il iru
          ol_le_il il_le_ou orl_le_iru iru_le_oru
    · apply max_le
      · exact corner_product_le_standardUpper ol ou orl oru iu irl
          ol_le_iu iu_le_ou orl_le_irl irl_le_oru
      · exact corner_product_le_standardUpper ol ou orl oru iu iru
          ol_le_iu iu_le_ou orl_le_iru iru_le_oru

/-- Inclusion is compatible with the Kaucher sum. -/
theorem included_add {inner_left outer_left inner_right outer_right : Interval}
    (left_inclusion : Included inner_left outer_left)
    (right_inclusion : Included inner_right outer_right) :
    Included (add inner_left inner_right) (add outer_left outer_right) := by
  constructor
  · show outer_left.lower + outer_right.lower ≤
      inner_left.lower + inner_right.lower
    linarith [left_inclusion.1, right_inclusion.1]
  · show inner_left.upper + inner_right.upper ≤
      outer_left.upper + outer_right.upper
    linarith [left_inclusion.2, right_inclusion.2]

/-- Inclusion is compatible with the Kaucher difference. -/
theorem included_sub {inner_left outer_left inner_right outer_right : Interval}
    (left_inclusion : Included inner_left outer_left)
    (right_inclusion : Included inner_right outer_right) :
    Included (sub inner_left inner_right) (sub outer_left outer_right) := by
  constructor
  · show outer_left.lower - outer_right.upper ≤
      inner_left.lower - inner_right.upper
    linarith [left_inclusion.1, right_inclusion.2]
  · show inner_left.upper - inner_right.lower ≤
      outer_left.upper - outer_right.lower
    linarith [left_inclusion.2, right_inclusion.1]

/-- A zero-free outer interval makes every included inner interval zero-free. -/
lemma avoidsZero_included {inner outer : Interval} (inner_proper : IsProper inner)
    (inclusion : Included inner outer) (outer_zero_free : avoidsZero outer) :
    avoidsZero inner := by
  rcases outer_zero_free with ⟨hl, hu⟩ | ⟨hl, hu⟩
  · left
    have hlow : 0 < inner.lower := lt_of_lt_of_le hl inclusion.1
    exact ⟨hlow, by
      have hproper : inner.lower ≤ inner.upper := inner_proper
      linarith⟩
  · right
    have hup : inner.upper < 0 := lt_of_le_of_lt inclusion.2 hu
    exact ⟨by
      have hproper : inner.lower ≤ inner.upper := inner_proper
      linarith, hup⟩

/-- Reciprocal of `1/x` is monotone on same-sign pairs. -/
lemma one_div_le_one_div_of_same_sign {x y : ℚ} (hxy : x ≤ y)
    (hsign : 0 < x * y) : 1 / y ≤ 1 / x := by
  have hx : x ≠ 0 := by
    intro hzero
    rw [hzero, zero_mul] at hsign
    exact lt_irrefl _ hsign
  have hy : y ≠ 0 := by
    intro hzero
    rw [hzero, mul_zero] at hsign
    exact lt_irrefl _ hsign
  have hidentity : 1 / y - 1 / x = (x - y) / (x * y) := by
    field_simp [hx, hy]
  have hnonpos : (x - y) / (x * y) ≤ 0 :=
    div_nonpos_of_nonpos_of_nonneg (by linarith) (le_of_lt hsign)
  linarith [hidentity]

/-- The reciprocal of a zero-free proper interval is proper. -/
lemma reciprocal_proper {interval : Interval} (proper : IsProper interval)
    (zero_free : avoidsZero interval) : IsProper (reciprocal interval) := by
  show 1 / interval.upper ≤ 1 / interval.lower
  apply one_div_le_one_div_of_same_sign proper
  rcases zero_free with ⟨hl, hu⟩ | ⟨hl, hu⟩
  · exact mul_pos hl hu
  · exact mul_pos_of_neg_of_neg hl hu

/-- The reciprocal is inclusion-monotone on zero-free outer intervals. -/
theorem included_reciprocal {inner outer : Interval} (inner_proper : IsProper inner)
    (inclusion : Included inner outer) (outer_zero_free : avoidsZero outer) :
    Included (reciprocal inner) (reciprocal outer) := by
  have hsign_upper : 0 < inner.upper * outer.upper := by
    rcases outer_zero_free with ⟨hl, hu⟩ | ⟨hl, hu⟩
    · have hlow : 0 < inner.lower := lt_of_lt_of_le hl inclusion.1
      have hproper : inner.lower ≤ inner.upper := inner_proper
      exact mul_pos (by linarith) hu
    · have hup : inner.upper < 0 := lt_of_le_of_lt inclusion.2 hu
      exact mul_pos_of_neg_of_neg hup hu
  have hsign_lower : 0 < outer.lower * inner.lower := by
    rcases outer_zero_free with ⟨hl, hu⟩ | ⟨hl, hu⟩
    · have hlow : 0 < inner.lower := lt_of_lt_of_le hl inclusion.1
      exact mul_pos hl hlow
    · have hproper : inner.lower ≤ inner.upper := inner_proper
      have hup : inner.upper ≤ outer.upper := inclusion.2
      have hlow : inner.lower < 0 := by linarith
      exact mul_pos_of_neg_of_neg hl hlow
  constructor
  · show 1 / outer.upper ≤ 1 / inner.upper
    exact one_div_le_one_div_of_same_sign inclusion.2 hsign_upper
  · show 1 / inner.lower ≤ 1 / outer.lower
    exact one_div_le_one_div_of_same_sign inclusion.1 hsign_lower

/-- Inclusion isotonicity for the rational Kaucher division formula, for a
zero-free outer divisor (the book's formula (1.5) is defined only then). -/
theorem included_krDiv {inner_left outer_left inner_right outer_right : Interval}
    (inner_left_proper : IsProper inner_left)
    (inner_right_proper : IsProper inner_right)
    (outer_left_proper : IsProper outer_left)
    (outer_right_proper : IsProper outer_right)
    (outer_right_zero_free : avoidsZero outer_right)
    (left_inclusion : Included inner_left outer_left)
    (right_inclusion : Included inner_right outer_right) :
    Included (krDiv inner_left inner_right) (krDiv outer_left outer_right) := by
  have inner_right_zero_free : avoidsZero inner_right :=
    avoidsZero_included inner_right_proper right_inclusion outer_right_zero_free
  have inner_reciprocal_proper : IsProper (reciprocal inner_right) :=
    reciprocal_proper inner_right_proper inner_right_zero_free
  have outer_reciprocal_proper : IsProper (reciprocal outer_right) :=
    reciprocal_proper outer_right_proper outer_right_zero_free
  have reciprocal_inclusion : Included (reciprocal inner_right)
      (reciprocal outer_right) :=
    included_reciprocal inner_right_proper right_inclusion outer_right_zero_free
  change Included (krMul inner_left (reciprocal inner_right))
    (krMul outer_left (reciprocal outer_right))
  have inner_left_low : outer_left.lower ≤ inner_left.lower := left_inclusion.1
  have inner_left_high : inner_left.lower ≤ outer_left.upper :=
    le_trans inner_left_proper left_inclusion.2
  have inner_left_upp_low : outer_left.lower ≤ inner_left.upper :=
    le_trans left_inclusion.1 inner_left_proper
  have inner_left_upp_high : inner_left.upper ≤ outer_left.upper :=
    left_inclusion.2
  have inner_rec_low : (reciprocal outer_right).lower ≤
      (reciprocal inner_right).lower := reciprocal_inclusion.1
  have inner_rec_high : (reciprocal inner_right).lower ≤
      (reciprocal outer_right).upper :=
    le_trans inner_reciprocal_proper reciprocal_inclusion.2
  have inner_rec_upp_low : (reciprocal outer_right).lower ≤
      (reciprocal inner_right).upper :=
    le_trans reciprocal_inclusion.1 inner_reciprocal_proper
  have inner_rec_upp_high : (reciprocal inner_right).upper ≤
      (reciprocal outer_right).upper := reciprocal_inclusion.2
  constructor
  · rw [krMul_lower_eq_standardLower inner_left_proper inner_reciprocal_proper,
      krMul_lower_eq_standardLower outer_left_proper outer_reciprocal_proper]
    apply le_min
    · apply le_min
      · exact standardLower_le_corner_product outer_left.lower
          outer_left.upper (reciprocal outer_right).lower
          (reciprocal outer_right).upper inner_left.lower
          (reciprocal inner_right).lower inner_left_low inner_left_high
          inner_rec_low inner_rec_high
      · exact standardLower_le_corner_product outer_left.lower
          outer_left.upper (reciprocal outer_right).lower
          (reciprocal outer_right).upper inner_left.lower
          (reciprocal inner_right).upper inner_left_low inner_left_high
          inner_rec_upp_low inner_rec_upp_high
    · apply le_min
      · exact standardLower_le_corner_product outer_left.lower
          outer_left.upper (reciprocal outer_right).lower
          (reciprocal outer_right).upper inner_left.upper
          (reciprocal inner_right).lower inner_left_upp_low
          inner_left_upp_high inner_rec_low inner_rec_high
      · exact standardLower_le_corner_product outer_left.lower
          outer_left.upper (reciprocal outer_right).lower
          (reciprocal outer_right).upper inner_left.upper
          (reciprocal inner_right).upper inner_left_upp_low
          inner_left_upp_high inner_rec_upp_low inner_rec_upp_high
  · rw [krMul_upper_eq_standardUpper inner_left_proper inner_reciprocal_proper,
      krMul_upper_eq_standardUpper outer_left_proper outer_reciprocal_proper]
    apply max_le
    · apply max_le
      · exact corner_product_le_standardUpper outer_left.lower
          outer_left.upper (reciprocal outer_right).lower
          (reciprocal outer_right).upper inner_left.lower
          (reciprocal inner_right).lower inner_left_low inner_left_high
          inner_rec_low inner_rec_high
      · exact corner_product_le_standardUpper outer_left.lower
          outer_left.upper (reciprocal outer_right).lower
          (reciprocal outer_right).upper inner_left.lower
          (reciprocal inner_right).upper inner_left_low inner_left_high
          inner_rec_upp_low inner_rec_upp_high
    · apply max_le
      · exact corner_product_le_standardUpper outer_left.lower
          outer_left.upper (reciprocal outer_right).lower
          (reciprocal outer_right).upper inner_left.upper
          (reciprocal inner_right).lower inner_left_upp_low
          inner_left_upp_high inner_rec_low inner_rec_high
      · exact corner_product_le_standardUpper outer_left.lower
          outer_left.upper (reciprocal outer_right).lower
          (reciprocal outer_right).upper inner_left.upper
          (reciprocal inner_right).upper inner_left_upp_low
          inner_left_upp_high inner_rec_upp_low inner_rec_upp_high


end Interval

end IntvalpyKernel
