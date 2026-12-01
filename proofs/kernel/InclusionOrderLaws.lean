import kernel.KernelMathlib
import kernel.Basic

/-!
Post-Stage 6 algebraic core: order laws of rational Kaucher inclusion.

The machine-checked statements are endpoint identities and order facts for all
rational endpoint pairs, proper or improper. They prove reflexivity,
transitivity and antisymmetry of inclusion, and that both Kaucher duality and
Kaucher opposite reverse the inclusion order. No claim is made about solution
sets, optimality, division, powers, transcendental functions, compiled
arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.
-/

namespace IntvalpyKernel

namespace InclusionOrderLaws

open _root_.IntvalpyKernel.Interval

set_option maxHeartbeats 800000

theorem interval_inclusion_order_laws (a b c : Interval) :
    Included a a ∧
      (Included a b → Included b c → Included a c) ∧
      (Included a b → Included b a → a = b) ∧
      (Included (dual a) (dual b) ↔ Included b a) ∧
      (Included (opp a) (opp b) ↔ Included b a) := by
  constructor
  · exact ⟨le_rfl, le_rfl⟩
  constructor
  · intro hab hbc
    exact ⟨le_trans hbc.1 hab.1, le_trans hab.2 hbc.2⟩
  constructor
  · intro hab hba
    ext
    · exact le_antisymm hba.1 hab.1
    · exact le_antisymm hab.2 hba.2
  constructor
  · constructor
    · intro h
      dsimp [Included, dual] at h ⊢
      exact ⟨h.2, h.1⟩
    · intro h
      dsimp [Included, dual] at h ⊢
      exact ⟨h.2, h.1⟩
  · constructor
    · intro h
      dsimp [Included, opp] at h ⊢
      exact ⟨neg_le_neg_iff.mp h.1, neg_le_neg_iff.mp h.2⟩
    · intro h
      dsimp [Included, opp] at h ⊢
      exact ⟨neg_le_neg_iff.mpr h.1, neg_le_neg_iff.mpr h.2⟩

end InclusionOrderLaws

end IntvalpyKernel
