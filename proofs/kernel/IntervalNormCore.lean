import kernel.Basic

/-!
Book §2.3: the magnitude of an interval and monotonicity of the sup-norm of a
finite nonempty family of intervals under inclusion.

The statements are over finite rational endpoints only. They do not assert
compiled arithmetic, binary64, matrix norm submultiplicativity, solution-set
enclosure or any IEEE-754 property.
-/

namespace IntvalpyKernel

namespace IntervalNormCore

open _root_.IntvalpyKernel.Interval

set_option maxHeartbeats 800000

/-- Magnitude of an interval: `max(|lower|, |upper|)`, as in book §2.3. -/
def mag (interval : Interval) : ℚ :=
  max |interval.lower| |interval.upper|

/-- Sup-norm of a nonempty finite family of intervals, by recursion on the
index bound. -/
def normInf : {n : Nat} → (Fin (n + 1) → Interval) → ℚ
  | 0, vector => mag (vector 0)
  | _n + 1, vector =>
      max (mag (vector 0)) (normInf (fun index => vector index.succ))

/-- Inclusion of a proper interval cannot decrease its magnitude. -/
theorem mag_monotone {inner outer : Interval}
    (hproper : inner.IsProper) (hincluded : Included inner outer) :
    mag inner ≤ mag outer := by
  have hlow : |inner.lower| ≤ mag outer := by
    rw [abs_le]
    constructor
    · have h1 : outer.lower ≤ inner.lower := hincluded.1
      have h2 : -|outer.lower| ≤ outer.lower := neg_abs_le _
      have h3 : -mag outer ≤ -|outer.lower| := by
        have h4 : |outer.lower| ≤ mag outer := le_max_left _ _
        linarith
      linarith
    · have h1 : inner.lower ≤ inner.upper := hproper
      have h2 : inner.upper ≤ outer.upper := hincluded.2
      have h3 : outer.upper ≤ |outer.upper| := le_abs_self _
      have h4 : |outer.upper| ≤ mag outer := le_max_right _ _
      linarith
  have hhigh : |inner.upper| ≤ mag outer := by
    rw [abs_le]
    constructor
    · have h1 : inner.lower ≤ inner.upper := hproper
      have h2 : outer.lower ≤ inner.lower := hincluded.1
      have h3 : -|outer.lower| ≤ outer.lower := neg_abs_le _
      have h4 : -mag outer ≤ -|outer.lower| := by
        have h5 : |outer.lower| ≤ mag outer := le_max_left _ _
        linarith
      linarith
    · have h1 : inner.upper ≤ outer.upper := hincluded.2
      have h2 : outer.upper ≤ |outer.upper| := le_abs_self _
      have h3 : |outer.upper| ≤ mag outer := le_max_right _ _
      linarith
  exact max_le hlow hhigh

/-- The sup-norm is monotone under entrywise inclusion of proper intervals. -/
theorem normInf_monotone {n : Nat} (inner outer : Fin (n + 1) → Interval)
    (hproper : ∀ index, (inner index).IsProper)
    (hincluded : ∀ index, Included (inner index) (outer index)) :
    normInf inner ≤ normInf outer := by
  induction n with
  | zero =>
      simpa [normInf] using mag_monotone (hproper 0) (hincluded 0)
  | succ n ih =>
      have h0 : mag (inner 0) ≤ mag (outer 0) :=
        mag_monotone (hproper 0) (hincluded 0)
      have htail :
          normInf (fun index => inner index.succ) ≤
            normInf (fun index => outer index.succ) :=
        ih (fun index => inner index.succ) (fun index => outer index.succ)
          (fun index => hproper index.succ)
          (fun index => hincluded index.succ)
      simpa [normInf] using max_le_max h0 htail

end IntervalNormCore

end IntvalpyKernel
