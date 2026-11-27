import kernel.Basic

/-!
Stage 2 theorem: the remaining Kaucher identity law cases that are checked by
the Python identity claim. The involution laws require the explicit
`avoidsZero` hypothesis, matching the trusted base where inverse is undefined
for intervals containing zero.
-/

namespace IntvalpyKernel

namespace Interval

theorem dual_add (left right : Interval) :
    dual (add left right) = add (dual left) (dual right) := by
  ext <;> rfl

theorem dual_sub (left right : Interval) :
    dual (sub left right) = sub (dual left) (dual right) := by
  ext <;> rfl

theorem opp_add (left right : Interval) :
    opp (add left right) = add (opp left) (opp right) := by
  ext <;> simp [opp, add, add_comm]

theorem inv_involution (interval : Interval) (h : avoidsZero interval) :
    inv (inv interval h) (avoidsZero_inv interval h) = interval := by
  rcases h with ⟨lower_pos, upper_pos⟩ | ⟨lower_neg, upper_neg⟩
  · ext <;> simp [inv, one_div]
  · ext <;> simp [inv, one_div]

theorem inv_dual (interval : Interval) (h : avoidsZero interval) :
    inv (dual interval) (avoidsZero_dual interval h) =
      dual (inv interval h) := by
  ext <;> rfl

end Interval

end IntvalpyKernel
