import kernel.KernelMathlib

/-!
WP-4 scoped slice: a rational witness for the real cosine on `[0, 1]`.
Mathlib's `Real.cos_eq_tsum` and `alternating_series_error_bound` enclose
`Real.cos` between rational endpoints supplied as witnesses. The theorem uses
Mathlib's symmetric alternating-tail remainder and does not claim negative or
periodic argument reduction, a parity-aware endpoint, a compiled cosine,
IEEE-754 rounding, `fenv`, libm conformance or a general-purpose cosine
operator.
-/

namespace IntvalpyKernel

namespace Elementary

/-- An exact rational alternating-tail bracket encloses the real cosine. -/
theorem cos_rational_witness_enclosure
    (argument : ℚ) (order : ℕ) (order_pos : 0 < order)
    (argument_nonneg : 0 ≤ argument) (argument_le_one : argument ≤ 1)
    (lo hi : ℚ)
    (lower_witness :
      (lo : ℝ) ≤
        (((∑ m ∈ Finset.range order,
            (-1 : ℚ) ^ m * argument ^ (2 * m) / ((2 * m).factorial : ℚ)) : ℚ) : ℝ)
          - ((argument ^ (2 * order) / ((2 * order).factorial : ℚ) : ℚ) : ℝ))
    (upper_witness :
      (((∑ m ∈ Finset.range order,
          (-1 : ℚ) ^ m * argument ^ (2 * m) / ((2 * m).factorial : ℚ)) : ℚ) : ℝ)
        + ((argument ^ (2 * order) / ((2 * order).factorial : ℚ) : ℚ) : ℝ) ≤ (hi : ℝ)) :
    (lo : ℝ) ≤ Real.cos (argument : ℝ) ∧
      Real.cos (argument : ℝ) ≤ (hi : ℝ) := by
  have order_pos_used : 0 < order := order_pos
  let x : ℝ := argument
  have hx0 : 0 ≤ x := by
    change (0 : ℝ) ≤ (argument : ℝ)
    exact_mod_cast argument_nonneg
  have hx1 : x ≤ 1 := by
    change (argument : ℝ) ≤ 1
    exact_mod_cast argument_le_one
  let f : ℕ → ℝ := fun n => x ^ (2 * n) / ((2 * n).factorial : ℝ)
  have hfa : Antitone f := by
    intro m n hmn
    have hp : x ^ (2 * n) ≤ x ^ (2 * m) := by
      exact pow_le_pow_of_le_one hx0 hx1 (by nlinarith)
    have hf_nat : (2 * m).factorial ≤ (2 * n).factorial := by
      exact Nat.factorial_le (by nlinarith)
    have hf_cast : ((2 * m).factorial : ℝ) ≤ ((2 * n).factorial : ℝ) := by
      exact_mod_cast hf_nat
    have hf_pos_m : (0 : ℝ) < ((2 * m).factorial : ℝ) := by positivity
    calc
      f n = x ^ (2 * n) / ((2 * n).factorial : ℝ) := rfl
      _ ≤ x ^ (2 * m) / ((2 * n).factorial : ℝ) := by gcongr
      _ ≤ x ^ (2 * m) / ((2 * m).factorial : ℝ) := by
        exact div_le_div_of_nonneg_left (by positivity) hf_pos_m hf_cast
      _ = f m := rfl
  have hfs : Summable f := by
    have h := Real.summable_pow_div_factorial x
    have hcomp := h.comp_injective (mul_right_injective₀ (two_ne_zero' ℕ))
    simpa [f, Function.comp_def] using hcomp
  have htsum : (∑' n : ℕ, (-1 : ℝ) ^ n * f n) = Real.cos x := by
    rw [Real.cos_eq_tsum]
    apply tsum_congr
    intro n
    simp [f, mul_div_assoc]
  have hbound := alternating_series_error_bound f hfa hfs order
  rw [htsum] at hbound
  simp [f] at hbound
  have sum_cast :
      (((∑ m ∈ Finset.range order,
          (-1 : ℚ) ^ m * argument ^ (2 * m) / ((2 * m).factorial : ℚ)) : ℚ) : ℝ)
        = ∑ m ∈ Finset.range order,
            (-1 : ℝ) ^ m * (x ^ (2 * m) / ((2 * m).factorial : ℝ)) := by
    norm_num [x]
    apply Finset.sum_congr rfl
    intro m hm
    ring
  have rem_cast :
      ((argument ^ (2 * order) / ((2 * order).factorial : ℚ) : ℚ) : ℝ)
        = x ^ (2 * order) / ((2 * order).factorial : ℝ) := by
    norm_num [x]
  rw [← sum_cast] at hbound
  rw [← rem_cast] at hbound
  have hdiff := abs_sub_le_iff.1 hbound
  constructor
  · have hlow :
        (((∑ m ∈ Finset.range order,
            (-1 : ℚ) ^ m * argument ^ (2 * m) / ((2 * m).factorial : ℚ)) : ℚ) : ℝ)
          - ((argument ^ (2 * order) / ((2 * order).factorial : ℚ) : ℚ) : ℝ)
          ≤ Real.cos (argument : ℝ) := by
      dsimp [x] at hdiff
      linarith
    exact lower_witness.trans hlow
  · have hhigh :
        Real.cos (argument : ℝ) ≤
          (((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * argument ^ (2 * m) / ((2 * m).factorial : ℚ)) : ℚ) : ℝ)
            + ((argument ^ (2 * order) / ((2 * order).factorial : ℚ) : ℚ) : ℝ) := by
      dsimp [x] at hdiff
      linarith
    exact hhigh.trans upper_witness

end Elementary
end IntvalpyKernel
