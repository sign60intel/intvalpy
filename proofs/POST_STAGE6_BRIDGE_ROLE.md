# POST Stage 6: Stage 5 bridge role boundary invariant

This document records the third scoped WP-5 slice under the accepted D4 path
`extracted kernel with Python binding`. It follows the separately accepted ADR
`LEVEL3_WP5_CYTHON_REGRESSION_HYPOTHESIS_ADR.md` (`f566d25`). The envelope
remains `stage6`/`declared`. This is not a Level 3 declaration, not a strict
GATE-3 pass, not a GATE-4 pass, and not a C5 exit. C5 remains open.

## Claim, theorem and identity

- Bound claim: `kernel.stage5_bridge_role.v1`
- Lean theorem: `stage5_bridge_claims_are_not_kernel_conformance_proofs`
- Proof file: `kernel/Stage5BridgeRole.lean`
- Python checker: `ip.check_stage5_bridge_role_proof`
- POST document: `proofs/POST_STAGE6_BRIDGE_ROLE.md`

The Lean theorem is a finite classification over four tags. For the tags of
`kernel.cython_conformance_bridge.v1` and
`kernel.stage5_reference_rounding.v1`, `roleOf` returns `regressionBridge` and
`referenceOracle`, and `isKernelConformanceProof` is false. The only trusted
axiom is `propext`; there is no `sorry`, `admit`, `unsafe` or `axiom`. The
theorem does **not** by itself prove anything about real Cython, C, LLVM,
generated C, compiler flags, a loaded binary, IEEE-754, `fenv`, libm, real
`double` or universal conformance.

## Boundary change

The former broad Cython regression-bridge external hypothesis is removed from
`trusted_base_boundary_facts()['external_hypotheses']`. No replacement external
hypothesis is added. The broad classification of real artifacts that token
asserted is **not** claimed here. Instead the new checker verifies the
decision-relevant invariant against the live trusted base:

- `subject_claims` must be exactly the ordered pair
  `kernel.cython_conformance_bridge.v1`,
  `kernel.stage5_reference_rounding.v1`;
- those claims must map, in `_TRUSTED_BASE_CHECKERS`, to the exact callables
  `check_kernel_bridge_proof` and `check_stage5_reference_proof`;
- `verified_compiled_kernel`, `full_binary64_conformance`,
  `compiled_fenv_conformance`, `stage5_extracted_kernel_implementation` and
  `extracted_c_binary_conformance` must remain in the boundary's
  `excluded_claims`;
- `declared_roles` must be exactly `regression_bridge`, `reference_oracle`, so
  neither claim can be declared `kernel_conformance_proof`.

The native-attestation dispatch remains keyed only to
`kernel.stage5_exported_endpoint_order.v1`. That is a scope statement about
unchanged code, not an additional checked fact in this slice.

## Checker contract

The checker requires an exact built-in `Certificate`. The envelope and wire are
snapshotted once with `_plain_exact_builtin_envelope` and
`_plain_exact_builtin_wire`; subclasses of `dict`, `list`, `tuple`, `str`, `int`,
`bool` and `float` are rejected before digest comparison and fact
recomputation. Envelope fields are checked strictly; unknown plain fields inside
`proof.inputs` are ignored; `is_certified` is never read. This checker has no
integer fields and does not use `_outward_integer`.

The two meaningful wire fields are `subject_claims` and `declared_roles`. Each
must be an exact `list` of exactly two exact `str` values. The six declared and
recomputed facts are:

```text
subject_claims_parsed
declared_roles_parsed
registered_checkers_match_roles
compiled_conformance_excluded
declared_roles_match_recomputation
stage5_bridge_role_holds
```

Guard order: exact envelope/wire normalization → canonical digest →
subject-claim parse → declared-role parse → live registry mapping → boundary
exclusions → role recomputation → final conjunction. Only
`stage5_bridge_role_holds` is the conjunction of the previous five facts.
False, missing or mismatched facts are rejected. The checker takes only the
standard two arguments; no `native_attestation` parameter and no new
trusted-base dispatch branch is added.

The new spec's `excluded_claims` is byte-identical to the preceding Stage 5
specs:

```text
verified_compiled_kernel
IEEE_754_rounding
Cython_extension_conformance
transcendental_operations
full_binary64_conformance
compiled_fenv_conformance
out_of_range_overflow_enclosure
stage5_extracted_kernel_implementation
extracted_c_binary_conformance
```

`external_hypotheses` is empty for the new theorem. The global boundary now
contains only `proof_inputs_faithfully_serialize_the_mathematical_objects` and
`rational_enclosures_for_exp_log_sin_and_cos_are_sound`.

## Scope boundary

- No theorem, claim, checker, digest, compiler flag, build script or native
  attestation channel from the earlier WP-5 slices is modified.
- `stage5_reference` and `kernel.cython_conformance_bridge.v1` remain a
  reference oracle and a regression bridge, not proof of compiled conformance.
- No generated C, compiler correctness, floating-point reassociation of a
  `double` path, Cython, LLVM, hardware `fenv`, libm, IEEE-754 rounding,
  overflow/underflow policy, NaN/Infinity enclosure or general operator
  conformance is claimed.
- WP-5 plan step 4 and the broader C5 exit remain deferred. D5 is deferred to
  WP-8 and D6 to WP-9.
- Manifest stays `stage6`/`declared`; freeze tag, toolchain pin and the five
  `ORACLE_NON_CLAIMS` are unchanged. One allowed bound claim is added
  (75→76). Level 3 is not declared. No push is authorized (D1).

## Excluded claims

`verified_compiled_kernel`, `IEEE_754_rounding`, `Cython_extension_conformance`,
`transcendental_operations`, `full_binary64_conformance`,
`compiled_fenv_conformance`, `out_of_range_overflow_enclosure`,
`stage5_extracted_kernel_implementation` and `extracted_c_binary_conformance`
are explicitly excluded.
