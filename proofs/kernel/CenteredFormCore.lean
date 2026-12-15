import kernel.AeCharacterization

/-!
Book theorem 3.3.2: the centered form of an interval extension contains the
range of the function and satisfies the distance estimate.

For a function `f : ℚ^n → ℚ`, a box `X`, a center `c` and a slope enclosure
`g`, the centered form is `f(c) + g·(X−c)` evaluated with the standard
interval product. If every point `x` of `X` has the mean-value representation
`f(x) = f(c) + Σ_j slope_j (x_j − c_j)` with `slope_j ∈ g_j`, then the centered
form contains every value `f(x)` on `X`. Moreover, for every interval `K`
containing the range of `f` on `X` and included in the centered form, the
endpoint gaps of `K` against the centered form are bounded by
`Σ_j wid(g_j) · mag(X_j − c_j)`. For `K = □ran(f, X)` this is exactly the
estimate (3.12) of the book, since the interval hull is included in the
centered form by the containment part; the parametric statement avoids
committing to a particular construction of the hull.

The statements are over finite rational endpoints. The DAG evaluation of a
concrete expression, the mean-value identity for a supplied expression,
transcendental functions, binary64 and compiled conformance are not claimed.
-/

namespace IntvalpyKernel

namespace CenteredFormCore

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalNormCore (mag)
open _root_.IntvalpyKernel.AeCharacterization (VectorMember)

set_option maxHeartbeats 800000

/-- The interval `X - c` for a box `X` and a point center `c`. -/
def boxSub {n : Nat} (X : Fin n → Interval) (c : Fin n → ℚ) (i : Fin n) :
    Interval :=
  { lower := (X i).lower - c i, upper := (X i).upper - c i }

lemma boxSub_proper {n : Nat} (X : Fin n → Interval) (c : Fin n → ℚ)
    (hX : ∀ i, (X i).IsProper) (i : Fin n) : (boxSub X c i).IsProper :=
  sub_le_sub_right (hX i) (c i)

/-- Centered form value `f(c) + g·(X−c)` of theorem 3.3.2. -/
def centeredValue {n : Nat} (f : (Fin n → ℚ) → ℚ) (X : Fin n → Interval)
    (c : Fin n → ℚ) (g : Fin n → Interval) : Interval where
  lower := f c + ∑ i, (irMul (g i) (boxSub X c i)).lower
  upper := f c + ∑ i, (irMul (g i) (boxSub X c i)).upper

/-- The minimum of `lo * b` and `hi * b` is below `a * b` for `a` between
`lo` and `hi`. -/
lemma min_mul_le {lo hi a b : ℚ} (hlo : lo ≤ a) (hhi : a ≤ hi) :
    min (lo * b) (hi * b) ≤ a * b := by
  rcases le_or_gt 0 b with h | h
  · exact le_trans (min_le_left _ _) (mul_le_mul_of_nonneg_right hlo h)
  · refine le_trans (min_le_right _ _) ?_
    have hstep := mul_le_mul_of_nonpos_left hhi (le_of_lt h)
    simpa [mul_comm] using hstep

/-- The maximum of `lo * b` and `hi * b` is above `a * b` for `a` between
`lo` and `hi`. -/
lemma le_max_mul {lo hi a b : ℚ} (hlo : lo ≤ a) (hhi : a ≤ hi) :
    a * b ≤ max (lo * b) (hi * b) := by
  rcases le_or_gt 0 b with h | h
  · exact le_trans (mul_le_mul_of_nonneg_right hhi h) (le_max_right _ _)
  · refine le_trans ?_ (le_max_left _ _)
    have hstep := mul_le_mul_of_nonpos_left hlo (le_of_lt h)
    simpa [mul_comm] using hstep

/-- A member of `A` times a member of `B` is above the lower endpoint of the
standard product. -/
lemma standardLower_le_mul {A B : Interval} {a b : ℚ}
    (ha : A.lower ≤ a ∧ a ≤ A.upper)
    (hb : B.lower ≤ b ∧ b ≤ B.upper) :
    (irMul A B).lower ≤ a * b := by
  have hmin : (irMul A B).lower ≤ min (a * B.lower) (a * B.upper) := by
    show standardLower A B ≤ _
    unfold standardLower
    apply le_min
    · have hchain :
          min (min (A.lower * B.lower) (A.lower * B.upper))
              (min (A.upper * B.lower) (A.upper * B.upper)) ≤
            min (A.lower * B.lower) (A.upper * B.lower) :=
        le_min
          (le_trans (min_le_left _ _) (min_le_left _ _))
          (le_trans (min_le_right _ _) (min_le_left _ _))
      exact le_trans hchain (min_mul_le ha.1 ha.2)
    · have hchain :
          min (min (A.lower * B.lower) (A.lower * B.upper))
              (min (A.upper * B.lower) (A.upper * B.upper)) ≤
            min (A.lower * B.upper) (A.upper * B.upper) :=
        le_min
          (le_trans (min_le_left _ _) (min_le_right _ _))
          (le_trans (min_le_right _ _) (min_le_right _ _))
      exact le_trans hchain (min_mul_le ha.1 ha.2)
  exact le_trans hmin
    (BranchAndBoundBounds.mul_bounds a B.lower B.upper b hb.1 hb.2).1

/-- A member of `A` times a member of `B` is below the upper endpoint of the
standard product. -/
lemma mul_le_standardUpper {A B : Interval} {a b : ℚ}
    (ha : A.lower ≤ a ∧ a ≤ A.upper)
    (hb : B.lower ≤ b ∧ b ≤ B.upper) :
    a * b ≤ (irMul A B).upper := by
  have hmax : max (a * B.lower) (a * B.upper) ≤ (irMul A B).upper := by
    show _ ≤ standardUpper A B
    unfold standardUpper
    apply max_le
    · have hchain :
          max (A.lower * B.lower) (A.upper * B.lower) ≤
            max (max (A.lower * B.lower) (A.lower * B.upper))
              (max (A.upper * B.lower) (A.upper * B.upper)) := by
        apply max_le
        · exact le_trans (le_max_left _ _) (le_max_left _ _)
        · exact le_trans (le_max_left _ _) (le_max_right _ _)
      exact le_trans (le_max_mul ha.1 ha.2) hchain
    · have hchain :
          max (A.lower * B.upper) (A.upper * B.upper) ≤
            max (max (A.lower * B.lower) (A.lower * B.upper))
              (max (A.upper * B.lower) (A.upper * B.upper)) := by
        apply max_le
        · exact le_trans (le_max_right _ _) (le_max_left _ _)
        · exact le_trans (le_max_right _ _) (le_max_right _ _)
      exact le_trans (le_max_mul ha.1 ha.2) hchain
  exact le_trans
    (BranchAndBoundBounds.mul_bounds a B.lower B.upper b hb.1 hb.2).2 hmax

/-- Theorem 3.3.2, containment part: the centered form contains the range of
`f` on `X` whenever `f` has the mean-value representation (3.11) with slope
enclosure `g`. -/
theorem centered_form_contains {n : Nat} (f : (Fin n → ℚ) → ℚ)
    (X : Fin n → Interval) (c : Fin n → ℚ) (g : Fin n → Interval)
    (hslope : ∀ x, VectorMember X x →
      ∃ slope : Fin n → ℚ,
        (∀ i, (g i).lower ≤ slope i ∧ slope i ≤ (g i).upper) ∧
        f x = f c + ∑ i, slope i * (x i - c i)) :
    ∀ x, VectorMember X x →
      (centeredValue f X c g).lower ≤ f x ∧
        f x ≤ (centeredValue f X c g).upper := by
  intro x hx
  obtain ⟨slope, hmem, hvalue⟩ := hslope x hx
  have hdelta : ∀ i, (boxSub X c i).lower ≤ x i - c i ∧
      x i - c i ≤ (boxSub X c i).upper := by
    intro i
    have hxi := hx i
    constructor <;> simp [boxSub] <;> linarith [hxi.1, hxi.2]
  have htermLower : ∀ i ∈ Finset.univ,
      (irMul (g i) (boxSub X c i)).lower ≤ slope i * (x i - c i) :=
    fun i _ => standardLower_le_mul (hmem i) (hdelta i)
  have htermUpper : ∀ i ∈ Finset.univ,
      slope i * (x i - c i) ≤ (irMul (g i) (boxSub X c i)).upper :=
    fun i _ => mul_le_standardUpper (hmem i) (hdelta i)
  constructor
  · show f c + ∑ i, (irMul (g i) (boxSub X c i)).lower ≤ f x
    rw [hvalue]
    have hsum := Finset.sum_le_sum htermLower
    linarith
  · show f x ≤ f c + ∑ i, (irMul (g i) (boxSub X c i)).upper
    rw [hvalue]
    have hsum := Finset.sum_le_sum htermUpper
    linarith

/-- Width of an interval. -/
def wid (interval : Interval) : ℚ := interval.upper - interval.lower

lemma wid_nonneg {interval : Interval} (hproper : interval.IsProper) :
    0 ≤ wid interval :=
  sub_nonneg.mpr hproper

lemma abs_sub_le_wid {interval : Interval}
    {first second : ℚ} (hfirst : interval.lower ≤ first ∧ first ≤ interval.upper)
    (hsecond : interval.lower ≤ second ∧ second ≤ interval.upper) :
    |first - second| ≤ wid interval := by
  rw [abs_le]
  constructor
  · have : second - first ≤ interval.upper - interval.lower := by linarith [hfirst.2, hsecond.1]
    show -(interval.upper - interval.lower) ≤ first - second
    linarith
  · have : first - second ≤ interval.upper - interval.lower := by linarith [hfirst.2, hsecond.1]
    exact this

lemma abs_sub_center_le_mag {n : Nat} (X : Fin n → Interval) (c : Fin n → ℚ)
    (hX : ∀ i, (X i).IsProper) {x : Fin n → ℚ}
    (hx : VectorMember X x) (i : Fin n) :
    |x i - c i| ≤ mag (boxSub X c i) := by
  have hlo := (hx i).1
  have hup := (hx i).2
  have hproper := hX i
  rw [mag, boxSub]
  apply abs_le.mpr
  constructor
  · have hleft : -(max |(X i).lower - c i| |(X i).upper - c i|) ≤
        (X i).lower - c i := by
      have := neg_abs_le ((X i).lower - c i)
      have hmax : |(X i).lower - c i| ≤
          max |(X i).lower - c i| |(X i).upper - c i| := le_max_left _ _
      linarith
    linarith
  · have hright : (X i).upper - c i ≤
        max |(X i).lower - c i| |(X i).upper - c i| := by
      have := le_abs_self ((X i).upper - c i)
      have hmax : |(X i).upper - c i| ≤
          max |(X i).lower - c i| |(X i).upper - c i| := le_max_right _ _
      linarith
    linarith

/-- The lower endpoint of a standard product is attained by members. -/
lemma exists_mul_lower {A B : Interval} (hA : A.IsProper) (hB : B.IsProper) :
    ∃ a b : ℚ, A.lower ≤ a ∧ a ≤ A.upper ∧ B.lower ≤ b ∧ b ≤ B.upper ∧
      a * b = (irMul A B).lower := by
  have hdef : (irMul A B).lower =
      min (min (A.lower * B.lower) (A.lower * B.upper))
        (min (A.upper * B.lower) (A.upper * B.upper)) := rfl
  rcases le_total (min (A.lower * B.lower) (A.lower * B.upper))
      (min (A.upper * B.lower) (A.upper * B.upper)) with h | h
  · rw [hdef, min_eq_left h]
    rcases le_total (A.lower * B.lower) (A.lower * B.upper) with h2 | h2
    · rw [min_eq_left h2]
      exact ⟨A.lower, B.lower, le_rfl, hA, le_rfl, hB, rfl⟩
    · rw [min_eq_right h2]
      exact ⟨A.lower, B.upper, le_rfl, hA, hB, le_rfl, rfl⟩
  · rw [hdef, min_eq_right h]
    rcases le_total (A.upper * B.lower) (A.upper * B.upper) with h2 | h2
    · rw [min_eq_left h2]
      exact ⟨A.upper, B.lower, hA, le_rfl, le_rfl, hB, rfl⟩
    · rw [min_eq_right h2]
      exact ⟨A.upper, B.upper, hA, le_rfl, hB, le_rfl, rfl⟩

/-- The upper endpoint of a standard product is attained by members. -/
lemma exists_mul_upper {A B : Interval} (hA : A.IsProper) (hB : B.IsProper) :
    ∃ a b : ℚ, A.lower ≤ a ∧ a ≤ A.upper ∧ B.lower ≤ b ∧ b ≤ B.upper ∧
      a * b = (irMul A B).upper := by
  have hdef : (irMul A B).upper =
      max (max (A.lower * B.lower) (A.lower * B.upper))
        (max (A.upper * B.lower) (A.upper * B.upper)) := rfl
  rcases le_total (max (A.lower * B.lower) (A.lower * B.upper))
      (max (A.upper * B.lower) (A.upper * B.upper)) with h | h
  · rw [hdef, max_eq_right h]
    rcases le_total (A.upper * B.lower) (A.upper * B.upper) with h2 | h2
    · rw [max_eq_right h2]
      exact ⟨A.upper, B.upper, hA, le_rfl, hB, le_rfl, rfl⟩
    · rw [max_eq_left h2]
      exact ⟨A.upper, B.lower, hA, le_rfl, le_rfl, hB, rfl⟩
  · rw [hdef, max_eq_left h]
    rcases le_total (A.lower * B.lower) (A.lower * B.upper) with h2 | h2
    · rw [max_eq_right h2]
      exact ⟨A.lower, B.upper, le_rfl, hA, hB, le_rfl, rfl⟩
    · rw [max_eq_left h2]
      exact ⟨A.lower, B.lower, le_rfl, hA, le_rfl, hB, rfl⟩

/-- One row of the lower endpoint of the centered form is attained by a slope
vector inside `g` and a point inside `X`. -/
lemma exists_row_lower {n : Nat} (g : Fin n → Interval) (X : Fin n → Interval)
    (c : Fin n → ℚ) (hg : ∀ i, (g i).IsProper) (hX : ∀ i, (X i).IsProper) :
    ∃ (gv xv : Fin n → ℚ),
      (∀ i, (g i).lower ≤ gv i ∧ gv i ≤ (g i).upper) ∧
      (∀ i, (X i).lower ≤ xv i ∧ xv i ≤ (X i).upper) ∧
      ∑ i, gv i * (xv i - c i) =
        ∑ i, (irMul (g i) (boxSub X c i)).lower := by
  have hchoice : ∀ i, ∃ a b : ℚ,
      (g i).lower ≤ a ∧ a ≤ (g i).upper ∧
      (boxSub X c i).lower ≤ b ∧ b ≤ (boxSub X c i).upper ∧
      a * b = (irMul (g i) (boxSub X c i)).lower :=
    fun i => exists_mul_lower (A := g i) (B := boxSub X c i)
      (hg i) (boxSub_proper X c hX i)
  choose gv bv hrest using hchoice
  refine ⟨gv, fun i => bv i + c i,
    fun i => ⟨(hrest i).1, (hrest i).2.1⟩, ?_, ?_⟩
  · intro i
    have hb := hrest i
    have hlow : (X i).lower ≤ bv i + c i := by
      have hmem := hb.2.2.1
      simp [boxSub] at hmem
      linarith
    have hup : bv i + c i ≤ (X i).upper := by
      have hmem := hb.2.2.2.1
      simp [boxSub] at hmem
      linarith
    exact ⟨hlow, hup⟩
  · apply Finset.sum_congr rfl
    intro i _
    have hb := hrest i
    show gv i * (bv i + c i - c i) = _
    rw [add_sub_cancel_right]
    exact hb.2.2.2.2

/-- One row of the upper endpoint of the centered form is attained by a slope
vector inside `g` and a point inside `X`. -/
lemma exists_row_upper {n : Nat} (g : Fin n → Interval) (X : Fin n → Interval)
    (c : Fin n → ℚ) (hg : ∀ i, (g i).IsProper) (hX : ∀ i, (X i).IsProper) :
    ∃ (gv xv : Fin n → ℚ),
      (∀ i, (g i).lower ≤ gv i ∧ gv i ≤ (g i).upper) ∧
      (∀ i, (X i).lower ≤ xv i ∧ xv i ≤ (X i).upper) ∧
      ∑ i, gv i * (xv i - c i) =
        ∑ i, (irMul (g i) (boxSub X c i)).upper := by
  have hchoice : ∀ i, ∃ a b : ℚ,
      (g i).lower ≤ a ∧ a ≤ (g i).upper ∧
      (boxSub X c i).lower ≤ b ∧ b ≤ (boxSub X c i).upper ∧
      a * b = (irMul (g i) (boxSub X c i)).upper :=
    fun i => exists_mul_upper (A := g i) (B := boxSub X c i)
      (hg i) (boxSub_proper X c hX i)
  choose gv bv hrest using hchoice
  refine ⟨gv, fun i => bv i + c i,
    fun i => ⟨(hrest i).1, (hrest i).2.1⟩, ?_, ?_⟩
  · intro i
    have hb := hrest i
    have hlow : (X i).lower ≤ bv i + c i := by
      have hmem := hb.2.2.1
      simp [boxSub] at hmem
      linarith
    have hup : bv i + c i ≤ (X i).upper := by
      have hmem := hb.2.2.2.1
      simp [boxSub] at hmem
      linarith
    exact ⟨hlow, hup⟩
  · apply Finset.sum_congr rfl
    intro i _
    have hb := hrest i
    show gv i * (bv i + c i - c i) = _
    rw [add_sub_cancel_right]
    exact hb.2.2.2.2

/-- Theorem 3.3.2, distance part, in directed form: for every interval `K`
containing the range of `f` on `X` and included in the centered form, the two
endpoint gaps are bounded by `wid g · |X−c|`. -/
theorem centered_form_endpoint_gaps {n : Nat} (f : (Fin n → ℚ) → ℚ)
    (X : Fin n → Interval) (c : Fin n → ℚ) (g : Fin n → Interval)
    (K : Interval)
    (hX : ∀ i, (X i).IsProper) (hg : ∀ i, (g i).IsProper)
    (hslope : ∀ x, VectorMember X x →
      ∃ slope : Fin n → ℚ,
        (∀ i, (g i).lower ≤ slope i ∧ slope i ≤ (g i).upper) ∧
        f x = f c + ∑ i, slope i * (x i - c i))
    (hran : ∀ x, VectorMember X x → K.lower ≤ f x ∧ f x ≤ K.upper) :
    max (K.lower - (centeredValue f X c g).lower)
      ((centeredValue f X c g).upper - K.upper) ≤
      ∑ i, wid (g i) * mag (boxSub X c i) := by
  obtain ⟨gvLower, xvLower, hgvLower, hxvLower, hsumLower⟩ :=
    exists_row_lower g X c hg hX
  obtain ⟨gvUpper, xvUpper, hgvUpper, hxvUpper, hsumUpper⟩ :=
    exists_row_upper g X c hg hX
  obtain ⟨slopeLower, hmemLower, hvalueLower⟩ := hslope xvLower hxvLower
  obtain ⟨slopeUpper, hmemUpper, hvalueUpper⟩ := hslope xvUpper hxvUpper
  have htermLower : ∀ i ∈ Finset.univ,
      (slopeLower i - gvLower i) * (xvLower i - c i) ≤
        wid (g i) * mag (boxSub X c i) := by
    intro i _
    have hleft : |slopeLower i - gvLower i| ≤ wid (g i) :=
      abs_sub_le_wid (hmemLower i) (hgvLower i)
    have hright : |xvLower i - c i| ≤ mag (boxSub X c i) :=
      abs_sub_center_le_mag X c hX hxvLower i
    calc (slopeLower i - gvLower i) * (xvLower i - c i)
        ≤ |(slopeLower i - gvLower i) * (xvLower i - c i)| := le_abs_self _
      _ = |slopeLower i - gvLower i| * |xvLower i - c i| := abs_mul _ _
      _ ≤ wid (g i) * mag (boxSub X c i) :=
          mul_le_mul hleft hright (abs_nonneg _) (wid_nonneg (hg i))
  have htermUpper : ∀ i ∈ Finset.univ,
      (gvUpper i - slopeUpper i) * (xvUpper i - c i) ≤
        wid (g i) * mag (boxSub X c i) := by
    intro i _
    have hleft : |gvUpper i - slopeUpper i| ≤ wid (g i) :=
      abs_sub_le_wid (hgvUpper i) (hmemUpper i)
    have hright : |xvUpper i - c i| ≤ mag (boxSub X c i) :=
      abs_sub_center_le_mag X c hX hxvUpper i
    calc (gvUpper i - slopeUpper i) * (xvUpper i - c i)
        ≤ |(gvUpper i - slopeUpper i) * (xvUpper i - c i)| := le_abs_self _
      _ = |gvUpper i - slopeUpper i| * |xvUpper i - c i| := abs_mul _ _
      _ ≤ wid (g i) * mag (boxSub X c i) :=
          mul_le_mul hleft hright (abs_nonneg _) (wid_nonneg (hg i))
  apply max_le
  · have hbound : K.lower - (centeredValue f X c g).lower ≤
        ∑ i, (slopeLower i - gvLower i) * (xvLower i - c i) := by
      have hsumIdentity : ∑ i, slopeLower i * (xvLower i - c i) =
          ∑ i, gvLower i * (xvLower i - c i) +
            ∑ i, (slopeLower i - gvLower i) * (xvLower i - c i) := by
        rw [← Finset.sum_add_distrib]
        apply Finset.sum_congr rfl
        intro i _
        ring
      have hvalue : f xvLower =
          f c + ∑ i, gvLower i * (xvLower i - c i) +
            ∑ i, (slopeLower i - gvLower i) * (xvLower i - c i) := by
        rw [hvalueLower, hsumIdentity]
        ring
      have hcenter : (centeredValue f X c g).lower =
          f c + ∑ i, gvLower i * (xvLower i - c i) := by
        show f c + ∑ i, (irMul (g i) (boxSub X c i)).lower = _
        rw [← hsumLower]
      have hrange := (hran xvLower hxvLower).1
      linarith
    exact le_trans hbound (Finset.sum_le_sum htermLower)
  · have hbound : (centeredValue f X c g).upper - K.upper ≤
        ∑ i, (gvUpper i - slopeUpper i) * (xvUpper i - c i) := by
      have hsumIdentity : ∑ i, slopeUpper i * (xvUpper i - c i) =
          ∑ i, gvUpper i * (xvUpper i - c i) -
            ∑ i, (gvUpper i - slopeUpper i) * (xvUpper i - c i) := by
        rw [← Finset.sum_sub_distrib]
        apply Finset.sum_congr rfl
        intro i _
        ring
      have hvalue : f xvUpper =
          f c + ∑ i, gvUpper i * (xvUpper i - c i) -
            ∑ i, (gvUpper i - slopeUpper i) * (xvUpper i - c i) := by
        rw [hvalueUpper, hsumIdentity]
        ring
      have hcenter : (centeredValue f X c g).upper =
          f c + ∑ i, gvUpper i * (xvUpper i - c i) := by
        show f c + ∑ i, (irMul (g i) (boxSub X c i)).upper = _
        rw [← hsumUpper]
      have hrange := (hran xvUpper hxvUpper).2
      linarith
    exact le_trans hbound (Finset.sum_le_sum htermUpper)

/-- Distance between intervals as the maximum endpoint distance (book §1.9). -/
def dist (left right : Interval) : ℚ :=
  max |left.lower - right.lower| |left.upper - right.upper|

/-- Theorem 3.3.2, distance estimate: for every interval `K` containing the
range of `f` on `X` and included in the centered form,
`dist(centered, K) ≤ wid g · |X−c|`. -/
theorem centered_form_distance {n : Nat} (f : (Fin n → ℚ) → ℚ)
    (X : Fin n → Interval) (c : Fin n → ℚ) (g : Fin n → Interval)
    (K : Interval)
    (hX : ∀ i, (X i).IsProper) (hg : ∀ i, (g i).IsProper)
    (hslope : ∀ x, VectorMember X x →
      ∃ slope : Fin n → ℚ,
        (∀ i, (g i).lower ≤ slope i ∧ slope i ≤ (g i).upper) ∧
        f x = f c + ∑ i, slope i * (x i - c i))
    (hran : ∀ x, VectorMember X x → K.lower ≤ f x ∧ f x ≤ K.upper)
    (hsub : Included K (centeredValue f X c g)) :
    dist (centeredValue f X c g) K ≤
      ∑ i, wid (g i) * mag (boxSub X c i) := by
  have hgaps := centered_form_endpoint_gaps f X c g K hX hg hslope hran
  have hlow : (centeredValue f X c g).lower ≤ K.lower := hsub.1
  have hup : K.upper ≤ (centeredValue f X c g).upper := hsub.2
  show max |(centeredValue f X c g).lower - K.lower|
      |(centeredValue f X c g).upper - K.upper| ≤ _
  rw [abs_of_nonpos (by linarith : (centeredValue f X c g).lower - K.lower ≤ 0),
    abs_of_nonneg (by linarith : 0 ≤ (centeredValue f X c g).upper - K.upper)]
  simpa only [neg_sub] using hgaps

end CenteredFormCore

end IntvalpyKernel
