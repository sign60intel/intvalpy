import kernel.KernelMathlib

/-!
WP-4 scoped slice: a rational witness for the real exponential on the unit
ball. Mathlib's `Real.exp_bound` bounds the Taylor partial sum by a remainder
whose denominator is explicit. The theorem below uses that bound to enclose
`Real.exp` between rational endpoints supplied as witnesses. It does not claim
a compiled exponential, arbitrary argument reduction, dyadic generation,
IEEE-754 rounding, `fenv`, libm conformance or a general-purpose `exp`
operator.
-/

namespace IntvalpyKernel

namespace Elementary

/-- An exact rational Taylor/remainder bracket encloses the real exponential. -/
theorem exp_rational_witness_enclosure
    (argument : ℚ) (order : ℕ) (order_pos : 0 < order)
    (abs_argument : |argument| ≤ 1)
    (lo hi : ℚ)
    (lower_witness :
      (lo : ℝ) ≤
        (((∑ m ∈ Finset.range order,
            argument ^ m / (m.factorial : ℚ)) : ℚ) : ℝ)
          - |(argument : ℝ)| ^ order *
              (order.succ / (order.factorial * order) : ℝ))
    (upper_witness :
      (((∑ m ∈ Finset.range order,
          argument ^ m / (m.factorial : ℚ)) : ℚ) : ℝ)
          + |(argument : ℝ)| ^ order *
              (order.succ / (order.factorial * order) : ℝ) ≤ (hi : ℝ)) :
    (lo : ℝ) ≤ Real.exp (argument : ℝ) ∧
      Real.exp (argument : ℝ) ≤ (hi : ℝ) := by
  have abs_real : |(argument : ℝ)| ≤ 1 := by
    exact_mod_cast abs_argument
  have sum_cast :
      (((∑ m ∈ Finset.range order, argument ^ m / (m.factorial : ℚ)) : ℚ) : ℝ)
        = ∑ m ∈ Finset.range order,
            (argument : ℝ) ^ m / (m.factorial : ℝ) := by
    norm_num
  have bound := Real.exp_bound abs_real order_pos
  rw [← sum_cast] at bound
  have lower_bound := (abs_sub_le_iff.1 bound).1
  have upper_bound := (abs_sub_le_iff.1 bound).2
  constructor
  · have : (((∑ m ∈ Finset.range order, argument ^ m / (m.factorial : ℚ)) : ℚ) : ℝ)
          - |(argument : ℝ)| ^ order *
              (order.succ / (order.factorial * order) : ℝ)
          ≤ Real.exp (argument : ℝ) := by
      linarith
    exact lower_witness.trans this
  · have : Real.exp (argument : ℝ) ≤
        (((∑ m ∈ Finset.range order, argument ^ m / (m.factorial : ℚ)) : ℚ) : ℝ)
          + |(argument : ℝ)| ^ order *
              (order.succ / (order.factorial * order) : ℝ) := by
      linarith
    exact this.trans upper_witness

end Elementary
end IntvalpyKernel
