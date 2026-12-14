import kernel.FormalAECore
import kernel.AeKaucher

/-!
Post-Stage 6 algebraic core: theorem 11.2.2 of Shary's monograph, the formal
solution of the dualization equation is an inner estimate of the AE solution
set.

The machine-checked statements work with an already-derived finite rational
characteristic matrix and right-hand side. For every rational point lying in
the interval vector `x`, the exact Kaucher product of one characteristic row
with the point is included in the corresponding right-hand side, provided `x`
is a formal solution of `Ac x = bc`. The proof uses monotonicity of the
rational Kaucher product in each argument, which is proved here for all
endpoint pairs (proper or improper) together with the duality identity
`dual (a · b) = dual a · dual b`.

No claim is made about maximality of the inner estimate, the column criterion
of theorem 11.4.2, quantifier semantics beyond the characteristic inclusion,
solution-set enumeration, compiled arithmetic or floating-point conformance.
-/

namespace IntvalpyKernel

namespace FormalAEInnerEstimate

open _root_.IntvalpyKernel.Interval
open BigOperators

set_option maxHeartbeats 800000

/-- The negative part is the positive part of the negated value. -/
lemma negPart_eq_max_neg (value : ℚ) :
    Interval.negPart value = max (-value) 0 := by
  unfold Interval.negPart
  rcases le_total 0 value with h | h
  · rw [max_eq_left h, max_eq_right (by linarith)]
    ring
  · rw [max_eq_right h, max_eq_left (by linarith)]
    ring

lemma posPart_nonneg (value : ℚ) : 0 ≤ Interval.posPart value :=
  le_max_right _ _

lemma negPart_nonneg (value : ℚ) : 0 ≤ Interval.negPart value := by
  rw [negPart_eq_max_neg]
  exact le_max_right _ _

lemma posPart_mono : Monotone Interval.posPart :=
  fun _ _ h => max_le_max h le_rfl

lemma negPart_anti : Antitone Interval.negPart := by
  intro a b h
  rw [negPart_eq_max_neg, negPart_eq_max_neg]
  exact max_le_max (by linarith) le_rfl

/-- Duality commutes with Kaucher multiplication. -/
lemma krMul_dual (left right : Interval) :
    dual (krMul left right) = krMul (dual left) (dual right) := by
  ext <;> simp [krMul, dual]

/-- The lower endpoint of a Kaucher product is antitone in its right argument
with respect to the Kaucher inclusion order. -/
lemma krMul_lower_mono {left inner outer : Interval}
    (hincluded : Included inner outer) :
    (krMul left outer).lower ≤ (krMul left inner).lower := by
  rcases left with ⟨ll, lu⟩
  rcases inner with ⟨il, iu⟩
  rcases outer with ⟨ol, ou⟩
  rcases hincluded with ⟨hlo, hup⟩
  change ol ≤ il at hlo
  change iu ≤ ou at hup
  simp only [krMul]
  have hfirst :
      max (Interval.posPart ll * Interval.posPart ol)
          (Interval.negPart lu * Interval.negPart ou) ≤
        max (Interval.posPart ll * Interval.posPart il)
          (Interval.negPart lu * Interval.negPart iu) :=
    max_le_max
      (mul_le_mul_of_nonneg_left (posPart_mono hlo) (posPart_nonneg ll))
      (mul_le_mul_of_nonneg_left (negPart_anti hup) (negPart_nonneg lu))
  have hsecond :
      max (Interval.posPart lu * Interval.negPart il)
          (Interval.negPart ll * Interval.posPart iu) ≤
        max (Interval.posPart lu * Interval.negPart ol)
          (Interval.negPart ll * Interval.posPart ou) :=
    max_le_max
      (mul_le_mul_of_nonneg_left (negPart_anti hlo) (posPart_nonneg lu))
      (mul_le_mul_of_nonneg_left (posPart_mono hup) (negPart_nonneg ll))
  linarith

/-- Kaucher multiplication is monotone in its right argument for every pair of
endpoint intervals. -/
lemma included_krMul_of_right {left inner outer : Interval}
    (hincluded : Included inner outer) :
    Included (krMul left inner) (krMul left outer) := by
  constructor
  · exact krMul_lower_mono hincluded
  · have hdual : Included (dual outer) (dual inner) := by
      rcases hincluded with ⟨hlo, hup⟩
      exact ⟨hup, hlo⟩
    have h := krMul_lower_mono (left := dual left) hdual
    have hinner : (krMul (dual left) (dual inner)).lower =
        (krMul left inner).upper := by
      rw [← krMul_dual]
      rfl
    have houter : (krMul (dual left) (dual outer)).lower =
        (krMul left outer).upper := by
      rw [← krMul_dual]
      rfl
    rw [hinner, houter] at h
    exact h

/-- A point embedded as a degenerate Kaucher interval vector. -/
abbrev PointVector {n : Nat} (point : Fin n → ℚ) : FormalAECore.Vector n :=
  fun column => ToleranceFunctional.pointInterval (point column)

lemma pointInterval_proper (value : ℚ) :
    (ToleranceFunctional.pointInterval value).IsProper := le_rfl

lemma included_pointInterval {box : Interval} {value : ℚ}
    (hmember : box.lower ≤ value ∧ value ≤ box.upper) :
    Included (ToleranceFunctional.pointInterval value) box := hmember

/-- Book theorem 11.2.2: a formal solution of the dualization equation
`Ac x = bc` gives an inner estimate of the AE solution set, expressed here as
the exact Kaucher inclusion of every characteristic row at every point of the
solution box. -/
theorem formal_solution_inner_estimate {m n : Nat}
    (Ac : FormalAECore.Matrix m n) (bc : FormalAECore.Vector m)
    (x : FormalAECore.Vector n)
    (hformal : ∀ row, FormalAECore.rowFormal Ac x bc row)
    (point : Fin n → ℚ)
    (hpoint : AeCharacterization.VectorMember x point) :
    ∀ row, Included
      (FormalAECore.productAt Ac (PointVector point) row) (bc row) := by
  intro row
  have hterm : ∀ column,
      Included
        (krMul (Ac row column)
          (ToleranceFunctional.pointInterval (point column)))
        (krMul (Ac row column) (x column)) :=
    fun column =>
      included_krMul_of_right (included_pointInterval (hpoint column))
  have hsum : Included
      (FormalAECore.productAt Ac (PointVector point) row)
      (FormalAECore.productAt Ac x row) := by
    constructor
    · show (∑ column, (krMul (Ac row column) (x column)).lower) ≤
        ∑ column,
          (krMul (Ac row column)
            (ToleranceFunctional.pointInterval (point column))).lower
      exact Finset.sum_le_sum (fun column _ => (hterm column).1)
    · show (∑ column,
          (krMul (Ac row column)
            (ToleranceFunctional.pointInterval (point column))).upper) ≤
        ∑ column, (krMul (Ac row column) (x column)).upper
      exact Finset.sum_le_sum (fun column _ => (hterm column).2)
  have heq : FormalAECore.productAt Ac x row = bc row := by
    ext
    · exact (hformal row).1
    · exact (hformal row).2
  simpa [heq] using hsum

/-- Transitivity of Kaucher inclusion. -/
lemma Included_trans {first second third : Interval}
    (hfirst : Included first second) (hsecond : Included second third) :
    Included first third := by
  rcases hfirst with ⟨h1lo, h1up⟩
  rcases hsecond with ⟨h2lo, h2up⟩
  exact ⟨le_trans h2lo h1lo, le_trans h1up h2up⟩

/-- The lower endpoint of a Kaucher product is antitone in its left argument
with respect to the Kaucher inclusion order. -/
lemma krMul_lower_mono_left {right inner outer : Interval}
    (hincluded : Included inner outer) :
    (krMul outer right).lower ≤ (krMul inner right).lower := by
  rcases right with ⟨rl, ru⟩
  rcases inner with ⟨il, iu⟩
  rcases outer with ⟨ol, ou⟩
  rcases hincluded with ⟨hlo, hup⟩
  change ol ≤ il at hlo
  change iu ≤ ou at hup
  simp only [krMul]
  have hfirst :
      max (Interval.posPart ol * Interval.posPart rl)
          (Interval.negPart ou * Interval.negPart ru) ≤
        max (Interval.posPart il * Interval.posPart rl)
          (Interval.negPart iu * Interval.negPart ru) :=
    max_le_max
      (mul_le_mul_of_nonneg_right (posPart_mono hlo) (posPart_nonneg rl))
      (mul_le_mul_of_nonneg_right (negPart_anti hup) (negPart_nonneg ru))
  have hsecond :
      max (Interval.posPart iu * Interval.negPart rl)
          (Interval.negPart il * Interval.posPart ru) ≤
        max (Interval.posPart ou * Interval.negPart rl)
          (Interval.negPart ol * Interval.posPart ru) :=
    max_le_max
      (mul_le_mul_of_nonneg_right (posPart_mono hup) (negPart_nonneg rl))
      (mul_le_mul_of_nonneg_right (negPart_anti hlo) (posPart_nonneg ru))
  linarith

/-- Kaucher multiplication is monotone in its left argument for every pair of
endpoint intervals. -/
lemma included_krMul_of_left {right inner outer : Interval}
    (hincluded : Included inner outer) :
    Included (krMul inner right) (krMul outer right) := by
  constructor
  · exact krMul_lower_mono_left hincluded
  · have hdual : Included (dual outer) (dual inner) :=
      ⟨hincluded.2, hincluded.1⟩
    have h := krMul_lower_mono_left (right := dual right) hdual
    have hinner : (krMul (dual inner) (dual right)).lower =
        (krMul inner right).upper := by
      rw [← krMul_dual]
      rfl
    have houter : (krMul (dual outer) (dual right)).lower =
        (krMul outer right).upper := by
      rw [← krMul_dual]
      rfl
    rw [hinner, houter] at h
    exact h

/-- Kaucher multiplication is monotone in both arguments. -/
lemma included_krMul_both
    {innerLeft outerLeft innerRight outerRight : Interval}
    (hleft : Included innerLeft outerLeft)
    (hright : Included innerRight outerRight) :
    Included (krMul innerLeft innerRight) (krMul outerLeft outerRight) :=
  Included_trans (included_krMul_of_left hleft)
    (included_krMul_of_right hright)

end FormalAEInnerEstimate

end IntvalpyKernel
