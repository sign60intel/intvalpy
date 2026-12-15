import kernel.AeCharacterization
import kernel.CenteredFormCore

/-!
Book theorem 3.5.1 (Baumann): the centered mean-value form is optimized at
the Baumann centers.
-/

namespace IntvalpyKernel

namespace BaumannCore

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalNormCore (mag)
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


/-- A product's radius is at least the magnitude of the first factor times
the radius of the second. -/
lemma rad_irMul_ge_mag_mul_rad {A B : Interval} (hA : A.IsProper)
    (hB : B.IsProper) :
    mag A * rad B ≤ rad (irMul A B) := by
  have ha := BranchAndBoundBounds.magEndpoint_member A hA
  have h1 : (irMul A B).lower ≤
      BranchAndBoundBounds.magEndpoint A * B.lower :=
    CenteredFormCore.standardLower_le_mul ha ⟨le_rfl, hB⟩
  have h2 : BranchAndBoundBounds.magEndpoint A * B.upper ≤
      (irMul A B).upper :=
    CenteredFormCore.mul_le_standardUpper ha ⟨hB, le_rfl⟩
  have h3 : (irMul A B).lower ≤
      BranchAndBoundBounds.magEndpoint A * B.upper :=
    CenteredFormCore.standardLower_le_mul ha ⟨hB, le_rfl⟩
  have h4 : BranchAndBoundBounds.magEndpoint A * B.lower ≤
      (irMul A B).upper :=
    CenteredFormCore.mul_le_standardUpper ha ⟨le_rfl, hB⟩
  have habs : |BranchAndBoundBounds.magEndpoint A| = mag A :=
    BranchAndBoundBounds.abs_magEndpoint A hA
  have hdiff :
      |BranchAndBoundBounds.magEndpoint A * (B.upper - B.lower)| ≤
      (irMul A B).upper - (irMul A B).lower := by
    rw [abs_le]
    constructor <;> linarith
  have hnonneg : 0 ≤ B.upper - B.lower := by
    have hproper : B.lower ≤ B.upper := hB
    linarith
  have hvalue :
      |BranchAndBoundBounds.magEndpoint A * (B.upper - B.lower)| =
      mag A * (B.upper - B.lower) := by
    rw [abs_mul, habs, abs_of_nonneg hnonneg]
  rw [hvalue] at hdiff
  show mag A * ((B.upper - B.lower) / 2) ≤
    ((irMul A B).upper - (irMul A B).lower) / 2
  linarith

lemma min_self_mul_symmetric (value r : ℚ) (hr : 0 ≤ r) :
    min (value * -r) (value * r) = -(|value| * r) := by
  rcases le_total 0 value with h | h
  · rw [abs_of_nonneg h, min_eq_left (by nlinarith)]
    ring
  · rw [abs_of_nonpos h, min_eq_right (by nlinarith)]
    ring

lemma max_self_mul_symmetric (value r : ℚ) (hr : 0 ≤ r) :
    max (value * -r) (value * r) = |value| * r := by
  rcases le_total 0 value with h | h
  · rw [abs_of_nonneg h, max_eq_right (by nlinarith)]
  · rw [abs_of_nonpos h, max_eq_left (by nlinarith)]
    ring

/-- The radius at the midpoint is the magnitude of the enclosure times the
box radius. -/
lemma rad_irMul_symmetric (A : Interval) {r : ℚ} (hr : 0 ≤ r) :
    rad (irMul A ⟨-r, r⟩) = mag A * r := by
  have hlower : (irMul A ⟨-r, r⟩).lower = -(mag A * r) := by
    show Interval.standardLower A ⟨-r, r⟩ = -(mag A * r)
    unfold Interval.standardLower mag
    rw [min_self_mul_symmetric A.lower r hr,
      min_self_mul_symmetric A.upper r hr,
      min_neg_neg]
    congr 1
    rw [max_mul_of_nonneg _ _ hr]
  have hupper : (irMul A ⟨-r, r⟩).upper = mag A * r := by
    show Interval.standardUpper A ⟨-r, r⟩ = mag A * r
    unfold Interval.standardUpper mag
    rw [max_self_mul_symmetric A.lower r hr,
      max_self_mul_symmetric A.upper r hr,
      max_mul_of_nonneg _ _ hr]
  show ((irMul A ⟨-r, r⟩).upper - (irMul A ⟨-r, r⟩).lower) / 2 = mag A * r
  rw [hlower, hupper]
  ring

/-- Theorem 3.5.1, second assertion: the radius of the centered mean-value
form is minimized at the midpoint. -/
theorem centered_form_radius_min {n : Nat}
    (X : Fin n → Interval) (D : Fin n → Interval) (c : Fin n → ℚ)
    (hX : ∀ i, (X i).IsProper) (hD : ∀ i, (D i).IsProper) :
    (∑ i, (irMul (D i) ⟨(X i).lower - mid (X i), (X i).upper - mid (X i)⟩).upper -
        ∑ i, (irMul (D i) ⟨(X i).lower - mid (X i), (X i).upper - mid (X i)⟩).lower) / 2
      ≤
    (∑ i, (irMul (D i) ⟨(X i).lower - c i, (X i).upper - c i⟩).upper -
        ∑ i, (irMul (D i) ⟨(X i).lower - c i, (X i).upper - c i⟩).lower) / 2 := by
  have hsum : ∀ (d : Fin n → ℚ),
      (∑ i, (irMul (D i) ⟨(X i).lower - d i, (X i).upper - d i⟩).upper -
        ∑ i, (irMul (D i) ⟨(X i).lower - d i, (X i).upper - d i⟩).lower) / 2 =
      ∑ i, rad (irMul (D i) ⟨(X i).lower - d i, (X i).upper - d i⟩) := by
    intro d
    rw [← Finset.sum_sub_distrib, Finset.sum_div]
    rfl
  have hshift : ∀ (d : Fin n → ℚ) (i : Fin n),
      rad ⟨(X i).lower - d i, (X i).upper - d i⟩ = rad (X i) := by
    intro d i
    show ((X i).upper - d i - ((X i).lower - d i)) / 2 =
      ((X i).upper - (X i).lower) / 2
    ring
  have hproper : ∀ (d : Fin n → ℚ) (i : Fin n),
      (⟨(X i).lower - d i, (X i).upper - d i⟩ : Interval).IsProper := by
    intro d i
    have hproper : (X i).lower ≤ (X i).upper := hX i
    show (X i).lower - d i ≤ (X i).upper - d i
    linarith
  have hstep : ∀ (d : Fin n → ℚ) (i : Fin n),
      mag (D i) * rad (X i) ≤
        rad (irMul (D i) ⟨(X i).lower - d i, (X i).upper - d i⟩) := by
    intro d i
    have h := rad_irMul_ge_mag_mul_rad (hD i) (hproper d i)
    rwa [hshift d i] at h
  have hmid :
      ∑ i, rad (irMul (D i) ⟨(X i).lower - mid (X i),
          (X i).upper - mid (X i)⟩) =
      ∑ i, mag (D i) * rad (X i) := by
    apply Finset.sum_congr rfl
    intro i _
    have hsymmetric :
        (⟨(X i).lower - mid (X i), (X i).upper - mid (X i)⟩ : Interval) =
        ⟨-rad (X i), rad (X i)⟩ := by
      apply Interval.ext
      · show (X i).lower - mid (X i) = -rad (X i)
        rw [mid, rad]
        ring
      · show (X i).upper - mid (X i) = rad (X i)
        rw [mid, rad]
        ring
    have hnonneg : 0 ≤ rad (X i) := by
      have hproper : (X i).lower ≤ (X i).upper := hX i
      show 0 ≤ ((X i).upper - (X i).lower) / 2
      linarith
    rw [hsymmetric]
    exact rad_irMul_symmetric (D i) hnonneg
  rw [hsum (fun i => mid (X i)), hsum c, hmid]
  exact Finset.sum_le_sum (fun i _ => hstep c i)

/-- The upper-endpoint factor
`max(D.lower (gamma - 1), D.upper (gamma + 1))`. -/
def upperAlpha (D : Interval) (gamma : ℚ) : ℚ :=
  max (D.lower * (gamma - 1)) (D.upper * (gamma + 1))

/-- Upper Baumann parameter `cut(-mid D / rad D) = -cut(mid D / rad D)`. -/
def baumannUpperCenter (D : Interval) : ℚ :=
  max (-1) (min 1 (-(mid D) / rad D))

lemma cut_neg (g : ℚ) :
    max (-1) (min 1 (-g)) = -max (-1) (min 1 g) := by
  rcases le_total g 1 with h1 | h1
  · rcases le_total (-1) g with h2 | h2
    · have hg : -g ≤ 1 := by linarith
      have hg' : -1 ≤ -g := by linarith
      rw [min_eq_right h1, max_eq_right h2, min_eq_right hg, max_eq_right hg']
    · have hg : 1 ≤ -g := by linarith
      have hle : g ≤ -1 := by linarith
      rw [min_eq_right h1, max_eq_left hle, min_eq_left hg,
        max_eq_right (by norm_num : (-1 : ℚ) ≤ 1)]
      norm_num
  · have hg : -g ≤ 1 := by linarith
    have hg' : -g ≤ -1 := by linarith
    rw [min_eq_left h1, max_eq_right (by norm_num : (-1 : ℚ) ≤ 1),
      min_eq_right hg, max_eq_left hg']

lemma baumannUpperCenter_eq_neg (D : Interval) :
    baumannUpperCenter D = -baumannCenter D := by
  unfold baumannUpperCenter baumannCenter
  have hdiv : -(mid D) / rad D = -(mid D / rad D) := by ring
  rw [hdiv, cut_neg]

/-- The lower-endpoint factor at `gamma` is the negated upper-endpoint factor
at `-gamma`. -/
lemma alpha_eq_neg_upperAlpha (D : Interval) (gamma : ℚ) :
    alpha D gamma = -upperAlpha D (-gamma) := by
  unfold alpha upperAlpha
  have h1 : D.lower * (gamma + 1) = -(D.lower * (-gamma - 1)) := by ring
  have h2 : D.upper * (gamma - 1) = -(D.upper * (-gamma + 1)) := by ring
  rw [h1, h2, min_neg_neg]

/-- Reflected Baumann center vector `(c**)_i = mid X_i + p_i rad X_i`. -/
def baumannUpperVector {n : Nat} (X : Fin n → Interval)
    (D : Fin n → Interval) : Fin n → ℚ :=
  fun i => mid (X i) + baumannCenter (D i) * rad (X i)

lemma baumannUpperVector_member {n : Nat} (X : Fin n → Interval)
    (D : Fin n → Interval) (hX : ∀ i, (X i).IsProper) :
    AeCharacterization.VectorMember X (baumannUpperVector X D) := by
  intro i
  have hmem := baumannCenter_mem (D i)
  have hproper : (X i).lower ≤ (X i).upper := hX i
  have hlower := ToleranceFunctional.lower_eq_mid_sub_rad (X i)
  have hupper := ToleranceFunctional.upper_eq_mid_add_rad (X i)
  have hnonneg : 0 ≤ rad (X i) := by
    show 0 ≤ ((X i).upper - (X i).lower) / 2
    linarith
  constructor
  · show (X i).lower ≤ mid (X i) + baumannCenter (D i) * rad (X i)
    nlinarith [hmem.1, hnonneg]
  · show mid (X i) + baumannCenter (D i) * rad (X i) ≤ (X i).upper
    nlinarith [hmem.2, hnonneg]

/-- Theorem 3.5.1, third assertion: the upper endpoint of the centered
mean-value form is minimized at the reflected Baumann center. -/
theorem centered_form_upper_min {n : Nat}
    (f : (Fin n → ℚ) → ℚ) (X : Fin n → Interval) (D : Fin n → Interval)
    (hX : ∀ i, (X i).IsProper) (hXrad : ∀ i, 0 < rad (X i))
    (hD : ∀ i, (D i).IsProper) (hDrad : ∀ i, 0 < rad (D i))
    (hslope : ∀ x y, AeCharacterization.VectorMember X x →
      AeCharacterization.VectorMember X y →
      ∃ slope : Fin n → ℚ,
        (∀ i, (D i).lower ≤ slope i ∧ slope i ≤ (D i).upper) ∧
        f x - f y = ∑ i, slope i * (x i - y i)) :
    ∀ c, AeCharacterization.VectorMember X c →
      f (baumannUpperVector X D) +
          ∑ i, rad (X i) * upperAlpha (D i) (baumannUpperCenter (D i)) ≤
      f c + ∑ i, rad (X i) * upperAlpha (D i) ((mid (X i) - c i) / rad (X i)) := by
  have hreflect : ∀ (d : Fin n → ℚ), AeCharacterization.VectorMember X d →
      AeCharacterization.VectorMember X (fun i => 2 * mid (X i) - d i) := by
    intro d hd i
    have hmember := hd i
    have hproper : (X i).lower ≤ (X i).upper := hX i
    have hlower := ToleranceFunctional.lower_eq_mid_sub_rad (X i)
    have hupper := ToleranceFunctional.upper_eq_mid_add_rad (X i)
    constructor
    · show (X i).lower ≤ 2 * mid (X i) - d i
      linarith [hmember.1]
    · show 2 * mid (X i) - d i ≤ (X i).upper
      linarith [hmember.2]
  have hslope' : ∀ x y, AeCharacterization.VectorMember X x →
      AeCharacterization.VectorMember X y →
      ∃ slope : Fin n → ℚ,
        (∀ i, (D i).lower ≤ slope i ∧ slope i ≤ (D i).upper) ∧
        (fun z => -f (fun i => 2 * mid (X i) - z i)) x -
          (fun z => -f (fun i => 2 * mid (X i) - z i)) y =
        ∑ i, slope i * (x i - y i) := by
    intro x y hx hy
    obtain ⟨slope, hmem, hdiff⟩ :=
      hslope _ _ (hreflect x hx) (hreflect y hy)
    refine ⟨slope, hmem, ?_⟩
    show -f (fun i => 2 * mid (X i) - x i) -
      -f (fun i => 2 * mid (X i) - y i) = ∑ i, slope i * (x i - y i)
    have hneg : -f (fun i => 2 * mid (X i) - x i) -
        -f (fun i => 2 * mid (X i) - y i) =
        -(f (fun i => 2 * mid (X i) - x i) -
          f (fun i => 2 * mid (X i) - y i)) := by ring
    rw [hneg, hdiff]
    rw [← Finset.sum_neg_distrib]
    apply Finset.sum_congr rfl
    intro i _
    ring
  have hmain := centered_form_lower_max
    (fun z => -f (fun i => 2 * mid (X i) - z i)) X D
    hX hXrad hD hDrad hslope'
  intro c hc
  have h := hmain (fun i => 2 * mid (X i) - c i) (hreflect c hc)
  have hgamma : ∀ i, (mid (X i) - (2 * mid (X i) - c i)) / rad (X i) =
      -((mid (X i) - c i) / rad (X i)) := by
    intro i
    rw [show mid (X i) - (2 * mid (X i) - c i) =
      -(mid (X i) - c i) by ring, neg_div]
  have hF : -f (fun i => 2 * mid (X i) - (2 * mid (X i) - c i)) = -f c := by
    rw [show (fun i => 2 * mid (X i) - (2 * mid (X i) - c i)) = c by
      funext i
      ring]
  have hFstar : -f (fun i => 2 * mid (X i) - baumannCenterVector X D i) =
      -f (baumannUpperVector X D) := by
    rw [show (fun i => 2 * mid (X i) - baumannCenterVector X D i) =
        baumannUpperVector X D by
      funext i
      show 2 * mid (X i) - (mid (X i) - baumannCenter (D i) * rad (X i)) =
        mid (X i) + baumannCenter (D i) * rad (X i)
      ring]
  rw [hF, hFstar] at h
  have halpha : ∀ i,
      rad (X i) * alpha (D i) ((mid (X i) - (2 * mid (X i) - c i)) / rad (X i)) =
      -(rad (X i) * upperAlpha (D i) ((mid (X i) - c i) / rad (X i))) := by
    intro i
    rw [hgamma i, alpha_eq_neg_upperAlpha, neg_neg]
    ring
  have halphap : ∀ i,
      rad (X i) * alpha (D i) (baumannCenter (D i)) =
      -(rad (X i) * upperAlpha (D i) (baumannUpperCenter (D i))) := by
    intro i
    rw [alpha_eq_neg_upperAlpha, ← baumannUpperCenter_eq_neg]
    ring
  rw [Finset.sum_congr rfl (fun i _ => halpha i),
    Finset.sum_congr rfl (fun i _ => halphap i),
    Finset.sum_neg_distrib, Finset.sum_neg_distrib] at h
  linarith [h]

end BaumannCore

end IntvalpyKernel
