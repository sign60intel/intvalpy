/-
Finite role classification for the four accepted WP-4 rational-witness claims.

This core-only module imports no Mathlib and defines no executable entry point.
This is a finite role classification only. It records, on finite tags, that
the exp, log, cos and sin rational-witness claims are not classified as
unproved transcendental enclosures. The Python
checker `ip.check_rational_witness_role_proof` binds these tags to the real
registered claim IDs and verifies the live trusted base, boundary scope and
preserved non-claims. This theorem is not a proof of transcendental soundness:
that soundness lives in the four independent WP-4 theorems already accepted.

Scope and non-claims:
  * the tags are finite names, not parsed Python certificates;
  * no property of Real.exp, Real.log, Real.sin or Real.cos is proved here;
  * no series-remainder generality, libm, compiled binary, Cython, LLVM,
    IEEE-754, fenv, hardware path or global argument reduction is modelled;
  * C3/C4/C5/C9 remain open and strict GATE-3 is still BLOCKER.
-/

namespace IntvalpyKernel

namespace RationalWitnessRole

/-- Finite tags for the four accepted WP-4 rational-witness claims. -/
inductive RationalWitnessTag where
  | expMathlibBound
  | logArtanhTail
  | cosAlternatingTail
  | sinAlternatingTail
  deriving DecidableEq

/-- Declarable finite roles. Only `unprovedTranscendentalEnclosure` is forbidden. -/
inductive ProofRole where
  | expMathlibBound
  | logArtanhTail
  | cosAlternatingTail
  | sinAlternatingTail
  | unprovedTranscendentalEnclosure
  deriving DecidableEq

/-- The declared finite role of each accepted WP-4 claim tag. -/
def roleOf : RationalWitnessTag → ProofRole
  | .expMathlibBound => .expMathlibBound
  | .logArtanhTail => .logArtanhTail
  | .cosAlternatingTail => .cosAlternatingTail
  | .sinAlternatingTail => .sinAlternatingTail

/-- True only for the forbidden unproved-transcendental role. -/
def isUnprovedTranscendentalEnclosure (role : ProofRole) : Bool :=
  match role with
  | .unprovedTranscendentalEnclosure => true
  | _ => false

/-- None of the four scoped WP-4 roles is an unproved transcendental enclosure. -/
theorem wp4_rational_witness_claims_are_not_unproved_transcendental_enclosures
    (tag : RationalWitnessTag) :
    isUnprovedTranscendentalEnclosure (roleOf tag) = false := by
  cases tag <;> rfl

#print axioms IntvalpyKernel.RationalWitnessRole.wp4_rational_witness_claims_are_not_unproved_transcendental_enclosures

end RationalWitnessRole

end IntvalpyKernel
