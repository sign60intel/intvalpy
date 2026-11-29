# ADR: WP-5 — replace the broad Cython regression-bridge hypothesis with a runtime-checked boundary invariant

Status: `ADR_ACCEPTED` (2026-11-29). Independent fresh-context review returned
`ADR_ACCEPTED_WITH_P2` with P0/P1 = 0; the single P2 wording clarification
about the native-attestation scope statement was applied before this commit.
Accepted after the D4 ADR `3746759` and the two WP-5 slices `0d00a60` and
`b54562a`, and committed separately before any proof code. It implements WP-5
step 3 (`GAP_LEVEL3_PLAN.md:254`) by **narrowing and replacing** the old
external assumption with a machine-checked trusted-base invariant. It does
**not** close C5, GATE-3, GATE-4 or Level 3 and does not touch the other
external hypothesis
`proof_inputs_faithfully_serialize_the_mathematical_objects`.

## 1. Decision

Remove the broad token
`cython_conformance_is_a_regression_bridge_not_a_kernel_proof` from
`trusted_base_boundary_facts()['external_hypotheses']`. Do **not** replace it
with another external hypothesis. Instead add one proof-backed slice whose
checker verifies, against the live trusted base, the narrower invariant that
actually governs certificate decisions:

- the exact registered claims `kernel.cython_conformance_bridge.v1` and
  `kernel.stage5_reference_rounding.v1` are mapped to the reference/regression
  checkers `check_kernel_bridge_proof` and `check_stage5_reference_proof`, not
  to any compiled-conformance checker;
- the compiled-conformance exclusions `verified_compiled_kernel`,
  `full_binary64_conformance`, `compiled_fenv_conformance`,
  `stage5_extracted_kernel_implementation` and
  `extracted_c_binary_conformance` remain in the trusted-base boundary;
- a certificate cannot declare either of them as `kernel_conformance_proof`.

The unchanged native-attestation dispatch is keyed only to
`kernel.stage5_exported_endpoint_order.v1`; the two subject claims are not
routed through it. That is a scope statement about unchanged code, not an
additional checked fact in this slice.

This is a governance narrowing, not a proof of Cython, C, LLVM, IEEE-754,
`fenv`, libm or universal conformance. The old token asserted a classification
of real artifacts; that classification is **not** claimed here. The new slice
checks the trusted-base registration and exclusion facts on which decisions
actually depend. C5 remains open and the canonical extracted/native claims stay
unchanged.

The slice adds exactly one theorem, one claim, one checker, one POST and one
focused test file:

- theorem: `stage5_bridge_claims_are_not_kernel_conformance_proofs`;
- claim: `kernel.stage5_bridge_role.v1` (no `verified` token);
- Lean file: `proofs/kernel/Stage5BridgeRole.lean`;
- checker: `ip.check_stage5_bridge_role_proof`;
- fact helpers: `ip.stage5_bridge_role_spec_facts`,
  `ip.stage5_bridge_role_facts`;
- POST: `proofs/POST_STAGE6_BRIDGE_ROLE.md`;
- focused tests: `test/test_stage5_bridge_role.py`.

No executable code, build script, compiler flag, generated C digest,
shared-library digest, `STAGE5_NATIVE_BUILD_PIN` or attestation channel is
changed. No claim is promoted to compiled conformance.

## 2. Formal theorem

`proofs/kernel/Stage5BridgeRole.lean` is core-only and imports no Mathlib. It
defines finite inductive tags named for the two real subject claims and the two
already proved extracted claims:

```lean
inductive Stage5ClaimTag where
  | cythonBridge
  | stage5Reference
  | extractedEndpointOrder
  | exportedEndpointOrder

inductive ProofRole where
  | regressionBridge
  | referenceOracle
  | extractedMirror
  | exportedWitness
  | kernelConformanceProof
```

`roleOf` maps the four tags to their declared roles, and
`isKernelConformanceProof` is `true` only for `kernelConformanceProof`. The
theorem is:

```lean
theorem stage5_bridge_claims_are_not_kernel_conformance_proofs
    (tag : Stage5ClaimTag)
    (h : tag = .cythonBridge ∨ tag = .stage5Reference) :
    isKernelConformanceProof (roleOf tag) = false
```

A pinned `lake env lean` probe type-checks with trusted axioms `[propext]`,
well inside the allowed `propext` / `Classical.choice` / `Quot.sound` subset.
This theorem is only the finite role counterpart; it does **not** by itself
discharge the removed governance assumption. The Python checker below binds the
tags to the real registered claim IDs and verifies the live registry and
boundary invariants. The Lean header, POST, docs and tests must state this
division of labour explicitly. No `sorry`, `admit`, `unsafe`, `axiom` or
`+native` is allowed.

## 3. Checker contract

The checker follows the exact-builtin wire discipline of the preceding Stage 5
slices. The certificate must be an exact built-in `Certificate`; envelope and
`proof.inputs` are snapshotted once with `_plain_exact_builtin_envelope` and
`_plain_exact_builtin_wire`. Subclasses of `dict`, `list`, `tuple`, `str`, `int`,
`bool` and `float` are rejected before digest comparison and fact
recomputation. Unknown plain fields are ignored; `is_certified` is never read.
This checker has no integer fields, so no `_outward_integer` path is used.

The wire has exactly two meaningful fields:

```text
subject_claims   exact list of exact str, ordered exactly
                 [kernel.cython_conformance_bridge.v1,
                  kernel.stage5_reference_rounding.v1]
declared_roles   exact list of exact str, ordered exactly
                 [regression_bridge, reference_oracle]
```

The new spec declares exactly these six `checked_facts`, each required to be
exactly `True` and each recomputed from the wire plus the live trusted base:

```text
subject_claims_parsed
declared_roles_parsed
registered_checkers_match_roles
compiled_conformance_excluded
declared_roles_match_recomputation
stage5_bridge_role_holds
```

Recomputation rules:

1. `subject_claims_parsed` is true only for the exact ordered pair of real
   claim IDs above. No bare or shortened tag is accepted as a substitute.
2. `declared_roles_parsed` is true only for the exact ordered pair
   `[regression_bridge, reference_oracle]`.
3. `registered_checkers_match_roles` is true only when, in the live
   `_TRUSTED_BASE_CHECKERS`, `kernel.cython_conformance_bridge.v1` maps to the
   `check_kernel_bridge_proof` callable and
   `kernel.stage5_reference_rounding.v1` maps to the
   `check_stage5_reference_proof` callable. A callable subclass, a wrapper or a
   conformance checker cannot satisfy this by name.
4. `compiled_conformance_excluded` is true only when all of
   `verified_compiled_kernel`, `full_binary64_conformance`,
   `compiled_fenv_conformance`, `stage5_extracted_kernel_implementation` and
   `extracted_c_binary_conformance` are present in
   `trusted_base_boundary_facts()['excluded_claims']`.
5. `bridge_roles_not_conformance` is folded into
   `declared_roles_match_recomputation`: the recomputed role for each real
   subject claim is the finite-role mirror of `roleOf`, and neither may be
   `kernel_conformance_proof`.
6. `stage5_bridge_role_holds` is the conjunction of the previous five facts.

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

`external_hypotheses` is empty for the new spec. After the boundary edit the
global boundary's `external_hypotheses` are exactly
`proof_inputs_faithfully_serialize_the_mathematical_objects` and
`rational_enclosures_for_exp_log_sin_and_cos_are_sound`; the removed token must
not appear there or in generated docs or the new POST.

The checker takes only the standard two arguments
`(certificate, expected_inputs_hash=None)`. No `native_attestation` parameter
and no new trusted-base dispatch branch is added. A certificate that copies
public pin fields cannot pass, because pin fields are not in this claim's fact
set. Guard order: exact envelope/wire normalization → canonical digest →
subject-claim parse → declared-role parse → live registry mapping → boundary
exclusions → role recomputation → final conjunction. Non-plain values reject
before digest comparison and fact recomputation.

## 4. Why this narrows WP-5 step 3 honestly

The old token was an external assumption about real Cython artifacts. This
slice does not prove that assumption. It removes it from the boundary because
certificate decisions no longer need it: the trusted base's actual role and
exclusion facts are checked directly by the new claim against the live registry
and boundary. The finite Lean theorem supplies the role classification; the
Python checker supplies the governance link to the real claim IDs, registered
checkers and excluded-claim tokens. If any of those registrations changes, the
new checker fails rather than silently relying on an assumption. The
machine-checked link to the extracted artifact remains the unchanged canonical
claims `kernel.stage5_extracted_endpoint_order.v1` and
`kernel.stage5_exported_endpoint_order.v1`. C5 is not closed by this ADR.

## 5. Scope and protected boundaries

- No change to `Stage5Mirror.lean`, `Stage5Reference.lean`,
  `Stage5ExportedOrder.lean`, `proofs/build_stage5_reference.sh`, compiler
  version, flags, C digest, shared-library digest, `STAGE5_NATIVE_BUILD_PIN`
  or `Stage5NativeAttestation`.
- Add the Lean root `kernel.Stage5BridgeRole` to `proofs/lakefile.toml`.
- Add one registry entry with bound claim `kernel.stage5_bridge_role.v1`, proof
  file `kernel/Stage5BridgeRole.lean`, `external_hypotheses: []`, the nine
  excluded tokens above and trusted axioms `[propext]`.
- Raise `proofs/toolchain.json` allowed bound claims from 75 to 76 without
  touching pin fields.
- Regenerate `proofs/theorem_manifest.json` and `doc/src/proof_specs.rst`;
  add the new spec section to `doc/generate_proof_specs.py`.
- Add the new claim to `_TRUSTED_BASE_CHECKERS` and remove the old token from
  `_TRUSTED_BASE_BOUNDARY['external_hypotheses']` only.
- Update the hardcoded sets in `test/test_stage5_integration.py`,
  `test/test_trusted_base.py`, `test/test_generated_proof_specs.py` and
  `test/test_theorem_manifest.py` so no stale broad-hypothesis assertion
  remains and the new claim/proof file is accounted for.
- Manifest remains `stage6` / `declared`; freeze tag, toolchain pin and the
  five `ORACLE_NON_CLAIMS` are untouched. No new identifier contains `verified`.
- Expected generated counts: 81 theorems, 79 proof files, 76 allowed bound
  claims.
- C3/C4/C5 remain open; strict GATE-3 remains `BLOCKER`; GATE-4 is not passed;
  Level 3 is not declared; no push is authorized.

## 6. Focused test contract

Positive tests: exact real subject claims with matching roles are accepted by
both the direct checker and `check_certificate_by_trusted_base`, with and
without `expected_inputs_hash`; unknown plain fields are ignored; the Lean
file contains no forbidden token.

Negative tests: `kernel_conformance_proof` declared for either subject claim;
wrong role; shortened or foreign claim IDs; wrong order of subject claims; a
registry entry whose checker is replaced by a conformance callable (tested with
a scoped patch); removal of any required excluded token; stale hash; foreign
certificate claim/version; exact-`str`/`list` violations including subclasses
with overridden equality; stateful envelope objects; unknown non-plain fields;
any `is_certified` influence; any attestation-based bypass; presence of the
removed token in the public boundary, generated docs or new POST. Integration
tests must still show that compiled-conformance tokens remain excluded and
that the two subject claims are reference/regression claims only.

## 7. Risks and mitigations

- **Risk:** the finite theorem is misread as Cython/compiled conformance.
  **Mitigation:** Lean header, ADR, POST, docs and tests state that it is a
  finite role classification and that C5 stays open; the checker, not the
  theorem, supplies the live registry/boundary link.
- **Risk:** removing the token accidentally widens trust.
  **Mitigation:** the new checker only rejects conformance promotion and keeps
  every compiled-conformance token excluded; no claim or attestation path is
  broadened.
- **Risk:** trusted-base dispatch regresses.
  **Mitigation:** no dispatch change; direct/trusted-base parity and the full
  existing trusted-base/Stage 5 suites are retained.
- **Risk:** stale generated artifacts.
  **Mitigation:** regenerate docs and manifest, run both `--check` commands,
  and commit them in the same narrow slice.

## 8. Acceptance criteria

An independent fresh-context review must return `ADR_ACCEPTED` with P0/P1/P2 =
0, or with all findings closed and re-reviewed, before any proof code is
written. Only then is this ADR committed separately. The proof-code commit must
contain exactly the theorem/claim/checker/POST/focused tests plus the lakefile,
registry, toolchain, manifest, docs, boundary and integration changes, and must
be followed by a fresh `AUDIT_CLEAN` report left outside the commit.
Verification must include pinned `lake build IntvalpyKernel`, both `--check`
commands, a wheel-based `unittest discover` from `/tmp/opencode` with
`INTVALPY_STAGE5_REFERENCE_LIBRARY=/tmp/opencode/libstage5_adr.so`,
`git diff --check`, removal of `build/` and
`intvalpy/kernel/interval_arithmetics.cpp`, and confirmation that audit
artifacts and `CURRENT_DESC.md` are untracked. Push remains unauthorized by D1.
