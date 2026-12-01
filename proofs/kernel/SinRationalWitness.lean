import kernel.KernelMathlib

/-!
WP-4 scoped slice: a rational witness for the real sine on the unit ball
`|argument| ≤ 1`. Mathlib's `Real.sin_eq_tsum` and
`alternating_series_error_bound` enclose `Real.sin |argument|` between rational
endpoints; `Real.sin_neg` flips that bracket for negative arguments. This
theorem does not claim periodic or `pi` reduction, a dyadic exponent, a
parity-aware endpoint, a compiled sine, IEEE-754 rounding, `fenv`, libm
conformance or a general-purpose sine operator.
-/

namespace IntvalpyKernel

namespace Elementary

/-- An exact rational sign-oriented alternating-tail bracket encloses the real sine. -/
theorem sin_rational_witness_enclosure
    (argument : ℚ) (order : ℕ) (order_pos : 0 < order)
    (abs_argument : |argument| ≤ 1)
    (lo hi : ℚ)
    (lower_witness :
      (lo : ℝ) ≤
        if 0 ≤ argument then
          (((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * |argument| ^ (2 * m + 1) /
                ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
            - ((|argument| ^ (2 * order + 1) /
                ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ)
        else
          -((((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * |argument| ^ (2 * m + 1) /
                ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
            + ((|argument| ^ (2 * order + 1) /
                ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ)))
    (upper_witness :
      (if 0 ≤ argument then
          (((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * |argument| ^ (2 * m + 1) /
                ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
            + ((|argument| ^ (2 * order + 1) /
                ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ)
        else
          -((((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * |argument| ^ (2 * m + 1) /
                ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
            - ((|argument| ^ (2 * order + 1) /
                ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ))) ≤ (hi : ℝ)) :
    (lo : ℝ) ≤ Real.sin (argument : ℝ) ∧
      Real.sin (argument : ℝ) ≤ (hi : ℝ) := by
  have order_pos_used : 0 < order := order_pos
  let m : ℚ := |argument|
  let S_q : ℚ := ∑ i ∈ Finset.range order,
    (-1 : ℚ) ^ i * m ^ (2 * i + 1) / ((2 * i + 1).factorial : ℚ)
  let R_q : ℚ := m ^ (2 * order + 1) / ((2 * order + 1).factorial : ℚ)
  have hm0 : 0 ≤ m := by
    dsimp [m]
    exact abs_nonneg _
  have hm1 : m ≤ 1 := by
    dsimp [m]
    exact abs_argument
  let x : ℝ := m
  have hx0 : 0 ≤ x := by
    change (0 : ℝ) ≤ (m : ℝ)
    exact_mod_cast hm0
  have hx1 : x ≤ 1 := by
    change (m : ℝ) ≤ 1
    exact_mod_cast hm1
  let f : ℕ → ℝ := fun n => x ^ (2 * n + 1) / ((2 * n + 1).factorial : ℝ)
  have hfa : Antitone f := by
    intro a b hab
    have hp : x ^ (2 * b + 1) ≤ x ^ (2 * a + 1) := by
      exact pow_le_pow_of_le_one hx0 hx1 (by nlinarith)
    have hf_nat : (2 * a + 1).factorial ≤ (2 * b + 1).factorial := by
      exact Nat.factorial_le (by nlinarith)
    have hf_cast : ((2 * a + 1).factorial : ℝ) ≤ ((2 * b + 1).factorial : ℝ) := by
      exact_mod_cast hf_nat
    have hf_pos_a : (0 : ℝ) < ((2 * a + 1).factorial : ℝ) := by positivity
    calc
      f b = x ^ (2 * b + 1) / ((2 * b + 1).factorial : ℝ) := rfl
      _ ≤ x ^ (2 * a + 1) / ((2 * b + 1).factorial : ℝ) := by gcongr
      _ ≤ x ^ (2 * a + 1) / ((2 * a + 1).factorial : ℝ) := by
        exact div_le_div_of_nonneg_left (by positivity) hf_pos_a hf_cast
      _ = f a := rfl
  have hfs : Summable f := by
    have h := Real.summable_pow_div_factorial x
    have hinj : Function.Injective (fun n : ℕ => 2 * n + 1) := by
      intro a b hab
      change 2 * a + 1 = 2 * b + 1 at hab
      omega
    have hcomp := h.comp_injective hinj
    simpa [f, Function.comp_def] using hcomp
  have htsum : (∑' n : ℕ, (-1 : ℝ) ^ n * f n) = Real.sin x := by
    rw [Real.sin_eq_tsum]
    apply tsum_congr
    intro n
    simp [f, mul_div_assoc]
  have hbound := alternating_series_error_bound f hfa hfs order
  rw [htsum] at hbound
  simp [f] at hbound
  have sum_cast :
      ((S_q : ℚ) : ℝ) =
        ∑ i ∈ Finset.range order,
          (-1 : ℝ) ^ i * (x ^ (2 * i + 1) / ((2 * i + 1).factorial : ℝ)) := by
    dsimp [S_q, x, m]
    norm_num
    apply Finset.sum_congr rfl
    intro i hi
    ring
  have rem_cast :
      ((R_q : ℚ) : ℝ) = x ^ (2 * order + 1) / ((2 * order + 1).factorial : ℝ) := by
    dsimp [R_q, x, m]
    norm_num
  rw [← sum_cast] at hbound
  rw [← rem_cast] at hbound
  have hdiff := abs_sub_le_iff.1 hbound
  have hlow_sin : ((S_q : ℚ) : ℝ) - ((R_q : ℚ) : ℝ) ≤ Real.sin x := by
    linarith
  have hhigh_sin : Real.sin x ≤ ((S_q : ℚ) : ℝ) + ((R_q : ℚ) : ℝ) := by
    linarith
  by_cases harg : 0 ≤ argument
  · have hm_eq : m = argument := by
      dsimp [m]
      exact abs_of_nonneg harg
    have hx_eq : x = (argument : ℝ) := by
      rw [show x = (m : ℝ) by rfl, hm_eq]
    rw [ite_eq_left harg] at lower_witness upper_witness
    change (lo : ℝ) ≤ ((S_q : ℚ) : ℝ) - ((R_q : ℚ) : ℝ) at lower_witness
    change ((S_q : ℚ) : ℝ) + ((R_q : ℚ) : ℝ) ≤ (hi : ℝ) at upper_witness
    constructor
    · have hlow : ((S_q : ℚ) : ℝ) - ((R_q : ℚ) : ℝ) ≤ Real.sin (argument : ℝ) := by
        simpa [hx_eq] using hlow_sin
      exact lower_witness.trans hlow
    · have hhigh : Real.sin (argument : ℝ) ≤ ((S_q : ℚ) : ℝ) + ((R_q : ℚ) : ℝ) := by
        simpa [hx_eq] using hhigh_sin
      exact hhigh.trans upper_witness
  · have harg_lt : argument < 0 := lt_of_not_ge harg
    have hm_eq : m = -argument := by
      dsimp [m]
      exact abs_of_neg harg_lt
    have hx_eq : (argument : ℝ) = -x := by
      rw [show x = (m : ℝ) by rfl, hm_eq]
      norm_num
    rw [ite_eq_right harg] at lower_witness upper_witness
    change (lo : ℝ) ≤ -(((S_q : ℚ) : ℝ) + ((R_q : ℚ) : ℝ)) at lower_witness
    change -(((S_q : ℚ) : ℝ) - ((R_q : ℚ) : ℝ)) ≤ (hi : ℝ) at upper_witness
    constructor
    · have hlow : -(((S_q : ℚ) : ℝ) + ((R_q : ℚ) : ℝ)) ≤ Real.sin (argument : ℝ) := by
        rw [hx_eq, Real.sin_neg]
        linarith
      exact lower_witness.trans hlow
    · have hhigh : Real.sin (argument : ℝ) ≤ -(((S_q : ℚ) : ℝ) - ((R_q : ℚ) : ℝ)) := by
        rw [hx_eq, Real.sin_neg]
        linarith
      exact hhigh.trans upper_witness

end Elementary
end IntvalpyKernel
