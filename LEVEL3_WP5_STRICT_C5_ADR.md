# ADR: WP-5 strict C5 — pinned native conformance of the extracted integer kernel

Status: `ACCEPTED (EXPLICIT_USER_DECISION)` (2026-12-10). The owner instructed
"реализуем strict C5" after choosing "Сначала ADR + owner-решение" from the
scope question. This ADR fixes the strict C5 scope before any strict proof
code is written. It does **not** declare GATE-3/GATE-4/GATE-5 strict passed,
C3/C4 strict closed, or Level 3/4 achieved.

## 1. Decision

Strict C5 is defined, for this project, as:

> machine-checked refinement from the Stage 3 outward-rounding specification
> to the **extracted integer kernel actually loaded and executed** on the
> pinned Linux x86_64 toolchain, observed through the trusted native
> attestation channel.

This is the strongest conformance statement the existing assets can honestly
support. It is a scoped strict claim, not universal compiled conformance.

## 2. In scope

- `proofs/kernel/Stage5Mirror.lean` integer mirror (core-only, no Mathlib).
- `proofs/kernel/Stage5Reference.lean` refinement mirror ↔ Stage 3
  `roundDown`/`roundUp`.
- `proofs/kernel/Stage5ExportedOrder.lean` exported `Int64` endpoints.
- `STAGE5_NATIVE_BUILD_PIN`: clang 22.1.8, binutils 2.38-4ubuntu2.14,
  gcc-14 14.3.0-12ubuntu1~22~ppa2, flags
  `-fno-fast-math -ffp-contract=off -fno-associative-math`, generated-C and
  shared-library SHA-256.
- `stage5_native_attestation(...)`: digest-before/digest-after, symbol and
  input/output observation outside `proof.inputs`.
- Linux x86_64 only (the platform for which the byte-exact pin exists).

## 3. Out of scope (remain non-claims)

- Real `double` arithmetic, hardware `fenv`, IEEE-754 rounding modes, libm.
- Cython/LLVM conformance, compiler-correctness proofs.
- Overflow/underflow, subnormal, NaN/Infinity, general arbitrary precision.
- Windows/macOS native compilation (no byte-exact pin; separate decision).
- Any non-integer extracted path.

## 4. New claim and artifacts

| Artifact | Identifier |
|---|---|
| Bound claim | `kernel.stage5_pinned_native_conformance.v1` |
| Lean theorem | `stage5_pinned_native_endpoints_match_mirror` |
| Proof file | `kernel/Stage5PinnedNativeConformance.lean` |
| Python checker | `ip.check_stage5_pinned_native_conformance_proof` |
| Harness | `ip.stage5_native_attestation` (unchanged) |
| POST document | `proofs/POST_STAGE6_PINNED_NATIVE_CONFORMANCE.md` |

The claim is accepted only with a live `Stage5NativeAttestation` whose
library digest equals `STAGE5_NATIVE_BUILD_PIN.library_sha256`, whose symbols
equal the pinned tuple, and whose observed endpoints equal the recomputed
integer mirror and the Stage 3 directed-rounding endpoints. Absence of an
attestation rejects. The checker never loads a library itself.

## 5. Non-claim delta

For this claim only:

- `verified_compiled_kernel` is removed from `excluded_claims`, because the
  claim is exactly the attested conformance statement above for the pinned
  build.
- `extracted_c_binary_conformance` is removed for the same reason.
- `stage5_extracted_kernel_implementation` remains excluded (it denotes a
  broader implementation claim).
- `IEEE_754_rounding`, `compiled_fenv_conformance`,
  `full_binary64_conformance`, `Cython_extension_conformance`,
  `transcendental_operations`, `out_of_range_overflow_enclosure` remain
  excluded.

No other theorem's `excluded_claims` changes. `verified` is not added to any
ID.

## 6. Slice plan

1. This ADR (governance commit, no proof code).
2. Lean theorem + Python claim/spec/facts/checker + focused tests + POST +
   SPEC/AUDIT, with registry/toolchain/lakefile/manifest/docs updates.
3. Strict evidence run on the pinned Linux CI job (native attestation is
   already built in `tests.yml`); proof job on three OS continues to check
   role/order/wire contracts only.
4. Separate owner decision on whether strict C5 is declared closed; this ADR
   does not close it.

## 7. Boundaries and invariants

- Manifest stays `stage6` / `scoped_only`; freeze tag unchanged.
- Exactly one theorem, one claim, one checker, one POST per slice.
- No `sorry`/`admit`/`unsafe`/`axiom`; allowed axioms only.
- No project-specific axioms; no hidden expansion of non-claims.
- GATE-3 strict stays `BLOCKER`; GATE-4/GATE-5 strict stay `NOT PASSED`.
- Level 3 strict and Level 4 are not declared.
