# ADR: scoped completion reading for C3/C4/C5 and the remaining path to Level 3

Status: `ADR_ACCEPTED` (2026-11-30). Independent fresh-context review returned
`ADR_ACCEPTED` with P0/P1/P2 = 0 after the first review's findings were closed:
exact manifest theorem IDs in the evidence list, explicit GATE-5 step and
post-WP-8 final proof-run, unambiguous D1 step 4, scoped C9 exit-record
qualification and precise freeze-tag wording. The user explicitly confirmed decision
(1) — a scoped reading of C3/C4/C5 is acceptable — and decision (2) — D1 push
is allowed later, at step 4 only. This ADR does **not** authorize a push, does
not change the manifest, does not declare Level 3, and does not close any gate
in the strict sense. It follows accepted boundary ADRs `3746759`, `f566d25`,
`88b0f28`, `6eef43e` and proof slices through `d55295e`.

## 1. Decision

Read the three remaining machine-checked kernel criteria C3, C4 and C5 as
**satisfied within the declared scoped boundary**, and keep the strict
readings of GATE-3, GATE-4 and GATE-5 explicitly `BLOCKER`/not passed. This is
a governance interpretation only; it adds no theorem, claim, checker or
digest and removes no non-claim.

Definitions:

- `C3_SCOPED_SATISFIED`: directed/rational outward bounds, the accepted
  binary64 positive-normal arithmetic slices, zero/subnormal and out-of-range
  boundary coverage, process-`fenv` independence of the checker, and the four
  accepted transcendental rational-witness enclosures exist as machine-checked
  theorems with empty `external_hypotheses`. The global tokens
  `IEEE_754_rounding`, `machine_checked_series_remainders`,
  `machine_checked_transcendental_theorems` and `full_binary64_conformance`
  remain excluded; no universal IEEE-754 or transcendental theorem is claimed.
- `C4_SCOPED_SATISFIED`: the executable binary64 model is bitwise over
  `Nat`/`Bool`/`Fraction` and is bound to the real registered claims through
  Python checkers that recompute facts from exact built-in wire. This is not a
  claim about the host `double` implementation, LLVM, C or Cython;
  `full_binary64_conformance` remains excluded.
- `C5_SCOPED_SATISFIED`: D4 variant C (`extracted kernel with Python binding`)
  is implemented through the accepted Stage 5 endpoint-order, exported-order,
  bridge-role and wire-serialization slices, with real native attestation
  observed outside `proof.inputs`. The Stage 5 reference library is a
  regression mirror only. `verified_compiled_kernel`,
  `stage5_extracted_kernel_implementation`, `extracted_c_binary_conformance`,
  `compiled_fenv_conformance` and `verified_libm_conformance` remain excluded.

These definitions are a *reduction of the claim*, not a proof of the original
strict criteria. The strict criteria from the three GAP audits remain
`PARTIAL`/`OPEN` in their original documents; those documents are historical
snapshots and are not rewritten.

## 2. Machine-checked evidence relied upon

All listed theorems are in `proofs/theorem_manifest.json`, have empty
`external_hypotheses` and are bound in the live trusted base to their exact
registered checkers. They are the sole basis for the scoped reading; no new
finite analogy introduced in WP-5/WP-6 is treated as a soundness proof.

C3 evidence:

```text
kernel.directed_rounding_bounds.v1 (theorem_id under kernel.outward_rounding_arithmetic.v1) → kernel/OutwardRounding.lean
kernel.outward_operation_endpoints.v1 (theorem_id under kernel.outward_rounding_arithmetic.v1) → kernel/OutwardArithmetic.lean
kernel.rounding_context_restoration.v1 → kernel/RoundingContext.lean
kernel.binary64_positive_normal_decode.v1 → kernel/Binary64PositiveNormal.lean
kernel.binary64_normal_outward_rounding.v1 → kernel/Binary64OutwardRounding.lean
kernel.binary64_positive_normal_addition.v1 → kernel/Binary64PositiveNormalAddition.lean
kernel.binary64_positive_normal_subtraction.v1 → kernel/Binary64PositiveNormalSubtraction.lean
kernel.binary64_positive_normal_multiplication.v1 → kernel/Binary64PositiveNormalMultiplication.lean
kernel.binary64_positive_normal_division.v1 → kernel/Binary64PositiveNormalDivision.lean
kernel.binary64_zero_subnormal.v1 → kernel/Binary64ZeroSubnormal.lean
kernel.binary64_out_of_range_boundary.v1 → kernel/Binary64OutOfRangeBoundary.lean
kernel.binary64_infinity_nan_exclusion.v1 → kernel/Binary64InfinityNanExclusion.lean
kernel.binary64_checker_fenv_independence.v1 → kernel/Binary64CheckerFenvIndependence.lean
kernel.sqrt_rational_witness_enclosure.v1 → kernel/SqrtRationalWitness.lean
kernel.exp_rational_witness_enclosure.v1 → kernel/ExpRationalWitness.lean
kernel.log_artanh_tail_rational_witness_enclosure.v1 → kernel/LogArtanhTailWitness.lean
kernel.cos_rational_witness_enclosure.v1 → kernel/CosRationalWitness.lean
kernel.sin_rational_witness_enclosure.v1 → kernel/SinRationalWitness.lean
```

C4 evidence: the same binary64 model and directed-rounding claims above,
together with the pinned exact-builtin wire and canonical-digest binding in
their checkers. The model is executable in Lean; host `double` execution is
not part of the claim.

C5 evidence:

```text
kernel.stage5_extracted_endpoint_order.v1 → kernel/Stage5EndpointOrder.lean
kernel.stage5_exported_endpoint_order.v1 → kernel/Stage5ExportedOrder.lean
kernel.stage5_bridge_role.v1 → kernel/Stage5BridgeRole.lean
kernel.stage5_wire_serialization.v1 → kernel/Stage5WireSerialization.lean
kernel.rational_witness_role.v1 → kernel/RationalWitnessRole.lean
```

The four Stage 5 finite theorems are role/order/serialization classifications
only; their Python checkers verify the live registry, boundary scope,
canonical digest and native-attestation channel. The decision rule remains
`every proof-carrying is_certified calls check_certificate_by_trusted_base`;
`external_hypotheses` is never consulted as a fidelity assumption.

## 3. Protected boundaries

- Manifest remains `"stage": "stage6"`, `"status": "declared"`. Toolchain pin
  and exactly five `ORACLE_NON_CLAIMS` are unchanged; the freeze tag and
  `stage`/`status` remain unchanged where they are defined
  (`proofs/theorem_manifest.json` and the live toolchain pin).
- The live boundary remains
  `external_hypotheses = (legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path,
  other_transcendental_paths_are_outside_machine_checked_kernel_scope)` and
  the ten inherited `excluded_claims` are unchanged.
- No new identifier contains `verified`. The WP-6 spec-local nine excluded
  tokens stay byte-identical in spec, registry, manifest, docs and POST.
- C7 and C8 stay closed and unchanged; C1/C2 remain supported by WP-1/WP-2.
  C9 is closed separately by the WP-6 record. C6/F-04 and F-05 stay open.
- Strict GATE-3 remains `BLOCKER`; strict GATE-4 and GATE-5 are not passed.
  Level 3 is not declared. No push is authorized by this ADR.

## 4. Remaining path

1. Record C9 closure from WP-6 in `CURRENT_DESC.md` only. This is a **scoped
   WP-6 exit record**, not a manifest or trusted-base change: the ADR `6eef43e`
   and slice `d55295e` already removed/narrowed all three original hypotheses,
   and the new boundary is described in ADR and journal. The record does not
   convert strict GATE-4/GATE-5 or strict C5 into passed/closed.
2. Record the scoped C3/C4/C5 status in the same journal entry, explicitly
   preserving strict GATE-3 as `BLOCKER` and strict GATE-4 as not passed.
   Prepare the WP-8 inputs package: pinned commit, GAP reports, completion
   checklist C1–C10, Lean/checker/CI artifacts. No manifest change and no push.
3. **No push before step 4.** This ADR does not authorize any remote operation.
4. **Step 4 — D1, explicitly authorized by the user earlier but only now:**
   push to `origin/master` and start the cross-platform proof job
   (`ubuntu-latest`, `windows-latest`, `macos-latest`) to obtain preliminary
   C6/F-04 evidence. A local replay never closes F-04. No proof-run performed
   before WP-8 may be counted as the final proof-run.
5. **WP-8:** independent completion review against C1–C10 under the scoped
   definitions above, with axiom audit, Lean replay, bridge/conformance
   boundary check and explicit F-04/F-05 status; D5 decides whether the three
   historical independent GAP audits give partial credit for F-05.
6. **Final remote proof-run and GATE-5 record:** after WP-8, fix a commit and
   run the final cross-platform proof job on that commit; record GATE-5 with
   C5 scoped-satisfied, C9 closed and C6/F-04 closed only by the real remote
   logs. This is a scoped GATE-5 record; strict GATE-3/GATE-4 remain
   `BLOCKER`/not passed.
7. **WP-9 / D6:** manifest transition from `declared`, new freeze-tag,
   docs/changelog, completion audit; only after a positive verdict may the
   wording change to
   «Level 3 реализован machine-checked kernel в заявленном объёме».

## 5. Risks and mitigations

- **Risk:** the scoped reading is mistaken for strict IEEE-754/compiled
  conformance. **Mitigation:** §1 and §3 state the excluded tokens verbatim;
  WP-8 review must verify them.
- **Risk:** closing C9 or recording scoped gates silently relaxes the trusted
  base. **Mitigation:** no boundary, checker, dispatch, registry or manifest
  change is made by this ADR; all checks remain live and recomputed.
- **Risk:** D1 push destroys the current no-push discipline. **Mitigation:**
  push is deferred to step 4 and requires a separate user confirmation at that
  time; final proof-run remains after WP-8.

## 6. Acceptance

An independent fresh-context review must return `ADR_ACCEPTED` with P0/P1/P2 =
0, or with all findings closed and re-reviewed, before this ADR is committed
separately. No proof code is authorized by this ADR.
