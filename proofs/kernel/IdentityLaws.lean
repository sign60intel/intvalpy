import kernel.Basic

/-!
Stage 2 theorem: exact identity laws for the rational Kauchy endpoint model.

The laws here are limited to `dual`, `opp` and `pro`, all of which are also
witnessed by the Python identity-law claim in its corresponding law cases.
The compiled kernel, floating-point evaluation and transcendental operations
are outside this statement.
-/

namespace IntvalpyKernel

namespace Interval

/-- Kaucher duality is an involution. -/
theorem dual_involution (interval : Interval) : dual (dual interval) = interval := by
  rcases interval with ⟨lower, upper⟩
  rfl

/-- Kaucher opposite is an involution. -/
theorem opp_involution (interval : Interval) : opp (opp interval) = interval := by
  rcases interval with ⟨lower, upper⟩
  ext <;> simp [opp]

/-- Kaucher proper projection is idempotent. -/
theorem pro_involution (interval : Interval) : pro (pro interval) = pro interval := by
  rcases interval with ⟨lower, upper⟩
  ext
  · change min (min lower upper) (max lower upper) = min lower upper
    rw [min_eq_left min_le_max]
  · change max (min lower upper) (max lower upper) = max lower upper
    rw [max_eq_right min_le_max]

/-- Proper projection ignores endpoint order, so it commutes with duality. -/
theorem pro_dual (interval : Interval) : pro (dual interval) = pro interval := by
  rcases interval with ⟨lower, upper⟩
  ext <;> simp [pro, dual, min_comm, max_comm]

/-- Duality and opposite commute. -/
theorem dual_opp (interval : Interval) : opp (dual interval) = dual (opp interval) := by
  rcases interval with ⟨lower, upper⟩
  rfl

end Interval

end IntvalpyKernel
