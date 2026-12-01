import kernel.KernelMathlib

/-!
WP-4 scoped slice: a rational witness for the real logarithm on `[1, 2]`.
Mathlib's `Real.log_eq_two_mul_artanh` and its artanh tail bounds enclose
`Real.log` between rational endpoints supplied as witnesses. The slice uses
the ready-made Mathlib remainder and does not include dyadic argument
reduction, a `log 2` recombination, a compiled logarithm, IEEE-754 rounding,
`fenv`, libm conformance or a general-purpose log operator.
-/

namespace IntvalpyKernel

namespace Elementary

/-- An exact rational artanh bracket encloses the real logarithm on `[1, 2]`. -/
theorem log_artanh_tail_rational_witness_enclosure
    (argument : ℚ) (order : ℕ) (order_pos : 0 < order)
    (argument_ge_one : 1 ≤ argument) (argument_le_two : argument ≤ 2)
    (lo hi : ℚ)
    (lower_witness :
      (lo : ℝ) ≤
        2 * ∑ i ∈ Finset.range order,
          ((((argument - 1) / (argument + 1) : ℚ) : ℝ) ^ (2 * i + 1)) /
            (2 * i + 1 : ℝ))
    (upper_witness :
      2 * (∑ i ∈ Finset.range order,
          ((((argument - 1) / (argument + 1) : ℚ) : ℝ) ^ (2 * i + 1)) /
            (2 * i + 1 : ℝ)) +
        2 * ((((argument - 1) / (argument + 1) : ℚ) : ℝ) ^ (2 * order + 1)) /
          (1 - (((argument - 1) / (argument + 1) : ℚ) : ℝ) ^ 2) ≤ (hi : ℝ)) :
    (lo : ℝ) ≤ Real.log (argument : ℝ) ∧
      Real.log (argument : ℝ) ≤ (hi : ℝ) := by
  have order_pos_used : 0 < order := order_pos
  have argument_le_two_used : argument ≤ 2 := argument_le_two
  let zq : ℚ := (argument - 1) / (argument + 1)
  have argument_pos_rat : 0 < argument := lt_of_lt_of_le zero_lt_one argument_ge_one
  have denom_pos_rat : 0 < argument + 1 := by linarith
  have zq_nonneg : 0 ≤ zq := by
    dsimp [zq]
    positivity
  have zq_lt_one : zq < 1 := by
    dsimp [zq]
    rw [div_lt_iff₀ denom_pos_rat]
    linarith
  have z_cast : (zq : ℝ) = (((argument - 1) / (argument + 1) : ℚ) : ℝ) := rfl
  have z_nonneg : 0 ≤ (zq : ℝ) := by exact_mod_cast zq_nonneg
  have z_lt_one : (zq : ℝ) < 1 := by exact_mod_cast zq_lt_one
  have hlog : Real.log (argument : ℝ) = 2 * Real.artanh (zq : ℝ) := by
    rw [z_cast]
    rw [show (((argument - 1) / (argument + 1) : ℚ) : ℝ) =
        ((argument : ℝ) - 1) / ((argument : ℝ) + 1) by norm_num]
    exact Real.log_eq_two_mul_artanh (by exact_mod_cast le_of_lt argument_pos_rat)
  have lower_artanh := Real.sum_range_le_artanh z_nonneg z_lt_one order
  have upper_artanh := Real.artanh_le_sum_range_add z_nonneg z_lt_one order
  have lower_bound :
      2 * ∑ i ∈ Finset.range order,
          (zq : ℝ) ^ (2 * i + 1) / (2 * i + 1 : ℝ) ≤
        Real.log (argument : ℝ) := by
    rw [hlog]
    have scaled := mul_le_mul_of_nonneg_left lower_artanh (by norm_num : (0 : ℝ) ≤ 2)
    nlinarith [scaled]
  have upper_bound :
      Real.log (argument : ℝ) ≤
        2 * (∑ i ∈ Finset.range order,
          (zq : ℝ) ^ (2 * i + 1) / (2 * i + 1 : ℝ)) +
        2 * (zq : ℝ) ^ (2 * order + 1) / (1 - (zq : ℝ) ^ 2) := by
    rw [hlog]
    have scaled := mul_le_mul_of_nonneg_left upper_artanh (by norm_num : (0 : ℝ) ≤ 2)
    have scaled' :
        2 * Real.artanh (zq : ℝ) ≤
          2 * (∑ i ∈ Finset.range order,
            (zq : ℝ) ^ (2 * i + 1) / (2 * i + 1 : ℝ)) +
          2 * (zq : ℝ) ^ (2 * order + 1) / (1 - (zq : ℝ) ^ 2) := by
      calc
        2 * Real.artanh (zq : ℝ) ≤
            2 * ((∑ i ∈ Finset.range order,
              (zq : ℝ) ^ (2 * i + 1) / (2 * i + 1 : ℝ)) +
              (zq : ℝ) ^ (2 * order + 1) / (1 - (zq : ℝ) ^ 2)) := scaled
        _ = 2 * (∑ i ∈ Finset.range order,
              (zq : ℝ) ^ (2 * i + 1) / (2 * i + 1 : ℝ)) +
              2 * (zq : ℝ) ^ (2 * order + 1) / (1 - (zq : ℝ) ^ 2) := by ring
    exact scaled'
  constructor
  · rw [← z_cast] at lower_witness
    exact lower_witness.trans lower_bound
  · rw [← z_cast] at upper_witness
    exact upper_bound.trans upper_witness

end Elementary
end IntvalpyKernel
