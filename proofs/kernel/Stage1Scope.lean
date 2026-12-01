import kernel.KernelMathlib

/-!
Skeleton for the formal finite-interval kernel scope.

This file is intentionally not a Stage 1 theorem. It only fixes the intended
representation of finite proper intervals and checks that the pinned Lean
toolchain can compile the proof project.
-/

namespace IntvalpyFormalKernelSkeleton

structure FiniteInterval where
  lower : Rat
  upper : Rat
  lower_le_upper : lower ≤ upper

def contained (left right : FiniteInterval) : Prop :=
  right.lower ≤ left.lower ∧ left.upper ≤ right.upper

theorem contained_refl_skeleton (interval : FiniteInterval) :
    contained interval interval := by
  constructor <;> exact le_refl _

end IntvalpyFormalKernelSkeleton
