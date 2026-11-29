# ADR: WP-6 — narrow the remaining transcendental external hypothesis to scoped WP-4 rational-witness roles

Status: `ADR_ACCEPTED` (2026-11-29). Independent fresh-context review returned
`ADR_ACCEPTED_WITH_P2` with P0/P1 = 0; all four P2 findings were closed before
this commit: full live boundary exclusion coverage in rule 6, explicit note that
the nine spec-local tokens are the inherited compiled-conformance set, explicit
C9 deferral rationale, and explicit cumulative WP-6 step 1 accounting. It
follows WP-5 ADRs
`3746759`, `7ed581f`, `da93547`, `f566d25`, `88b0f28` and proof slices
`0d00a60`, `b54562a`, `9027519`, `6bfe586`. It does not close C3/C4/C5/C9,
does not pass strict GATE-3 or GATE-4, does not declare Level 3, does not
authorize proof code, and does not touch the WP-5 Stage 5 boundary slices.

## 1. Decision

WP-6 step 1 is satisfied cumulatively: of the three original boundary
hypotheses, the Cython-regression one was removed by accepted ADR `f566d25`
and the proof-input-serialization one by accepted ADR `88b0f28`; the surviving
WP-5 legacy scope token
`legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path` is
deliberately unchanged. This ADR addresses step 2 for the only remaining active
external hypothesis in `_TRUSTED_BASE_BOUNDARY`:

- remove `rational_enclosures_for_exp_log_sin_and_cos_are_sound` from
  `trusted_base_boundary_facts()['external_hypotheses']`;
- add one narrower boundary token
  `other_transcendental_paths_are_outside_machine_checked_kernel_scope`;
- add one proof-backed slice whose checker binds the four already accepted
  WP-4 rational-witness claims to their exact registered checkers, verifies
  that the broad token is absent and the scope token is present, and verifies
  that the broad transcendental/non-claim exclusions remain in force.

The replacement token is a **scope declaration, not a soundness proof**: it says
that transcendental paths outside the four scoped WP-4 rational-witness claims
are outside the machine-checked kernel decision path. It makes no claim about
those other paths.

The four bound claims are:

```text
kernel.exp_rational_witness_enclosure.v1
kernel.log_artanh_tail_rational_witness_enclosure.v1
kernel.cos_rational_witness_enclosure.v1
kernel.sin_rational_witness_enclosure.v1
```

The removal of the broad hypothesis is justified by the following live facts,
not by the new finite theorem: (a) each of the four functions already has an
accepted machine-checked theorem and a proof-carrying checker in the trusted
base; (b) the decision rule `check_certificate_by_trusted_base` does not use
`external_hypotheses` as a fidelity assumption; (c) the new checker makes the
relevant registry, boundary and exclusion facts explicit and fails if they
drift. The broad hypothesis is not replaced by a stronger blanket claim about
transcendental functions.

The slice adds exactly one theorem, one claim, one checker, one POST and one
focused test file:

- theorem: `wp4_rational_witness_claims_are_not_unproved_transcendental_enclosures`;
- claim: `kernel.rational_witness_role.v1` (no `verified` token);
- Lean file: `proofs/kernel/RationalWitnessRole.lean`;
- checker: `ip.check_rational_witness_role_proof`;
- fact helpers: `ip.rational_witness_role_spec_facts`,
  `ip.rational_witness_role_facts`;
- POST: `proofs/POST_STAGE6_RATIONAL_WITNESS_ROLE.md`;
- focused tests: `test/test_rational_witness_role.py`.

## 2. Formal theorem — finite role classification only

`proofs/kernel/RationalWitnessRole.lean` imports no Mathlib and defines four
finite tags (`expMathlibBound`, `logArtanhTail`, `cosAlternatingTail`,
`sinAlternatingTail`), a finite role enum containing exactly those four scoped
roles plus `unprovedTranscendentalEnclosure`, a total `roleOf` mapping, and a
boolean predicate `isUnprovedTranscendentalEnclosure`. The theorem is:

```lean
theorem wp4_rational_witness_claims_are_not_unproved_transcendental_enclosures
    (tag : RationalWitnessTag) :
    isUnprovedTranscendentalEnclosure (roleOf tag) = false := by
  cases tag <;> rfl
```

This theorem is a **finite role classification only**. It does not prove any
property of `Real.exp`, `Real.log`, `Real.sin`, `Real.cos`, series remainders,
Mathlib bounds, Python checkers or certificates. The soundness of each scoped
enclosure is proved by the four independent WP-4 theorems already accepted;
this theorem merely records that none of their finite roles is classified as an
unproved transcendental enclosure. It supplies no justification for removing
the broad hypothesis by itself. A pinned probe must type-check with only
already-allowed axioms; no `sorry`, `admit`, `unsafe` or `axiom` declaration and
no `+native` is allowed. A pinned probe type-checks with the single allowed
axiom `[propext]`, matching the existing bridge-role slice. The Lean header,
POST, docs and tests must state this division of labour explicitly.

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
subject_claims     exact list of exact str, ordered exactly:
                   [kernel.exp_rational_witness_enclosure.v1,
                    kernel.log_artanh_tail_rational_witness_enclosure.v1,
                    kernel.cos_rational_witness_enclosure.v1,
                    kernel.sin_rational_witness_enclosure.v1]
declared_checkers  exact list of exact str, ordered exactly:
                   [check_exp_rational_witness_enclosure_proof,
                    check_log_artanh_tail_witness_enclosure_proof,
                    check_cos_rational_witness_enclosure_proof,
                    check_sin_rational_witness_enclosure_proof]
declared_roles     exact list of exact str, ordered exactly:
                   [exp_mathlib_bound,
                    log_artanh_tail,
                    cos_alternating_tail,
                    sin_alternating_tail]
```

The new spec declares exactly these nine `checked_facts`, each required to be
exactly `True` and each recomputed from the wire plus the live trusted base:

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

Recomputation rules:

1. `subject_claims_parsed` is true only for the exact ordered quadruple of real
   claim IDs above. No bare or shortened tag is accepted.
2. `declared_checkers_parsed` is true only for the exact ordered quadruple of
   declared checker names above.
3. `registered_checkers_match_claims` is true only when, in the live
   `_TRUSTED_BASE_CHECKERS`, each subject claim maps to the exact corresponding
   callable: `check_exp_rational_witness_enclosure_proof`,
   `check_log_artanh_tail_witness_enclosure_proof`,
   `check_cos_rational_witness_enclosure_proof` and
   `check_sin_rational_witness_enclosure_proof`. A wrapper, a name match or a
   different callable cannot satisfy this.
4. `declared_roles_match_recomputation` is true only when `declared_roles`
   equals the exact finite recomputation from `subject_claims` and no forbidden
   role `unproved_transcendental_enclosure` occurs.
5. `boundary_scope_narrowed` is true only when the live boundary's
   `external_hypotheses` contain
   `other_transcendental_paths_are_outside_machine_checked_kernel_scope` and do
   **not** contain
   `rational_enclosures_for_exp_log_sin_and_cos_are_sound`. The exact boundary
   tuple is not pinned, so later WP slices may change other hypotheses without
   breaking this claim.
6. `transcendental_exclusions_preserved` is true only when the live boundary
   `excluded_claims` still contain all ten inherited non-claim tokens:
   `machine_checked_transcendental_theorems`, `verified_compiled_kernel`,
   `solver_decides_its_own_acceptance`, `full_binary64_conformance`,
   `compiled_fenv_conformance`, `machine_checked_series_remainders`,
   `verified_libm_conformance`, `global_argument_reduction`,
   `stage5_extracted_kernel_implementation` and
   `extracted_c_binary_conformance`.
7. `exact_wire_normalized` is true only when the raw `proof.inputs` value is an
   exact built-in `dict` and `_plain_exact_builtin_wire` produced the plain wire
   used for every subsequent comparison.
8. `canonical_digest_recomputed` is true only when
   `certificate.inputs_hash == canonical_digest(plain_inputs)` using the live
   function. This is binding verification only; no SHA-256 collision
   resistance is claimed.
9. `rational_witness_role_holds` is the conjunction of the previous eight
   facts. It contains no theorem-to-Python soundness link.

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

These nine are the compiled-conformance set inherited from WP-5; they are
kept byte-identical for continuity. The transcendental non-claims most relevant
to this role slice — `machine_checked_transcendental_theorems`,
`machine_checked_series_remainders`, `verified_libm_conformance` and
`global_argument_reduction` — are enforced separately by rule 6 against the
live boundary, not by this spec-local excluded list.

`external_hypotheses` is empty for the new spec. The checker takes only the
standard two arguments `(certificate, expected_inputs_hash=None)`. No
`native_attestation` parameter and no new trusted-base dispatch branch is
added. Guard order: exact envelope/wire normalization → canonical digest →
subject-claim parse → declared-checker parse → live registry mapping → role
recomputation → boundary scope → exclusion preservation → exact-wire/digest
facts → final conjunction. Non-plain values reject before digest comparison
and fact recomputation.

WP-6 step 3 is covered by the focused contract: a certificate declaring
non-empty `external_hypotheses` while claiming machine-checked status is
rejected because the new spec requires `external_hypotheses == ()` verbatim.

## 4. Why this is an honest narrowing

The removed token asserted a blanket soundness assumption for rational
enclosures of exp, log, sin and cos. This slice does not prove that blanket
statement and does not claim that all transcendental code paths are sound. It
removes the token because the four scoped WP-4 theorems already provide
machine-checked enclosures for exactly the finite contracts represented by the
four registered claims, and because no decision consults the broad token as a
fidelity assumption. The new checker binds those four live claims, their exact
checkers, their finite roles and the preserved exclusions; it fails loudly if
the registry, boundary or exclusions drift. The remaining scope token records
that every other transcendental path is outside the machine-checked kernel
decision path.

Earlier POSTs and ADRs that say the hypothesis remains in force are historical
snapshots at their respective commits. This slice does not rewrite them; it
supersedes their boundary statement going forward. Generated docs and the live
boundary are updated.

## 5. Scope and protected boundaries

- No change to any existing theorem, claim, checker, digest, compiler flag,
  build script, `STAGE5_NATIVE_BUILD_PIN`, `Stage5NativeAttestation` or
  `check_certificate_by_trusted_base` dispatch logic.
- Add the Lean root `kernel.RationalWitnessRole` to `proofs/lakefile.toml`.
- Add one registry entry with bound claim `kernel.rational_witness_role.v1`,
  proof file `kernel/RationalWitnessRole.lean`, `external_hypotheses: []`, the
  nine excluded tokens above and trusted axioms `["propext"]`.
- Raise `proofs/toolchain.json` allowed bound claims from 77 to 78 without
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
- Expected generated counts: 83 theorems, 81 proof files, 78 allowed bound
  claims.
- C3/C4/C5/C9 remain open; strict GATE-3 remains `BLOCKER`; GATE-4 is not
  passed; Level 3 is not declared; no push is authorized (D1). C9 closure is
  explicitly deferred: this slice narrows the last active hypothesis but does
  not commit `CURRENT_DESC.md` or supply the remaining gate/CI evidence that
  WP-6 exit requires (`GAP_LEVEL3_PLAN.md:278-281`).

## 6. Focused test contract

Positive tests: exact subject claims, exact checker names and exact role tags
are accepted by both the direct checker and
`check_certificate_by_trusted_base`, with and without `expected_inputs_hash`;
unknown plain fields are ignored; the Lean file contains no forbidden token and
states that the theorem is only a finite role classification.

Negative tests: wrong, shortened or reordered subject claims/checkers/roles;
a live registry entry replaced by a wrapper, a name-only stand-in or a wrong
callable (scoped patch); removal of the narrowed boundary token; reintroduction
of the broad token; removal of any preserved excluded token; stale hash;
foreign certificate claim/version; a declared non-empty `external_hypotheses`
with machine-checked status; exact-`str`/`list`/`dict` violations including
subclasses with overridden equality; stateful envelope objects; unknown
non-plain fields; any `is_certified` influence; any attestation-based bypass;
copied public pin fields substituting for the checked invariant. Integration
tests must still show compiled-conformance tokens excluded and the four subject
claims registered to their exact checkers.

## 7. Risks and mitigations

- **Risk:** the finite theorem is misread as proof of transcendental soundness
  or as the reason for removing the broad token. **Mitigation:** Lean header,
  ADR, POST, docs and tests state that it is a finite role classification with
  no soundness content; removal is justified solely by the four accepted WP-4
  theorems plus the live-boundary/dispatch/recompute argument.
- **Risk:** removing the broad token accidentally widens trust to unproved
  transcendental paths. **Mitigation:** the boundary keeps an explicit scope
  declaration and the checker verifies that broad transcendental/non-claim
  exclusions remain in force; no legacy checker registration is broadened.
- **Risk:** trusted-base dispatch regresses. **Mitigation:** no dispatch change;
  direct/trusted-base parity and existing trusted-base/WP-4 suites are retained.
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
