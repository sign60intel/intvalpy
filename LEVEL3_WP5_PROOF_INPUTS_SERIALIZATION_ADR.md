# ADR: WP-5 — narrow the proof-input serialization hypothesis to the Stage 5 exact-wire boundary

Status: `ADR_ACCEPTED` (2026-11-29). Independent fresh-context review returned
`ADR_ACCEPTED_WITH_P2` with P0/P1 = 0; the single P2 wording clarification about
the broad token versus the checked replacement token was applied before this
commit. Accepted after ADRs `3746759` (D4), `7ed581f` (extracted endpoint
order), `da93547` (attested native witness), `f566d25` (regression-bridge
boundary), and the three proof slices `0d00a60`, `b54562a`, `9027519`, and
committed separately before any proof code. It does not close C5, GATE-3,
GATE-4 or Level 3, does not authorize proof code by itself, and does not touch
the other external hypothesis
`rational_enclosures_for_exp_log_sin_and_cos_are_sound`.

## 1. Decision

Implement WP-5 step 4 (`GAP_LEVEL3_PLAN.md:256`) as an **explicit narrowing**,
not as a global proof of serialization:

- remove the broad token
  `proof_inputs_faithfully_serialize_the_mathematical_objects` from
  `trusted_base_boundary_facts()['external_hypotheses']`;
- add one narrower boundary token
  `legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path`;
- add one proof-backed slice whose checker verifies, against the live trusted
  base, the decision-relevant serialization contract for the three Stage 5
  kernel proof-carrying claims that already use exact built-in wire values:
  `kernel.stage5_extracted_endpoint_order.v1`,
  `kernel.stage5_exported_endpoint_order.v1` and
  `kernel.stage5_bridge_role.v1`.

The narrowed token is a **scope declaration, not a fidelity proof**: it says
that legacy non-Stage-5 proof inputs are outside the Stage 5 kernel decision
path. It does not assert that those legacy inputs are faithful or unfaithful.

No claim is made about arbitrary Python objects, NumPy arrays, `Decimal`,
`Fraction`, float subclasses, heterogeneous legacy checkers, SHA-256 collision
resistance, Cython, C, LLVM, generated C, compiler flags, a loaded binary,
IEEE-754, `fenv`, libm or universal conformance. No certificate decision
consults the *broad* token as an external fidelity assumption; the replacement
token is checked as a live boundary fact, not assumed as proof of serialization
fidelity. Certificate acceptance depends on the exact normalized wire, the
canonical digest computed from that wire, and facts recomputed by the
registered checker. That live-boundary/dispatch/recompute argument is the sole
justification for the removal. C5 stays open and `verified_compiled_kernel`
remains excluded until WP-9.

The slice adds exactly one theorem, one claim, one checker, one POST and one
focused test file:

- theorem: `canonical_record_serialization_preserves_multiset`;
- claim: `kernel.stage5_wire_serialization.v1` (no `verified` token);
- Lean file: `proofs/kernel/Stage5WireSerialization.lean`;
- checker: `ip.check_stage5_wire_serialization_proof`;
- fact helpers: `ip.stage5_wire_serialization_spec_facts`,
  `ip.stage5_wire_serialization_facts`;
- POST: `proofs/POST_STAGE6_WIRE_SERIALIZATION.md`;
- focused tests: `test/test_stage5_wire_serialization.py`.

## 2. Formal theorem — illustrative finite analogue only

`proofs/kernel/Stage5WireSerialization.lean` imports Mathlib only for
`List.mergeSort`; it models a finite record as a list of `(Nat × Nat)` field
pairs and defines:

```lean
def canonicalRecord (xs : List (Nat × Nat)) : List (Nat × Nat) :=
  xs.mergeSort (fun a b => a.1 ≤ b.1)
```

The theorem is:

```lean
theorem canonical_record_serialization_preserves_multiset
    (xs ys : List (Nat × Nat))
    (h : canonicalRecord xs = canonicalRecord ys) :
    xs.Perm ys
```

The proof composes `List.mergeSort_perm` for `xs` and `ys` with the equality of
canonical forms. A pinned probe type-checks with trusted axioms `[propext,
Quot.sound]`, both already allowed by `proofs/toolchain.json` and recorded in
lowercase as `propext` / `quot.sound` in registry/manifest. No `sorry`, `admit`,
`unsafe`, `axiom` declaration or `+native` is allowed.

This theorem is an **illustrative finite analogue**: it shows one toy model in
which canonical ordering preserves the multiset of field/value pairs. It is
**not** connected by any proved encoding, decoding, extraction or checker fact
to Python `canonical_digest`, JSON `sort_keys=True`, SHA-256 or the wire used by
the trusted base. It does **not** justify removing the broad hypothesis and
must not be presented as a proof of serialization fidelity. The Python checker
below supplies the live registry/boundary/digest link; the Lean theorem remains
a finite illustration with explicit non-claims. The Lean header, POST, docs and
tests must state this division of labour explicitly.

## 3. Checker contract

The checker follows the established exact-builtin wire discipline. The
certificate must be an exact built-in `Certificate`; envelope and
`proof.inputs` are snapshotted once with `_plain_exact_builtin_envelope` and
`_plain_exact_builtin_wire`. Subclasses of `dict`, `list`, `tuple`, `str`, `int`,
`bool` and `float` are rejected before digest comparison and fact
recomputation. Unknown plain fields are ignored; `is_certified` is never read.
This checker has no integer-valued mathematical fields, so no
`_outward_integer` path is used.

The wire has three new subject-specific fields, plus the five standard spec
fields (`theorem_name`, `external_hypotheses`, `checked_facts`,
`excluded_claims`, `conclusion`) required verbatim by
`_check_declared_core_contract_fields`:

```text
subject_claims         exact list of exact str, ordered exactly:
                       [kernel.stage5_extracted_endpoint_order.v1,
                        kernel.stage5_exported_endpoint_order.v1,
                        kernel.stage5_bridge_role.v1]
declared_checkers      exact list of exact str, ordered exactly:
                       [check_stage5_extracted_endpoint_order_proof,
                        check_stage5_exported_endpoint_order_proof,
                        check_stage5_bridge_role_proof]
declared_serialization exact list of exact str, ordered exactly:
                       [exact_builtin_wire,
                        canonical_json_digest,
                        recomputed_facts]
```

The new spec declares exactly these seven `checked_facts`, each required to be
exactly `True` and each recomputed from the wire plus the live trusted base:

```text
subject_claims_parsed
declared_checkers_parsed
registered_checkers_match_claims
boundary_scope_narrowed
exact_wire_normalized
canonical_digest_recomputed
stage5_serialization_scope_holds
```

Recomputation rules:

1. `subject_claims_parsed` is true only for the exact ordered triple of real
   claim IDs above. No bare or shortened tag is accepted.
2. `declared_checkers_parsed` is true only for the exact ordered triple of
   declared checker names above.
3. `registered_checkers_match_claims` is true only when, in the live
   `_TRUSTED_BASE_CHECKERS`, each subject claim maps to the exact corresponding
   callable: `check_stage5_extracted_endpoint_order_proof`,
   `check_stage5_exported_endpoint_order_proof` and
   `check_stage5_bridge_role_proof`. A callable subclass, a wrapper or a name
   match alone cannot satisfy this.
4. `boundary_scope_narrowed` is true only when the live boundary's
   `external_hypotheses` contain
   `legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path` and
   do **not** contain
   `proof_inputs_faithfully_serialize_the_mathematical_objects`. This is an
   intentional bounded check: the exact boundary tuple is not pinned here, so
   WP-6 may remove other hypotheses without breaking this claim. A scoped patch
   removing the narrowed token or reintroducing the broad token must make the
   fact false.
5. `exact_wire_normalized` is true only when the raw `proof.inputs` value is an
   exact built-in `dict` and `_plain_exact_builtin_wire` has produced the plain
   wire used for every subsequent comparison.
6. `canonical_digest_recomputed` is true only when
   `certificate.inputs_hash == canonical_digest(plain_inputs)` using the live
   `canonical_digest` function. This is binding verification only; no
   cryptographic collision-resistance property is claimed.
7. `stage5_serialization_scope_holds` is the conjunction of the previous six
   facts. It contains no theorem-to-Python link.

The new spec's own `excluded_claims` is exactly the following nine tokens,
byte-identical in spec, registry, manifest, generated docs and POST:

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

`external_hypotheses` is empty for the new spec. The checker takes only the
standard two arguments `(certificate, expected_inputs_hash=None)`. No
`native_attestation` parameter and no new trusted-base dispatch branch is
added. Guard order: exact envelope/wire normalization → canonical digest →
subject-claim parse → declared-checker parse → live registry mapping → boundary
scope → exact-wire/digest facts → final conjunction. Non-plain values reject
before digest comparison and fact recomputation.

## 4. Why this is an honest narrowing

The removed token asserted a blanket correspondence between Python proof
inputs and arbitrary mathematical objects. This slice does not prove that
blanket statement. It removes the broad token because no certificate decision
consults it as an external fidelity assumption: certificate acceptance is
performed by registered checkers that recompute facts from the normalized wire
and check the canonical digest. The replacement token is checked as a live
boundary fact, not assumed as proof of serialization fidelity. The new checker
makes the relevant Stage 5 boundary facts explicit and fails if the narrowed
token is removed, the broad token is reintroduced, or a subject-checker
registration drifts. The narrowed token records the remaining scope gap for
legacy non-Stage-5 inputs. The finite Lean theorem is only an illustrative
analogue and supplies no justification for the removal.

This narrows WP-5 step 4 but does not close C5. The machine-checked link to the
actually executed compiled artifact remains the canonical claims
`kernel.stage5_extracted_endpoint_order.v1` and
`kernel.stage5_exported_endpoint_order.v1` plus the attested native witness
slice; `verified_compiled_kernel` stays excluded until WP-9.

Older documents that still say the broad hypothesis remains in force —
`proofs/POST_STAGE6_BRIDGE_ROLE.md`,
`proofs/POST_STAGE6_EXTRACTED_ENDPOINT_ORDER.md` and
`LEVEL3_WP5_EXPORTED_NATIVE_WITNESS_ADR.md` — are historical snapshots at their
respective commits. This slice does not rewrite them; it supersedes their
boundary statement going forward. Generated docs and the live boundary are
updated.

## 5. Scope and protected boundaries

- No change to any existing theorem, claim, checker, digest, compiler flag,
  build script, `STAGE5_NATIVE_BUILD_PIN`, `Stage5NativeAttestation` or
  `check_certificate_by_trusted_base` dispatch logic.
- Add the Lean root `kernel.Stage5WireSerialization` to `proofs/lakefile.toml`.
- Add one registry entry with bound claim `kernel.stage5_wire_serialization.v1`,
  proof file `kernel/Stage5WireSerialization.lean`, `external_hypotheses: []`,
  the nine excluded tokens above and trusted axioms `propext`, `quot.sound`.
- Raise `proofs/toolchain.json` allowed bound claims from 76 to 77 without
  touching pin fields.
- Regenerate `proofs/theorem_manifest.json` and `doc/src/proof_specs.rst`; add
  the new spec section to `doc/generate_proof_specs.py`.
- Add the new claim, spec helpers and checker to the `__all__` tuple in
  `intvalpy/kernel/proof_carrying.py` and to `intvalpy/kernel/__init__.py`.
- Add the new claim to `_TRUSTED_BASE_CHECKERS`, replace the broad token with
  the narrowed token in `_TRUSTED_BASE_BOUNDARY['external_hypotheses']` only,
  and leave all excluded claims unchanged.
- Update the hardcoded sets and boundary assertions in
  `test/test_trusted_base.py`, `test/test_stage5_integration.py`,
  `test/test_stage5_bridge_role.py`, `test/test_generated_proof_specs.py`,
  `test/test_theorem_manifest.py`, `test/test_stage5_oracle_properties.py` and
  `test/test_stage5_regression_oracle.py` so no stale broad-token assertion
  remains and the new claim/proof file is accounted for.
- Manifest remains `stage6` / `declared`; freeze tag, toolchain pin and the five
  `ORACLE_NON_CLAIMS` are untouched. No new identifier contains `verified`.
- Expected generated counts: 82 theorems, 80 proof files, 77 allowed bound
  claims.
- C3/C4/C5 remain open; strict GATE-3 remains `BLOCKER`; GATE-4 is not passed;
  Level 3 is not declared; no push is authorized (D1).

## 6. Focused test contract

Positive tests: exact subject claims, exact checker names and exact
serialization tags are accepted by both the direct checker and
`check_certificate_by_trusted_base`, with and without `expected_inputs_hash`;
unknown plain fields are ignored; the Lean file contains no forbidden token and
states that the theorem is only a finite illustrative analogue.

Negative tests: wrong, shortened or reordered subject claims; wrong or
reordered checker names; a live registry entry replaced by a wrapper or wrong
callable (scoped patch); removal of the narrowed boundary token; reintroduction
of the broad token; stale hash; foreign certificate claim/version;
exact-`str`/`list`/`dict` violations including subclasses with overridden
equality; stateful envelope objects; unknown non-plain fields; any
`is_certified` influence; any attestation-based bypass; copied public pin
fields substituting for the checked invariant. Integration tests must still
show compiled-conformance tokens excluded and the three subject claims
registered to their exact checkers.

## 7. Risks and mitigations

- **Risk:** the finite theorem is misread as proof of arbitrary serialization
  or as the reason for removing the broad token. **Mitigation:** Lean header,
  ADR, POST, docs and tests state that it is a finite illustrative `List`
  multiset lemma with no proved link to `canonical_digest`/Python wire; removal
  is justified solely by the live-boundary/dispatch/recompute argument.
- **Risk:** removing the broad token accidentally widens trust to legacy
  checkers. **Mitigation:** the boundary keeps an explicit scope declaration
  placing non-Stage-5 legacy inputs outside the Stage 5 kernel decision path;
  no legacy checker registration is broadened.
- **Risk:** trusted-base dispatch regresses. **Mitigation:** no dispatch change;
  direct/trusted-base parity and existing trusted-base/Stage 5 suites are
  retained.
- **Risk:** stale generated artifacts. **Mitigation:** regenerate docs and
  manifest, run both `--check` commands, and commit them in the same slice.

## 8. Acceptance criteria

An independent fresh-context review must return `ADR_ACCEPTED` with P0/P1/P2 =
0, or with all findings closed and re-reviewed, before any proof code is
written. Only then is this ADR committed separately. The proof-code commit must
contain exactly the theorem/claim/checker/POST/focused tests plus the lakefile,
registry, toolchain, manifest, docs generator, generated docs, `__all__`,
kernel `__init__`, boundary and integration test changes listed in §5, and must
be followed by a fresh `AUDIT_CLEAN` report left outside the commit.
Verification must include pinned `lake build IntvalpyKernel`, both `--check`
commands, a wheel-based `unittest discover` from `/tmp/opencode` with
`INTVALPY_SOURCE_ROOT=/home/serg/WORK/intvalpy`,
`INTVALPY_STAGE5_REFERENCE_LIBRARY=/tmp/opencode/libstage5_adr.so` and pinned
Lean on `PATH`, `git diff --check`, removal of `build/` and
`intvalpy/kernel/interval_arithmetics.cpp`, and confirmation that audit
artifacts and `CURRENT_DESC.md` are untracked. Push remains unauthorized by D1.
