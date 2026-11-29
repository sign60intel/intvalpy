# ADR: WP-5 slice 1 — unconditional endpoint order for the extracted integer mirror

Status: `ADR_ACCEPTED` (2026-11-29, independent fresh-context review with
P0/P1 = 0 and four non-blocking P2 wording clarifications applied below). It
follows the accepted D4 decision `LEVEL3_WP5_D4_EXTRACTED_KERNEL_ADR.md`
(`3746759`, `ADR_ACCEPTED`) and is committed separately before any proof code
for this slice is written. It does **not** declare C5 closed, GATE-3 passed,
GATE-4 passed or Level 3 achieved, and it does not remove any external
hypothesis.

## 1. Decision

Add one narrow WP-5 proof slice that proves the two exported integer-mirror
endpoints are ordered for every positive format and denominator, including
values outside the finite range. The theorem is new and isolated in a new file;
it does not edit any existing Lean proof file and therefore does not change the
proof digest of `kernel.stage5_reference_rounding.v1`.

The theorem is:

```lean
theorem stage5_extracted_endpoints_ordered
    (unitDen : Nat) (hunit : 0 < unitDen)
    (steps : Nat) (hsteps : 0 < steps)
    (den : Nat) (hden : 0 < den) (num : Int) :
    roundDownScaled unitDen steps num den ≤
      roundUpScaled unitDen steps num den
```

It closes the gap left by
`proofs/kernel/Stage5Reference.lean:129-146`: those two theorems only prove
`down/unitDen ≤ value ≤ up/unitDen` when the value is in range, while the new
statement covers saturated endpoints too. The proof uses a local monotonicity
lemma for `clampScaled` in the new file (without editing existing proofs),
pinned Mathlib's `Int.floor_le_ceil`
(already used in `proofs/kernel/Binary64OutwardRounding.lean:48`), and the two
existing refines theorems `floor_scaled_refines`/`ceil_scaled_refines`
(`proofs/kernel/Stage5Reference.lean:49-82`). No `sorry`, `admit`, `unsafe`,
`axiom` or `+native` is used; trusted axioms remain a subset of `propext`,
`Classical.choice` and `Quot.sound`.

This is a foundation slice for the extracted-kernel path: later WP-5 slices may
use the unconditional order to check native witnesses, but this slice does not
load, generate, compile or verify any C, `.so`, Cython or `double` artifact.

## 2. Slice identifiers

| Artifact | Identifier |
|---|---|
| Bound claim | `kernel.stage5_extracted_endpoint_order.v1` |
| Lean theorem | `stage5_extracted_endpoints_ordered` |
| Proof file | `kernel/Stage5EndpointOrder.lean` |
| Python checker | `ip.check_stage5_extracted_endpoint_order_proof` |
| POST document | `proofs/POST_STAGE6_EXTRACTED_ENDPOINT_ORDER.md` |

No identifier contains `verified`. The new spec has `external_hypotheses: []`
and one allowed bound claim is added (73→74). The claim is a statement about the
integer mirror only; it is not a conformance claim.

## 3. Checker contract

The certificate must be an exact built-in `Certificate` instance. The envelope
and wire are snapshotted once with `_plain_exact_builtin_envelope` and
`_plain_exact_builtin_wire`, the same discipline used by the sin slice
(`intvalpy/kernel/proof_carrying.py:5849-5885`); subclasses of `dict`, `list`,
`tuple`, `str`, `int`, `bool` and `float` are rejected before digest comparison
and fact recomputation. Envelope fields are checked strictly; unknown plain
fields inside `proof.inputs` are ignored; `is_certified` is never read.

The wire reuses the six fields of the existing Stage 5 reference checker
(`intvalpy/kernel/proof_carrying.py:5951-5956`):

```text
unit_den, steps, numerator, denominator, down_scaled, up_scaled
```

All must be exact built-in `int` values, parsed with `type(x) is int` after
`_plain_exact_builtin_wire` rather than through `_outward_integer`, which also
accepts decimal strings (`intvalpy/kernel/proof_carrying.py:4615-4625`);
`unit_den`, `steps` and `denominator` must be positive. The checker recomputes

```text
scaled = numerator / denominator * unit_den      (exact Fraction)
expected_down = clamp(-steps, floor(scaled), steps)
expected_up   = clamp(-steps, ceil(scaled), steps)
```

with exact `Fraction` arithmetic and requires both supplied endpoints to match
the recomputed ones and `expected_down ≤ expected_up`. Guard order is parse →
positive parameters → recompute endpoints → order check; invalid wire values
never reach the fraction computation.

The spec declares exactly these six `checked_facts`, each required to be
exactly `True` and to match the checker recomputation:

```text
rational_wire_parsed
positive_format_parameters
endpoints_recomputed
endpoints_ordered
endpoint_order_witness_recomputed
stage5_extracted_endpoint_order_holds
```

`endpoints_recomputed` is `True` iff both endpoint values were successfully
recomputed from the parsed wire. `endpoints_ordered` is `True` iff the two
supplied endpoints equal the recomputed values and `expected_down ≤
expected_up`. `endpoint_order_witness_recomputed` is the conjunction of the
four preceding facts; `stage5_extracted_endpoint_order_holds` mirrors that
conjunction. Recomputed values are internal and are not trusted wire fields.

Focused negative tests must reject false or missing facts, subclassed wire and
envelope values, booleans/floats/strings/`Fraction` objects in integer fields,
non-positive denominators/steps/quantum, tampered endpoints, reversed endpoint
order, stale hashes, foreign claims/checker versions, stateful envelope objects
and unknown non-plain fields. They must also verify direct/trusted-base parity,
that `is_certified` cannot change acceptance, and that unknown plain fields are
ignored.

## 4. Boundaries and non-goals

- This is one scoped WP-5 slice. C5 remains open; C3/C4 remain open, so GATE-3
  stays `BLOCKER` with P1-2 OPEN and GATE-4 is not passed.
- The existing claim `kernel.stage5_reference_rounding.v1`, its checker and
  `proofs/kernel/Stage5Reference.lean` are unchanged. `stage5_reference`
  continues to be a reference oracle, not proof of compiled conformance
  (`GAP_LEVEL3_PLAN.md:262`).
- No theorem about generated C, `cc` version/flags, reassociation, `.so`
  digests, native symbol identities, Cython, real `double`, hardware `fenv`,
  libm, LLVM, overflow/underflow policy, NaN/Infinity or a general
  arbitrary-precision operator is claimed. Steps 2–3 of the D4 protocol
  (`LEVEL3_WP5_D4_EXTRACTED_KERNEL_ADR.md:71-78`) are inapplicable to this
  proof-only slice: no C is generated, no `.so` is loaded and no native witness
  is consumed. Compiler/flags/C/`.so` digest pinning remains mandatory for
  later slices that do use native artifacts and is not silently assumed here.
- Neither `cython_conformance_is_a_regression_bridge_not_a_kernel_proof` nor
  `proof_inputs_faithfully_serialize_the_mathematical_objects` is removed or
  weakened (`GAP_LEVEL3_PLAN.md:254-256`).
- `verified_compiled_kernel`, `stage5_extracted_kernel_implementation` and
  `extracted_c_binary_conformance` remain excluded. D5/F-05 is deferred to
  WP-8, D6 to WP-9. Level 3 is not declared. No push is authorized (D1).

## 5. Governance invariants

- Manifest stays `"stage": "stage6"`, `"status": "declared"`; freeze tag,
  toolchain pin and exactly five `ORACLE_NON_CLAIMS` are untouched.
- The excluded-claim list for this slice is exactly the nine tokens already
  used by the Stage 5 reference registry entry
  (`proofs/theorem_registry.json:370-380`). No token is added or removed; the
  list is byte-identical in the Python spec, registry entry, generated manifest,
  generated docs and POST document.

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

- One theorem, one claim, one checker, one POST document, focused tests and one
  fresh-context audit constitute the slice. This ADR is committed separately
  before the slice commit.
- Integration points are exactly: a new root in `proofs/lakefile.toml`; a new
  section in `doc/generate_proof_specs.py` with regenerated
  `doc/src/proof_specs.rst`; new exports in `intvalpy/kernel/__init__.py`; the
  claim constant, spec, facts and checker in
  `intvalpy/kernel/proof_carrying.py`; an entry in `_TRUSTED_BASE_CHECKERS`
  mirrored by `test/test_trusted_base.py`; a theorem entry in
  `proofs/theorem_registry.json`; one allowed claim in `proofs/toolchain.json`;
  and regenerated `proofs/theorem_manifest.json`.
- Verification before commit: pinned `lake build IntvalpyKernel`; manifest
  `--generate` then `--check`; `generate_proof_specs.py --check`; focused
  `unittest discover` for the new contract plus generated-spec, manifest and
  trusted-base tests; full `unittest discover` from `/tmp/opencode` against the
  freshly installed wheel; `git diff --check`; removal of `build/` and
  `intvalpy/kernel/interval_arithmetics.cpp`; no push.
- Audit artifacts and `CURRENT_DESC.md` remain untracked.
