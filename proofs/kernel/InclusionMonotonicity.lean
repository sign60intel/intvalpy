import kernel.Basic
import kernel.KRMultiplication

/-!
Stage 1 theorem: multiplication by inclusion is isotone on proper finite
intervals. The statement is machine-checked for rational endpoints only; it
does not cover floating-point evaluation or the compiled Cython kernel.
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

end Interval

end IntvalpyKernel
