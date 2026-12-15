import kernel.AeCharacterization

/-!
Book theorem 3.5.1 (Baumann): the centered mean-value form is optimized at
the Baumann centers.
-/

namespace IntvalpyKernel

namespace BaumannCore

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.ToleranceFunctional (mid rad)

set_option maxHeartbeats 800000

/-- The lower-endpoint factor `min(D.lower (gamma + 1), D.upper (gamma - 1))`. -/
def alpha (D : Interval) (gamma : ℚ) : ℚ :=
  min (D.lower * (gamma + 1)) (D.upper * (gamma - 1))

/-- Baumann center parameter `cut(mid D / rad D, [-1, 1])`. -/
def baumannCenter (D : Interval) : ℚ :=
  max (-1) (min 1 (mid D / rad D))

lemma baumannCenter_mem (D : Interval) : -1 ≤ baumannCenter D ∧ baumannCenter D ≤ 1 := by
  constructor
  · exact le_max_left _ _
  · exact max_le (by norm_num) (min_le_left _ _)

/-- One-dimensional Baumann inequality for the lower endpoint: for a slope
`s` inside `D` and `gamma` in `[-1, 1]`,
`alpha D gamma + s (p - gamma) <= alpha D p` at the Baumann center `p`. -/
theorem alpha_slope_le {D : Interval} (hproper : D.IsProper) (hrad : 0 < rad D)
    {gamma s : ℚ} (hgamma : -1 ≤ gamma) (hgamma1 : gamma ≤ 1)
    (hmem : D.lower ≤ s ∧ s ≤ D.upper) :
    alpha D gamma + s * (baumannCenter D - gamma) ≤ alpha D (baumannCenter D) := by
  have hproper' : D.lower ≤ D.upper := hproper
  have hmid : mid D = (D.lower + D.upper) / 2 := rfl
  have hrad' : rad D = (D.upper - D.lower) / 2 := rfl
  set p := baumannCenter D with hp
  set g := mid D / rad D with hg
  have hpdef : p = max (-1) (min 1 g) := by
    rw [hp, hg]
    rfl
  have hdenominator : 0 < (D.upper - D.lower) / 2 := by linarith
  have hpmem : -1 ≤ p ∧ p ≤ 1 := baumannCenter_mem D
  rcases le_or_gt 1 g with h1 | h1
  · -- g >= 1, p = 1 and D.lower >= 0
    have hp1 : p = 1 := by
      rw [hpdef, min_eq_left h1]
      exact max_eq_right (by norm_num)
    have hDlo : 0 ≤ D.lower := by
      rw [hg, hmid, hrad'] at h1
      have h1' := (le_div_iff₀ hdenominator).mp h1
      linarith
    have halphap : alpha D p = 0 := by
      rw [hp1]
      unfold alpha
      rw [min_eq_right (by nlinarith : D.upper * (1 - 1) ≤ D.lower * (1 + 1))]
      ring
    rw [halphap]
    have hgamma_le : gamma ≤ 1 := hgamma1
    have hDup : 0 ≤ D.upper := le_trans hDlo hproper'
    have hbound : alpha D gamma ≤ D.upper * (gamma - 1) :=
      min_le_right _ _
    have hterm : s * (1 - gamma) ≤ D.upper * (1 - gamma) :=
      mul_le_mul_of_nonneg_right hmem.2 (by linarith)
    rw [hp1]
    nlinarith [hbound, hterm, hDup]
  · rcases le_or_gt g (-1) with h2 | h2
    · -- g <= -1, p = -1 and D.upper <= 0
      have hp1 : p = -1 := by
        rw [hpdef, min_eq_right (le_trans h2 (by norm_num : (-1 : ℚ) ≤ 1)),
          max_eq_left h2]
      have hDup : D.upper ≤ 0 := by
        rw [hg, hmid, hrad'] at h2
        have h2' := (div_le_iff₀ hdenominator).mp h2
        linarith
      have halphap : alpha D p = 0 := by
        rw [hp1]
        unfold alpha
        rw [min_eq_left (by nlinarith : D.lower * (-1 + 1) ≤ D.upper * (-1 - 1))]
        ring
      rw [halphap]
      have hbound : alpha D gamma ≤ D.lower * (gamma + 1) := min_le_left _ _
      have hterm : s * (-1 - gamma) ≤ D.lower * (-1 - gamma) :=
        mul_le_mul_of_nonpos_right hmem.1 (by linarith)
      rw [hp1]
      nlinarith [hbound, hterm]
    · -- interior: p = g
      have hp1 : p = g := by
        rw [hpdef, min_eq_right (le_of_lt h1), max_eq_right (le_of_lt h2)]
      have hDup : 0 < D.upper := by
        rw [hg, hmid, hrad'] at h2
        have h2' := (lt_div_iff₀ hdenominator).mp h2
        linarith
      have hDlo : D.lower < 0 := by
        rw [hg, hmid, hrad'] at h1
        have h1' := (div_lt_iff₀ hdenominator).mp h1
        linarith
      have hcross : D.lower * (g + 1) = D.upper * (g - 1) := by
        have hne : D.upper - D.lower ≠ 0 := by linarith
        rw [hg, hmid, hrad']
        field_simp
        ring
      have halphap : alpha D p = D.upper * (p - 1) := by
        rw [hp1]
        unfold alpha
        rw [min_eq_right (le_of_eq hcross.symm)]
      rcases le_total gamma p with hcase | hcase
      · have hbound : alpha D gamma ≤ D.upper * (gamma - 1) := min_le_right _ _
        have hterm : s * (p - gamma) ≤ D.upper * (p - gamma) :=
          mul_le_mul_of_nonneg_right hmem.2 (by linarith)
        rw [halphap]
        nlinarith [hbound, hterm]
      · have hbound : alpha D gamma ≤ D.lower * (gamma + 1) := min_le_left _ _
        have hterm : s * (p - gamma) ≤ D.lower * (p - gamma) :=
          mul_le_mul_of_nonpos_right hmem.1 (by linarith)
        rw [show alpha D p = D.lower * (p + 1) from by
          rw [hp1]
          unfold alpha
          rw [min_eq_left (le_of_eq hcross)]]
        nlinarith [hbound, hterm]

/-- Baumann center vector `(c*)_i = mid X_i - p_i rad X_i`. -/
def baumannCenterVector {n : Nat} (X : Fin n → Interval)
    (D : Fin n → Interval) : Fin n → ℚ :=
  fun i => mid (X i) - baumannCenter (D i) * rad (X i)

lemma baumannCenterVector_member {n : Nat} (X : Fin n → Interval)
    (D : Fin n → Interval) (hX : ∀ i, (X i).IsProper) :
    AeCharacterization.VectorMember X (baumannCenterVector X D) := by
  intro i
  have hmem := baumannCenter_mem (D i)
  have hproper := hX i
  have hlower := ToleranceFunctional.lower_eq_mid_sub_rad (X i)
  have hupper := ToleranceFunctional.upper_eq_mid_add_rad (X i)
  have hnonneg : 0 ≤ rad (X i) := by
    have hproper' : (X i).lower ≤ (X i).upper := hproper
    show 0 ≤ ((X i).upper - (X i).lower) / 2
    linarith
  constructor
  · show (X i).lower ≤ mid (X i) - baumannCenter (D i) * rad (X i)
    nlinarith [hmem.2, hnonneg]
  · show mid (X i) - baumannCenter (D i) * rad (X i) ≤ (X i).upper
    nlinarith [hmem.1, hnonneg]

/-- Theorem 3.5.1, first assertion: the lower endpoint of the centered
mean-value form is maximized at the Baumann center. -/
theorem centered_form_lower_max {n : Nat}
    (f : (Fin n → ℚ) → ℚ) (X : Fin n → Interval) (D : Fin n → Interval)
    (hX : ∀ i, (X i).IsProper) (hXrad : ∀ i, 0 < rad (X i))
    (hD : ∀ i, (D i).IsProper) (hDrad : ∀ i, 0 < rad (D i))
    (hslope : ∀ x y, AeCharacterization.VectorMember X x →
      AeCharacterization.VectorMember X y →
      ∃ slope : Fin n → ℚ,
        (∀ i, (D i).lower ≤ slope i ∧ slope i ≤ (D i).upper) ∧
        f x - f y = ∑ i, slope i * (x i - y i)) :
    ∀ c, AeCharacterization.VectorMember X c →
      f c + ∑ i, rad (X i) * alpha (D i) ((mid (X i) - c i) / rad (X i)) ≤
      f (baumannCenterVector X D) +
        ∑ i, rad (X i) * alpha (D i) (baumannCenter (D i)) := by
  intro c hc
  have hcstar := baumannCenterVector_member X D hX
  obtain ⟨slope, hmem, hdiff⟩ := hslope c (baumannCenterVector X D) hc hcstar
  have hdelta : ∀ i, c i - baumannCenterVector X D i =
      rad (X i) * (baumannCenter (D i) - (mid (X i) - c i) / rad (X i)) := by
    intro i
    have hne : rad (X i) ≠ 0 := ne_of_gt (hXrad i)
    show c i - (mid (X i) - baumannCenter (D i) * rad (X i)) =
      rad (X i) * (baumannCenter (D i) - (mid (X i) - c i) / rad (X i))
    field_simp
    ring
  have hgamma : ∀ i,
      -1 ≤ (mid (X i) - c i) / rad (X i) ∧
        (mid (X i) - c i) / rad (X i) ≤ 1 := by
    intro i
    have hmember := hc i
    have hproper := hX i
    have hlower := ToleranceFunctional.lower_eq_mid_sub_rad (X i)
    have hupper := ToleranceFunctional.upper_eq_mid_add_rad (X i)
    have hpositive := hXrad i
    constructor
    · rw [le_div_iff₀ hpositive]
      nlinarith [hmember.2]
    · rw [div_le_iff₀ hpositive]
      nlinarith [hmember.1]
  have hsum : ∑ i, slope i * (c i - baumannCenterVector X D i) =
      ∑ i, rad (X i) *
        (slope i * (baumannCenter (D i) - (mid (X i) - c i) / rad (X i))) := by
    apply Finset.sum_congr rfl
    intro i _
    rw [hdelta i]
    ring
  have hterm : ∀ i ∈ Finset.univ,
      slope i * (c i - baumannCenterVector X D i) +
          rad (X i) * alpha (D i) ((mid (X i) - c i) / rad (X i)) ≤
        rad (X i) * alpha (D i) (baumannCenter (D i)) := by
    intro i _
    have hcore := alpha_slope_le (hD i) (hDrad i) (hgamma i).1 (hgamma i).2 (hmem i)
    have hscaled := mul_le_mul_of_nonneg_left hcore (le_of_lt (hXrad i))
    rw [hdelta i]
    nlinarith [hscaled]
  have hfinal := Finset.sum_le_sum hterm
  have hsplit : ∑ i, (slope i * (c i - baumannCenterVector X D i) +
        rad (X i) * alpha (D i) ((mid (X i) - c i) / rad (X i))) =
      (∑ i, slope i * (c i - baumannCenterVector X D i)) +
        ∑ i, rad (X i) * alpha (D i) ((mid (X i) - c i) / rad (X i)) :=
    Finset.sum_add_distrib
  rw [hsplit, hsum] at hfinal
  linarith [hfinal, hdiff]


end BaumannCore

end IntvalpyKernel
