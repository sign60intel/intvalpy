import kernel.FormalAEInnerEstimate

/-!
Post-Stage 6 algebraic core: strict monotonicity of rational Kaucher
multiplication by an interval that avoids zero.

The machine-checked statements are endpoint identities for all rational
endpoint pairs, proper or improper. They prove that the exact Kaucher product
with a fixed multiplier `a` is injective as a function of the other operand
whenever `0` is outside the proper projection of `a`, and hence that a strict
Kaucher inclusion of the second operand stays strict after multiplication.
The naive statement for a merely nonzero proper multiplier is false: for
`a = [-3, 0]`, `b = [-3, -3]` and `c = [-3, -2]` we have `b ⊂ c` but
`a · b = a · c = [0, 9]`.

No claim is made about strictness in the left argument, multiplication by
zero-containing intervals, the full multiplicative group laws,
theorem 11.4.2, solution sets, compiled arithmetic or floating-point
conformance.
-/

namespace IntvalpyKernel

namespace KaucherStrictMonotonicity

open _root_.IntvalpyKernel.Interval

set_option maxHeartbeats 800000

/-- A piecewise linear map with two nonzero slopes of the same sign is
injective. -/
lemma piecewise_linear_injective {p q : ℚ} (hpq : 0 < p * q) :
    Function.Injective (fun t : ℚ => if 0 ≤ t then p * t else q * t) := by
  intro x y hxy
  by_cases hx : 0 ≤ x <;> by_cases hy : 0 ≤ y
  · have h : p * x = p * y := by simpa [hx, hy] using hxy
    have hp : p ≠ 0 := by
      intro hzero
      rw [hzero] at hpq
      linarith
    exact mul_left_cancel₀ hp h
  · have hy' : y < 0 := lt_of_not_ge hy
    rcases mul_pos_iff.mp hpq with ⟨hp, hq⟩ | ⟨hp, hq⟩
    · have hleft : 0 ≤ p * x := mul_nonneg (le_of_lt hp) hx
      have hright : q * y < 0 := mul_neg_of_pos_of_neg hq hy'
      have hxy' : p * x = q * y := by simpa [hx, hy] using hxy
      linarith
    · have hleft : p * x ≤ 0 :=
        mul_nonpos_of_nonpos_of_nonneg (le_of_lt hp) hx
      have hright : 0 < q * y := mul_pos_of_neg_of_neg hq hy'
      have hxy' : p * x = q * y := by simpa [hx, hy] using hxy
      linarith
  · have hx' : x < 0 := lt_of_not_ge hx
    rcases mul_pos_iff.mp hpq with ⟨hp, hq⟩ | ⟨hp, hq⟩
    · have hleft : q * x < 0 := mul_neg_of_pos_of_neg hq hx'
      have hright : 0 ≤ p * y := mul_nonneg (le_of_lt hp) hy
      have hxy' : q * x = p * y := by simpa [hx, hy] using hxy
      linarith
    · have hleft : 0 < q * x := mul_pos_of_neg_of_neg hq hx'
      have hright : p * y ≤ 0 :=
        mul_nonpos_of_nonpos_of_nonneg (le_of_lt hp) hy
      have hxy' : q * x = p * y := by simpa [hx, hy] using hxy
      linarith
  · have h : q * x = q * y := by simpa [hx, hy] using hxy
    have hq : q ≠ 0 := by
      intro hzero
      rw [hzero, mul_zero] at hpq
      linarith
    exact mul_left_cancel₀ hq h

lemma krMul_lower_eq_of_pos {al au bl bu : ℚ}
    (hal : 0 ≤ al) (hau : 0 ≤ au) :
    (krMul ⟨al, au⟩ ⟨bl, bu⟩).lower =
      (if 0 ≤ bl then al * bl else au * bl) := by
  simp only [krMul, Interval.posPart, Interval.negPart,
    max_eq_left hal, max_eq_left hau, sub_self]
  by_cases hbl : 0 ≤ bl
  · rw [ite_eq_left hbl, max_eq_left hbl]
    simp only [zero_mul, sub_self, mul_zero]
    rw [max_eq_left (mul_nonneg hal hbl)]
    simp
  · have hbl' : bl ≤ 0 := le_of_lt (lt_of_not_ge hbl)
    have hnonneg : 0 ≤ -(au * bl) := by
      have hproduct := mul_nonneg hau (neg_nonneg.mpr hbl')
      nlinarith
    rw [ite_eq_right hbl, max_eq_right hbl']
    simp only [zero_mul]
    rw [show au * (0 - bl) = -(au * bl) by ring, max_eq_left hnonneg]
    simp

lemma krMul_upper_eq_of_pos {al au bl bu : ℚ}
    (hal : 0 ≤ al) (hau : 0 ≤ au) :
    (krMul ⟨al, au⟩ ⟨bl, bu⟩).upper =
      (if 0 ≤ bu then au * bu else al * bu) := by
  simp only [krMul, Interval.posPart, Interval.negPart,
    max_eq_left hal, max_eq_left hau, sub_self]
  by_cases hbu : 0 ≤ bu
  · rw [ite_eq_left hbu, max_eq_left hbu]
    simp only [zero_mul, sub_self, mul_zero]
    rw [max_eq_left (mul_nonneg hau hbu)]
    simp
  · have hbu' : bu ≤ 0 := le_of_lt (lt_of_not_ge hbu)
    have hnonneg : 0 ≤ -(al * bu) := by
      have hproduct := mul_nonneg hal (neg_nonneg.mpr hbu')
      nlinarith
    rw [ite_eq_right hbu, max_eq_right hbu']
    simp only [zero_mul]
    rw [show al * (0 - bu) = -(al * bu) by ring, max_eq_left hnonneg]
    simp

lemma krMul_right_eq_of_pos {al au : ℚ} (hal : 0 < al) (hau : 0 < au)
    {b c : Interval}
    (heq : krMul ⟨al, au⟩ b = krMul ⟨al, au⟩ c) : b = c := by
  rcases b with ⟨bl, bu⟩
  rcases c with ⟨cl, cu⟩
  have hlower := congrArg Interval.lower heq
  have hupper := congrArg Interval.upper heq
  rw [krMul_lower_eq_of_pos (le_of_lt hal) (le_of_lt hau),
    krMul_lower_eq_of_pos (le_of_lt hal) (le_of_lt hau)] at hlower
  rw [krMul_upper_eq_of_pos (le_of_lt hal) (le_of_lt hau),
    krMul_upper_eq_of_pos (le_of_lt hal) (le_of_lt hau)] at hupper
  have hbl : bl = cl :=
    piecewise_linear_injective (p := al) (q := au) (by positivity) hlower
  have hbu : bu = cu :=
    piecewise_linear_injective (p := au) (q := al) (by positivity) hupper
  rw [hbl, hbu]

lemma krMul_lower_eq_of_neg {al au bl bu : ℚ}
    (hal : al ≤ 0) (hau : au ≤ 0) :
    (krMul ⟨al, au⟩ ⟨bl, bu⟩).lower =
      (if 0 ≤ bu then al * bu else au * bu) := by
  simp only [krMul, Interval.posPart, Interval.negPart,
    max_eq_right hal, max_eq_right hau, zero_sub]
  by_cases hbu : 0 ≤ bu
  · rw [ite_eq_left hbu, max_eq_left hbu]
    simp only [zero_mul]
    rw [max_comm 0 (-al * bu),
      max_eq_left (by nlinarith : 0 ≤ -al * bu)]
    simp
  · have hbu' : bu ≤ 0 := le_of_lt (lt_of_not_ge hbu)
    rw [ite_eq_right hbu, max_eq_right hbu']
    simp only [zero_mul]
    rw [show -au * (0 - bu) = au * bu by ring, max_comm 0 (au * bu),
      max_eq_left (by nlinarith : 0 ≤ au * bu)]
    simp

lemma krMul_upper_eq_of_neg {al au bl bu : ℚ}
    (hal : al ≤ 0) (hau : au ≤ 0) :
    (krMul ⟨al, au⟩ ⟨bl, bu⟩).upper =
      (if 0 ≤ bl then au * bl else al * bl) := by
  simp only [krMul, Interval.posPart, Interval.negPart,
    max_eq_right hal, max_eq_right hau, zero_sub]
  by_cases hbl : 0 ≤ bl
  · rw [ite_eq_left hbl, max_eq_left hbl]
    simp only [zero_mul]
    rw [max_comm 0 (-au * bl),
      max_eq_left (by nlinarith : 0 ≤ -au * bl)]
    simp
  · have hbl' : bl ≤ 0 := le_of_lt (lt_of_not_ge hbl)
    rw [ite_eq_right hbl, max_eq_right hbl']
    simp only [zero_mul]
    rw [show -al * (0 - bl) = al * bl by ring, max_comm 0 (al * bl),
      max_eq_left (by nlinarith : 0 ≤ al * bl)]
    simp

lemma krMul_right_eq_of_neg {al au : ℚ} (hal : al < 0) (hau : au < 0)
    {b c : Interval}
    (heq : krMul ⟨al, au⟩ b = krMul ⟨al, au⟩ c) : b = c := by
  rcases b with ⟨bl, bu⟩
  rcases c with ⟨cl, cu⟩
  have hlower := congrArg Interval.lower heq
  have hupper := congrArg Interval.upper heq
  rw [krMul_lower_eq_of_neg (le_of_lt hal) (le_of_lt hau),
    krMul_lower_eq_of_neg (le_of_lt hal) (le_of_lt hau)] at hlower
  rw [krMul_upper_eq_of_neg (le_of_lt hal) (le_of_lt hau),
    krMul_upper_eq_of_neg (le_of_lt hal) (le_of_lt hau)] at hupper
  have hbu : bu = cu :=
    piecewise_linear_injective (p := al) (q := au)
      (mul_pos_of_neg_of_neg hal hau) hlower
  have hbl : bl = cl :=
    piecewise_linear_injective (p := au) (q := al)
      (mul_pos_of_neg_of_neg hau hal) hupper
  rw [hbl, hbu]

lemma krMul_right_injective_of_avoidsZero {left : Interval}
    (havoids : avoidsZero left) :
    Function.Injective (fun right => krMul left right) := by
  rcases left with ⟨al, au⟩
  rcases havoids with ⟨hl, hu⟩ | ⟨hl, hu⟩
  · intro b c heq
    exact krMul_right_eq_of_pos hl hu heq
  · intro b c heq
    exact krMul_right_eq_of_neg hl hu heq

lemma krMul_strict_right {left inner outer : Interval}
    (havoids : avoidsZero left) (hne : inner ≠ outer) :
    krMul left inner ≠ krMul left outer := by
  intro heq
  exact hne (krMul_right_injective_of_avoidsZero havoids heq)


/-- Strict monotonicity of Kaucher multiplication by a zero-avoiding
interval: inclusion is preserved and stays strict for distinct operands. -/
lemma krMul_strict_right_of_included {left inner outer : Interval}
    (havoids : avoidsZero left) (hincluded : Included inner outer)
    (hne : inner ≠ outer) :
    Included (krMul left inner) (krMul left outer) ∧
      krMul left inner ≠ krMul left outer :=
  ⟨FormalAEInnerEstimate.included_krMul_of_right hincluded, krMul_strict_right havoids hne⟩


end KaucherStrictMonotonicity

end IntvalpyKernel
