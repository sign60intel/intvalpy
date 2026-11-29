# POST Stage 6: Stage 5 wire-serialization boundary scope

This document records the fourth scoped WP-5 slice under the accepted D4 path
`extracted kernel with Python binding`. It follows the separately accepted ADR
`LEVEL3_WP5_PROOF_INPUTS_SERIALIZATION_ADR.md` (`88b0f28`). The envelope remains
`stage6`/`declared`. This is not a Level 3 declaration, not a strict GATE-3
pass, not a GATE-4 pass, and not a C5 exit. C5 remains open.

## Claim, theorem and identity

- Bound claim: `kernel.stage5_wire_serialization.v1`
- Lean theorem: `canonical_record_serialization_preserves_multiset`
- Proof file: `kernel/Stage5WireSerialization.lean`
- Python checker: `ip.check_stage5_wire_serialization_proof`
- POST document: `proofs/POST_STAGE6_WIRE_SERIALIZATION.md`

The Lean theorem is an **illustrative finite analogue only**. It models a
finite record as `List (Nat × Nat)`, canonicalizes it with `List.mergeSort` by
key, and proves that equal canonical forms contain the same field/value pairs
up to permutation. It supplies **no** encoding, decoding, extraction or checker
fact linking it to Python `canonical_digest`, JSON `sort_keys=True`, SHA-256 or
the trusted-base wire. It does **not** justify removing the broad serialization
hypothesis and does not prove arbitrary Python object fidelity, hash-collision
resistance, Cython, C, LLVM, IEEE-754, `fenv`, libm or compiled conformance.
The only trusted axioms are `propext` and `quot.sound`; there is no `sorry`,
`admit`, `unsafe` or `axiom` declaration.

## Boundary change

`proof_inputs_faithfully_serialize_the_mathematical_objects` is removed from
`trusted_base_boundary_facts()['external_hypotheses']`. It is replaced by the
scoped declaration
`legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path`.

The replacement token is a **scope declaration, not a fidelity proof**. It says
that legacy non-Stage-5 proof inputs are outside the Stage 5 kernel decision
path. No certificate decision consults the broad token as an external fidelity
assumption; acceptance is performed by registered checkers that recompute facts
from the exact normalized wire and verify the canonical digest. The new checker
verifies those live facts:

- `subject_claims` must be exactly the ordered triple
  `kernel.stage5_extracted_endpoint_order.v1`,
  `kernel.stage5_exported_endpoint_order.v1`,
  `kernel.stage5_bridge_role.v1`;
- `declared_checkers` must be exactly the ordered names
  `check_stage5_extracted_endpoint_order_proof`,
  `check_stage5_exported_endpoint_order_proof`,
  `check_stage5_bridge_role_proof`;
- those claims must map, in live `_TRUSTED_BASE_CHECKERS`, to the exact
  corresponding callables, not wrappers or name matches;
- the narrowed token must be present and the broad token absent from the live
  boundary; the exact boundary tuple is not pinned here, so WP-6 may remove
  other hypotheses without breaking this claim;
- `declared_serialization` must be exactly
  `exact_builtin_wire`, `canonical_json_digest`, `recomputed_facts`;
- `certificate.inputs_hash` must equal `canonical_digest(plain_inputs)` using
  the live function. This is binding verification only; no SHA-256 collision
  resistance is claimed.

Earlier POSTs and ADRs that say the broad hypothesis remains in force are
historical snapshots at their commits. Generated docs and the live boundary are
updated by this slice; those historical documents are not rewritten.

## Checker contract

The checker requires an exact built-in `Certificate`. The envelope and wire are
snapshotted once with `_plain_exact_builtin_envelope` and
`_plain_exact_builtin_wire`; subclasses of `dict`, `list`, `tuple`, `str`, `int`,
`bool` and `float` are rejected before digest comparison and fact
recomputation. The raw `proof.inputs` value must be an exact built-in `dict`.
Envelope fields are checked strictly; unknown plain fields inside
`proof.inputs` are ignored; `is_certified` is never read. This checker has no
integer-valued mathematical fields and does not use `_outward_integer`.

The wire has three subject-specific fields (`subject_claims`,
`declared_checkers`, `declared_serialization`) plus the five standard spec
fields (`theorem_name`, `external_hypotheses`, `checked_facts`,
`excluded_claims`, `conclusion`) required verbatim. The seven declared and
recomputed facts are:

```text
subject_claims_parsed
declared_checkers_parsed
registered_checkers_match_claims
boundary_scope_narrowed
exact_wire_normalized
canonical_digest_recomputed
stage5_serialization_scope_holds
```

Guard order: exact envelope/wire normalization → canonical digest →
subject-claim parse → declared-checker parse → live registry mapping → boundary
scope → exact-wire/digest facts → final conjunction. Only
`stage5_serialization_scope_holds` is the conjunction of the previous six
facts. False, missing or mismatched facts are rejected. The checker takes only
the standard two arguments; no `native_attestation` parameter and no new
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
contains `legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path`
and `rational_enclosures_for_exp_log_sin_and_cos_are_sound`.

## Scope boundary

- No theorem, claim, checker, digest, compiler flag, build script or native
  attestation channel from earlier WP-5 slices is modified.
- No claim is made about arbitrary Python objects, NumPy arrays, `Decimal`,
  `Fraction`, float subclasses, legacy checkers, SHA-256 collision resistance,
  generated C, compiler correctness, floating-point reassociation of a `double`
  path, Cython, LLVM, hardware `fenv`, libm, IEEE-754 rounding,
  overflow/underflow policy, NaN/Infinity enclosure or general operator
  conformance.
- WP-5 plan step 4 is narrowed here; the C5 exit and the broader compiled-link
  criteria remain deferred. D5 is deferred to WP-8 and D6 to WP-9.
- Manifest stays `stage6`/`declared`; freeze tag, toolchain pin and the five
  `ORACLE_NON_CLAIMS` are unchanged. One allowed bound claim is added
  (76→77). Level 3 is not declared. No push is authorized (D1).

## Excluded claims

`verified_compiled_kernel`, `IEEE_754_rounding`, `Cython_extension_conformance`,
`transcendental_operations`, `full_binary64_conformance`,
`compiled_fenv_conformance`, `out_of_range_overflow_enclosure`,
`stage5_extracted_kernel_implementation` and `extracted_c_binary_conformance`
are explicitly excluded.
