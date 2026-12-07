import kernel.KernelMathlib
import kernel.SinCosMonotoneRing

/-!
C3-strict slice 12: q-independent monotone ring for `Real.sin`/`Real.cos`.

Slice 5 proves the tight monotone ring on `1 ≤ |s| ≤ piHalfLo` with the
half-period bound `piHalfLo = twoPiLo / 4` hard-coded as a Lean
definition.  This slice generalizes it: the caller supplies an explicit
rational bound `p` with a checked hypothesis `p ≤ piHalfLo`, and the ring
is `1 ≤ |s| ≤ p`.  The Python checker recomputes `p ≤ twoPiLo / 4`
rationally against the fixed literal, so no new trusted constant is
introduced.  The proof derives `|s| ≤ piHalfLo` by transitivity and
reuses the accepted slice-5 enclosure.  No floating point, no `fenv`,
no libm and no compiled sine/cosine is claimed.
-/

namespace IntvalpyKernel

namespace Elementary

/-- q-independent tight monotone ring enclosure: on `1 ≤ |s| ≤ p` with
    a checked `p ≤ piHalfLo`, the sine/cosine brackets come from
    monotonicity and the rational witnesses at `1`. -/
theorem sin_cos_monotone_ring_q_enclosure
    (s : ℚ) (order : ℕ) (order_pos : 0 < order)
    (p : ℚ)
    (p_le : p ≤ piHalfLo)
    (sin1_lo sin1_hi cos1_lo cos1_hi : ℚ)
    (sin1_lower :
      (sin1_lo : ℝ) ≤
        (((∑ m ∈ Finset.range order,
            (-1 : ℚ) ^ m * |(1 : ℚ)| ^ (2 * m + 1) /
              ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
          - ((|(1 : ℚ)| ^ (2 * order + 1) /
              ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ))
    (sin1_upper :
      (((∑ m ∈ Finset.range order,
            (-1 : ℚ) ^ m * |(1 : ℚ)| ^ (2 * m + 1) /
              ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
          + ((|(1 : ℚ)| ^ (2 * order + 1) /
              ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ) ≤ (sin1_hi : ℝ))
    (cos1_lower :
      (cos1_lo : ℝ) ≤
        (((∑ m ∈ Finset.range order,
            (-1 : ℚ) ^ m * (1 : ℚ) ^ (2 * m) /
              ((2 * m).factorial : ℚ)) : ℚ) : ℝ)
          - (((1 : ℚ) ^ (2 * order) /
              ((2 * order).factorial : ℚ) : ℚ) : ℝ))
    (cos1_upper :
      (((∑ m ∈ Finset.range order,
            (-1 : ℚ) ^ m * (1 : ℚ) ^ (2 * m) /
              ((2 * m).factorial : ℚ)) : ℚ) : ℝ)
          + (((1 : ℚ) ^ (2 * order) /
              ((2 * order).factorial : ℚ) : ℚ) : ℝ) ≤ (cos1_hi : ℝ))
    (s_ring : 1 ≤ |s|)
    (s_hi : |s| ≤ p) :
    (if (0 : ℚ) ≤ s then (sin1_lo : ℝ) else -1) ≤ Real.sin (s : ℝ) ∧
      Real.sin (s : ℝ) ≤ (if (0 : ℚ) ≤ s then 1 else -(sin1_lo : ℝ)) ∧
      (0 : ℝ) ≤ Real.cos (s : ℝ) ∧
      Real.cos (s : ℝ) ≤ (cos1_hi : ℝ) := by
  have s_hi' : |s| ≤ piHalfLo := le_trans s_hi p_le
  exact sin_cos_monotone_ring_enclosure s order order_pos
    sin1_lo sin1_hi cos1_lo cos1_hi
    sin1_lower sin1_upper cos1_lower cos1_upper
    s_ring s_hi'

end Elementary

end IntvalpyKernel
