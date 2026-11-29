/-
Finite role classification for the Stage 5 reference/regression claims.

This core-only module imports no Mathlib and defines no executable entry point.
It records, on `Nat`-free finite tags, that the Cython conformance bridge and
the Stage 5 reference mirror are not kernel-conformance proofs. The Python
checker `ip.check_stage5_bridge_role_proof` binds these tags to the real
registered claim IDs and verifies the live trusted-base registry and excluded
claims; this theorem alone is not a proof about Cython, C, LLVM, IEEE-754,
`fenv`, libm, real `double` or universal compiled-conformance.

Scope and non-claims:
  * the inductive tags are finite names, not parsed Python certificates;
  * no generated C, compiler flag, compiled or loaded binary is modelled;
  * C5 remains open and the broad external artifact classification is not
    discharged by this finite classification.
-/

namespace IntvalpyKernel

namespace Stage5BridgeRole

/-- Finite tags for the four Stage 5 proof-carrying claims in scope. -/
inductive Stage5ClaimTag where
  | cythonBridge
  | stage5Reference
  | extractedEndpointOrder
  | exportedEndpointOrder
  deriving DecidableEq

/-- Declarable proof roles. Only `kernelConformanceProof` is forbidden here. -/
inductive ProofRole where
  | regressionBridge
  | referenceOracle
  | extractedMirror
  | exportedWitness
  | kernelConformanceProof
  deriving DecidableEq

/-- The declared role of each finite tag. -/
def roleOf : Stage5ClaimTag → ProofRole
  | .cythonBridge => .regressionBridge
  | .stage5Reference => .referenceOracle
  | .extractedEndpointOrder => .extractedMirror
  | .exportedEndpointOrder => .exportedWitness

/-- True only for a compiled kernel-conformance proof role. -/
def isKernelConformanceProof (role : ProofRole) : Bool :=
  match role with
  | .kernelConformanceProof => true
  | _ => false

/-- The Cython bridge and the Stage 5 reference mirror are not kernel proofs. -/
theorem stage5_bridge_claims_are_not_kernel_conformance_proofs
    (tag : Stage5ClaimTag)
    (h : tag = .cythonBridge ∨ tag = .stage5Reference) :
    isKernelConformanceProof (roleOf tag) = false := by
  cases h with
  | inl h => subst tag; rfl
  | inr h => subst tag; rfl

#print axioms IntvalpyKernel.Stage5BridgeRole.stage5_bridge_claims_are_not_kernel_conformance_proofs

end Stage5BridgeRole

end IntvalpyKernel
