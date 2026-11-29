# POST Stage 6: WP-6 rational-witness boundary scope

This document records the scoped WP-6 slice under the accepted boundary ADR
`LEVEL3_WP6_EXTERNAL_HYPOTHESES_ADR.md` (`6eef43e`). The envelope remains
`stage6`/`declared`. This is not a Level 3 declaration, not a strict GATE-3
pass, not a GATE-4 pass, not a C9 exit and not a C5 exit. C3/C4/C5/C9 remain
open.

## Claim, theorem and identity

- Bound claim: `kernel.rational_witness_role.v1`
- Lean theorem:
  `wp4_rational_witness_claims_are_not_unproved_transcendental_enclosures`
- Proof file: `kernel/RationalWitnessRole.lean`
- Python checker: `ip.check_rational_witness_role_proof`
- POST document: `proofs/POST_STAGE6_RATIONAL_WITNESS_ROLE.md`

The Lean theorem is a **finite role classification only**. It defines four tags
for the accepted WP-4 exp, log, cos and sin rational-witness claims, a finite
role enum, and proves that none of those four roles is
`unprovedTranscendentalEnclosure`. It proves **no** property of `Real.exp`,
`Real.log`, `Real.sin`, `Real.cos`, series remainders, Python checkers or
certificates. The soundness of each scoped enclosure lives in the four
independent WP-4 theorems already accepted. The single trusted axiom is
`propext`; there is no `sorry`, `admit`, `unsafe` or `axiom` declaration.

## Boundary change

`rational_enclosures_for_exp_log_sin_and_cos_are_sound` is removed from
`trusted_base_boundary_facts()['external_hypotheses']`. It is replaced by the
scoped declaration
`other_transcendental_paths_are_outside_machine_checked_kernel_scope`.

The replacement token is a **scope declaration, not a soundness proof**. It says
that transcendental paths outside the four scoped WP-4 rational-witness claims
are outside the machine-checked kernel decision path. The broad token is not
consulted as a fidelity assumption by the decision rule; acceptance is performed
by registered checkers that recompute facts from the exact normalized wire and
verify the canonical digest. The new checker verifies those live facts:

- `subject_claims` must be exactly the ordered quadruple
  `kernel.exp_rational_witness_enclosure.v1`,
  `kernel.log_artanh_tail_rational_witness_enclosure.v1`,
  `kernel.cos_rational_witness_enclosure.v1`,
  `kernel.sin_rational_witness_enclosure.v1`;
- `declared_checkers` must be exactly the ordered names
  `check_exp_rational_witness_enclosure_proof`,
  `check_log_artanh_tail_witness_enclosure_proof`,
  `check_cos_rational_witness_enclosure_proof`,
  `check_sin_rational_witness_enclosure_proof`;
- those claims must map, in live `_TRUSTED_BASE_CHECKERS`, to the exact
  corresponding callables, not wrappers or name matches;
- `declared_roles` must be exactly the finite recomputation from the subject
  claims: `exp_mathlib_bound`, `log_artanh_tail`, `cos_alternating_tail`,
  `sin_alternating_tail`; the forbidden role
  `unproved_transcendental_enclosure` never occurs;
- the narrowed token must be present and the broad token absent from the live
  boundary; the exact boundary tuple is not pinned here, so later WP slices may
  remove other hypotheses without breaking this claim;
- all ten inherited boundary non-claim tokens must remain excluded, including
  `machine_checked_transcendental_theorems`,
  `machine_checked_series_remainders`, `verified_libm_conformance` and
  `global_argument_reduction`;
- `declared_serialization` is not used here; digest binding is verified
  directly against `certificate.inputs_hash` and `canonical_digest(plain_inputs)`
  using the live function. No SHA-256 collision resistance is claimed.

Earlier POSTs and ADRs that say the hypothesis remains in force are historical
snapshots at their commits. Generated docs and the live boundary are updated by
this slice; those historical documents are not rewritten.

## Checker contract

The checker requires an exact built-in `Certificate`. The envelope and wire are
snapshotted once with `_plain_exact_builtin_envelope` and
`_plain_exact_builtin_wire`; subclasses of `dict`, `list`, `tuple`, `str`, `int`,
`bool` and `float` are rejected before digest comparison and fact
recomputation. The raw `proof.inputs` value must normalize to an exact built-in
`dict`. Envelope fields are checked strictly; unknown plain fields inside
`proof.inputs` are ignored; `is_certified` is never read. This checker has no
integer-valued mathematical fields and does not use `_outward_integer`.

The wire has three subject-specific fields (`subject_claims`,
`declared_checkers`, `declared_roles`) plus the five standard spec fields
(`theorem_name`, `external_hypotheses`, `checked_facts`, `excluded_claims`,
`conclusion`) required verbatim. The nine declared and recomputed facts are:

```text
subject_claims_parsed
declared_checkers_parsed
registered_checkers_match_claims
declared_roles_match_recomputation
boundary_scope_narrowed
transcendental_exclusions_preserved
exact_wire_normalized
canonical_digest_recomputed
rational_witness_role_holds
```

Guard order: exact envelope/wire normalization → canonical digest →
subject-claim parse → declared-checker parse → live registry mapping → role
recomputation → boundary scope → exclusion preservation → exact-wire/digest
facts → final conjunction. Only `rational_witness_role_holds` is the conjunction
of the previous eight facts. False, missing or mismatched facts are rejected.
The checker takes only the standard two arguments; no `native_attestation`
parameter and no new trusted-base dispatch branch is added. A certificate
declaring non-empty `external_hypotheses` while claiming machine-checked status
is rejected because the spec requires `external_hypotheses == ()` verbatim.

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

These are the inherited compiled-conformance set. The transcendental non-claims
most relevant to this slice are checked separately against the live boundary,
as described above. `external_hypotheses` is empty for the new theorem. The
global boundary now contains
`legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path` and
`other_transcendental_paths_are_outside_machine_checked_kernel_scope`.

## Scope boundary

- No theorem, claim, checker, digest, compiler flag, build script or native
  attestation channel from earlier WP-5/WP-4 slices is modified.
- No theorem about `Real.exp`, `Real.log`, `Real.sin` or `Real.cos` is added
  here; no claim is made about libm, compiled transcendental functions, C,
  Cython, LLVM, IEEE-754 rounding, `fenv`, hardware paths, global argument
  reduction, overflow/underflow policy, NaN/Infinity enclosure or general
  operator conformance.
- WP-6 steps 1–3 are narrowed here; C9 exit, strict GATE-3, GATE-4, Level 3 and
  compiled conformance remain deferred or blocked. D5 is deferred to WP-8 and
  D6 to WP-9.
- Manifest stays `stage6`/`declared`; freeze tag, toolchain pin and the five
  `ORACLE_NON_CLAIMS` are unchanged. One allowed bound claim is added
  (77→78). No push is authorized (D1).

## Excluded claims

`verified_compiled_kernel`, `IEEE_754_rounding`, `Cython_extension_conformance`,
`transcendental_operations`, `full_binary64_conformance`,
`compiled_fenv_conformance`, `out_of_range_overflow_enclosure`,
`stage5_extracted_kernel_implementation` and `extracted_c_binary_conformance`
are explicitly excluded. The live boundary additionally keeps the ten inherited
non-claim tokens excluded, verified by `transcendental_exclusions_preserved`.
