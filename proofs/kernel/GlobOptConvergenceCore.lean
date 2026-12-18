import kernel.GlobOptWidthCore

/-!
Book §3.6, theorem 3.6.2: if the interval extension of the target function
satisfies `wid f(x) -> 0` as `wid x -> 0` (3.39), then the interval estimates
`f(Y_k)` of the leading boxes converge to the global minimum `f*`.

The book derives `wid Y_k -> 0` from theorem 3.6.1, hence `wid f(Y_k) -> 0`
by (3.39), and concludes with `f* in f(Y_k)` (proposition 3.6.1).

This file machine-checks the finite rational form of that argument: the
convergence statements are replaced by their epsilon forms, and the
conclusion is that every endpoint of the estimate is eventually within
`epsilon` of the minimum:

* `endpoint_dist_le_of_mem_of_wid`: if a point lies in an interval and the
  interval width is at most `epsilon`, both endpoints are within `epsilon`
  of the point;
* `value_converges_to_minimum`: for a sequence of boxes whose width sums
  tend to zero (`width_tends`, the rational core of theorem 3.6.1), an
  extension satisfying the epsilon form of (3.39), and estimates that
  always contain the minimum (`f* in f(Y_k)`), for every positive `epsilon`
  all sufficiently late estimates have both endpoints within `epsilon` of
  the minimum.

The real-valued limit `lim f(Y_k) = f*`, the GlobOpt working-list
combinatorics and the natural/centered-form extensions realizing (3.39)
are not claimed.
-/

namespace IntvalpyKernel

namespace GlobOptConvergence

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.GlobOptWidth (wid widthSum)

set_option maxHeartbeats 1000000

noncomputable section

/-- If a point lies in an interval of width at most `epsilon`, both
endpoints are within `epsilon` of the point. -/
lemma endpoint_dist_le_of_mem_of_wid {interval : Interval} {point : ℚ}
    {epsilon : ℚ}
    (member : interval.lower ≤ point ∧ point ≤ interval.upper)
    (width_bound : wid interval ≤ epsilon) :
    |interval.lower - point| ≤ epsilon ∧
      |interval.upper - point| ≤ epsilon := by
  have width_value : wid interval = interval.upper - interval.lower := rfl
  constructor
  · rw [abs_of_nonpos (by linarith [member.1])]
    linarith [member.2, width_bound, width_value]
  · rw [abs_of_nonneg (by linarith [member.1])]
    linarith [member.1, width_bound, width_value]

/-- Book theorem 3.6.2, rational epsilon form: width sums tending to zero,
an extension continuous at zero (3.39) and estimates containing the minimum
give estimates whose endpoints converge to the minimum. -/
theorem value_converges_to_minimum {n : Nat}
    (box : ℕ → Fin (n + 1) → Interval)
    (value : ℕ → Interval)
    (minimum : ℚ)
    (width_tends : ∀ epsilon : ℚ, 0 < epsilon →
      ∃ start : ℕ, ∀ k : ℕ, start ≤ k → widthSum (box k) < epsilon)
    (extension_continuous : ∀ epsilon : ℚ, 0 < epsilon →
      ∃ delta : ℚ, 0 < delta ∧
        ∀ k : ℕ, widthSum (box k) < delta → wid (value k) < epsilon)
    (contains : ∀ k : ℕ,
      (value k).lower ≤ minimum ∧ minimum ≤ (value k).upper) :
    ∀ epsilon : ℚ, 0 < epsilon →
      ∃ start : ℕ, ∀ k : ℕ, start ≤ k →
        |(value k).lower - minimum| ≤ epsilon ∧
          |(value k).upper - minimum| ≤ epsilon := by
  intro epsilon epsilon_pos
  obtain ⟨delta, delta_pos, delta_bound⟩ :=
    extension_continuous epsilon epsilon_pos
  obtain ⟨start, width_small⟩ := width_tends delta delta_pos
  refine ⟨start, fun k late => ?_⟩
  exact endpoint_dist_le_of_mem_of_wid (contains k)
    (le_of_lt (delta_bound k (width_small k late)))

end

end GlobOptConvergence

end IntvalpyKernel
