# ADR: WP-5 slice 2 — attested native witness for the exported extracted endpoints

Status: `ADR_ACCEPTED` (2026-11-29, independent fresh-context review with
P0/P1/P2 = 0 after two revision rounds). It follows the accepted D4 decision
`LEVEL3_WP5_D4_EXTRACTED_KERNEL_ADR.md` (`3746759`, `ADR_ACCEPTED`) and the first
WP-5 proof slice (`7ed581f`, `0d00a60`, `0035401`; audit `AUDIT64`). An
independent fresh-context review returned `ADR_NEEDS_REVISION` with one P1: a
checker that only reads pin fields from `proof.inputs` cannot establish native
provenance, because a certificate author can copy public constants. The user
explicitly authorized the remedy on 2026-11-29: a trusted harness attestation
**outside** `proof.inputs`, with a minimal, claim-scoped trusted-base extension.
A second fresh-context review found two further P1s in that remedy (forged
attestation field subclasses and a circular import from placing the attestation
dataclass in the `ctypes` binding module); both were corrected below without a
new governance decision, and a third review accepted the result with
P0/P1/P2 = 0. This ADR is committed separately **before** any proof code for
this slice is written. It does **not** declare C5 closed, GATE-3 passed, GATE-4
passed or Level 3 achieved, and it does not remove or narrow any external
hypothesis.

## 1. Decision

Add one narrow WP-5 proof slice that exercises D4 protocol steps 2–3
(`LEVEL3_WP5_D4_EXTRACTED_KERNEL_ADR.md:72-79`) for the extracted integer path:

1. pin the compiler identity, the exact reassociation-safe `cc` flags and the
   digests of the generated C and of the shared library in the build contract;
2. prove a new Lean theorem about the two **exported `Int64` entry points** that
   are compiled into that library;
3. add one checker that accepts a native result only when a **trusted harness
   attestation**, produced outside `proof.inputs` by actually loading and
   calling the library, matches the pinned library digest and the certificate
   inputs and outputs.

The binding stays opt-in. The checker itself never loads a library, opens a
file, executes a binary or calls `ctypes`; the harness does, and its observation
is the only channel through which this claim can be accepted. Without a valid
attestation the checker **rejects** even an otherwise perfectly formed
certificate. No new theorem edits an existing proof file.

The three build fields that cannot be observed at check time (compiler version,
`cc` flags, generated-C digest) are build-contract pins enforced by the build
script and by rebuild tests; they are not certificate-supplied acceptance data.
The fourth field, the library digest, is measured by the harness from the bytes
actually loaded and is checked against the pin by the checker.

The other D4 paths (formal spec → generated code alone, proved C/Cython
conformance) remain rejected as recorded in the D4 ADR §1.

## 2. New theorem and its dependencies

The new file `proofs/kernel/Stage5ExportedOrder.lean` declares exactly one new
theorem, inside `namespace IntvalpyKernel` with `open Stage5Mirror`,
`open Stage5Reference` and `open Stage5EndpointOrder`:

```lean
theorem stage5_exported_endpoints_ordered
    (unitDen steps num den : Int64)
    (hunit : 0 < unitDen.toInt) (hsteps : 0 < steps.toInt)
    (hden : 0 < den.toInt) :
    exportedRoundDownScaled unitDen steps num den ≤
      exportedRoundUpScaled unitDen steps num den
```

Fully qualified, the declarations used by its proof are
`Int64.le_iff_toInt_le`,
`IntvalpyKernel.Stage5Reference.exported_round_down_scaled_toInt`,
`IntvalpyKernel.Stage5Reference.exported_round_up_scaled_toInt` and
`IntvalpyKernel.Stage5EndpointOrder.stage5_extracted_endpoints_ordered`;
`omega` converts the positive `Int64` bit patterns to positive `Nat` values for
the mirror theorem. No `sorry`, `admit`, `unsafe`, `axiom` or `+native` is used,
and the trusted axioms remain a subset of `propext`, `Classical.choice` and
`Quot.sound`. An independent throwaway probe has confirmed the statement proves
from exactly these declarations.

The theorem is about the exported functions whose C code is generated from
`proofs/kernel/Stage5Mirror.lean`. It is **not** a theorem about compiler
correctness: SHA-256 agreement of the loaded artifact with the pin is a
computational assumption outside Lean, and `verified_compiled_kernel` stays in
`excluded_claims`.

## 3. Build-contract pin

The pin is measured with the pinned Lean toolchain (`4.36.0`, release
`611c117b`, mathlib `6c9a0a07`) and the system `cc`; two independent rebuilds
produced byte-identical artifacts. Exact values recorded by this ADR:

| Field | Pinned value |
|---|---|
| compiler first line of `cc --version` | `Ubuntu clang version 22.1.8 (++20260613092327+e80beda6e255-1~exp1~20260613092437.81)` |
| stable ordered `cc` flags | `-shared -fPIC -fno-fast-math -ffp-contract=off -fno-associative-math` |
| generated C SHA-256 | `926f501e848ad9b81aaefd03c3df89cb2711e962f8639e62d8f14e88675393d6` |
| shared library SHA-256 | `c4b4a2dddb9abd8fec158cfae37ee0f53e0fc6027832fbff2024ef7595bb5ba0` |
| exported symbols | `stage5a_round_down_scaled_i64`, `stage5a_round_up_scaled_i64` |

Forbidden flags in any future build: `-ffast-math`, `-fassociative-math`,
`-funsafe-math-optimizations`, `-ffp-contract=fast`, `-Ofast`,
`-fno-signed-zeros`, `-fno-trapping-math`. The generated code contains no
floating-point reassociation opportunity, so these flags are defensive; they
are pinned explicitly so that a future floating-point extension cannot silently
change proof-relevant behaviour. Path- and output-dependent operands (`-I`,
`-o`, `-L`, `-Wl,-rpath`) are fixed structurally by the build script and are
covered by the generated-C and library digest pins rather than by literal
string comparison. Adding the defensive flags to the current build leaves the
`.so` byte-identical, as independently verified.

The pin lives in a frozen module-level constant `STAGE5_NATIVE_BUILD_PIN` in
`intvalpy/kernel/proof_carrying.py` and is recorded verbatim in the POST
document. It is **not** added to `proofs/toolchain.json`: the toolchain pin
fields (`version`, `release_commit`, `mathlib_rev`, `allowed_standard_axioms`)
remain untouched. `proofs/build_stage5_reference.sh` is amended to assert the
compiler first line before compiling, to use the stable flag tuple, and to
print both digests. Focused tests rebuild the library twice and assert that
both digests equal the pin; they also run the harness against the rebuilt
library and assert that its observed digest and outputs are accepted, while a
foreign or differently compiled library is rejected by the checker even if a
certificate copies every public pin constant.

## 4. Slice identifiers

| Artifact | Identifier |
|---|---|
| Bound claim | `kernel.stage5_exported_endpoint_order.v1` |
| Lean theorem | `stage5_exported_endpoints_ordered` |
| Proof file | `kernel/Stage5ExportedOrder.lean` |
| Python checker | `ip.check_stage5_exported_endpoint_order_proof` |
| Harness | `ip.stage5_native_attestation` |
| POST document | `proofs/POST_STAGE6_EXPORTED_ENDPOINT_ORDER.md` |

No identifier contains `verified`. The new spec has `external_hypotheses: []`
and one allowed bound claim is added (74→75). The claim is about the exported
integer-mirror endpoints observed through an attested pinned build, not about
compiled IEEE-754 conformance.

## 5. Trusted harness attestation and the governance decision

The independent review's P1 identified that self-asserted pin fields are not a
native link. The user authorized the following narrow trusted-base extension:

- A frozen dataclass `Stage5NativeAttestation` is defined in the stdlib-only
  leaf module `intvalpy/kernel/proof_carrying.py` and re-exported from
  `intvalpy/kernel/stage5_reference.py`, so the checker has no import cycle and
  no dependency on a `ctypes` module. Its eight fields are `library_sha256`,
  `exported_symbols`, `unit_den`, `steps`, `numerator`, `denominator`,
  `native_down_scaled` and `native_up_scaled`.
- A trusted harness function
  `stage5_native_attestation(binding, format, numerator, denominator)` in
  `intvalpy/kernel/stage5_reference.py` requires the binding to be an exact
  `Stage5ReferenceBinding` (created by `bind_library` from an explicit path),
  hashes the bytes of `binding.library_path` immediately before and immediately
  after `binding.round_scaled(...)`, and requires the two digests to be equal —
  this records the TOCTOU assumption explicitly and rejects a library replaced
  between load and call. It verifies the two exported symbol names and returns
  one attestation containing the observed digest, the symbol tuple, the four
  inputs and the two observed outputs, all built from exact built-in values.
- `check_certificate_by_trusted_base` gains one optional keyword-only argument
  and has the exact signature
  `check_certificate_by_trusted_base(certificate, expected_inputs_hash=None, *, native_attestation=None)`.
  For the new claim it calls `checker(certificate, expected_inputs_hash,
  native_attestation=...)` when a hash is supplied and
  `checker(certificate, native_attestation=...)` otherwise. Every other
  registered checker keeps the current
  `checker(certificate[, expected_inputs_hash])` call form. For this claim,
  absence of an attestation is a rejection, not a fallback to reported data;
  focused tests assert both call forms and that `expected_inputs_hash`
  forwarding still works.
- `trusted_base_boundary_facts()` records the new channel under a new key
  `'stage5_native_attestation'` with the observation source and pin rule. The
  existing keys `checker_module`, `decision_rule`, `external_hypotheses` and
  `excluded_claims` keep their content, and in particular the three external
  hypotheses and the excluded-claim tuple are byte-identical to today's values.

The harness is part of the trusted base by explicit decision: the checker trusts
that the attestation was produced by loading the named library and calling the
two exported functions. This is the same class of trust as `expected_inputs_hash`
and does not add an `external_hypothesis` to the theorem spec. A certificate
alone can never satisfy the claim.

## 6. Checker contract

The certificate must be an exact built-in `Certificate` instance. The envelope
and wire are snapshotted once with `_plain_exact_builtin_envelope` and
`_plain_exact_builtin_wire`; subclasses of `dict`, `list`, `tuple`, `str`, `int`,
`bool` and `float` are rejected before digest comparison and fact recomputation.
Envelope fields are checked strictly; unknown plain fields inside
`proof.inputs` are ignored; `is_certified` is never read.

The wire contains exactly the six integer fields of the slice-1 checker:

```text
unit_den, steps, numerator, denominator, down_scaled, up_scaled
```

All must be exact built-in `int`, parsed with `type(x) is int` after wire
normalization rather than through `_outward_integer` (which also accepts
decimal strings); they must lie in signed `Int64` range
`-(1 << 63) ≤ v < (1 << 63)`, and `unit_den`, `steps` and `denominator` must be
positive. `down_scaled` and `up_scaled` are the reported native results and are
not trusted until cross-checked against the attestation.

The attestation must be an exact `Stage5NativeAttestation` instance; a plain
`dict` or any subclass of the dataclass is rejected. All eight fields are read
by explicit attribute access into a plain dictionary and normalized once with
`_plain_exact_builtin_wire` using the same subclass-rejecting discipline as the
certificate wire, so a `str` subclass overriding `__eq__` or a `tuple` subclass
overriding `__eq__` cannot satisfy the pin. After normalization,
`type(library_sha256) is str`, `type(exported_symbols) is tuple` with every
element an exact `str`, and the six integer fields must satisfy `type(x) is int`;
`library_sha256` must equal the pinned value and `exported_symbols` the pinned
symbol tuple in order. Guard order is: attestation presence, exact type and pin
match → strict wire parse → `Int64` range and positive parameters →
attestation/wire input equality → exact endpoint recomputation → native/mirror
equality → order check. Invalid wire or attestation values never reach the
fraction computation, and a missing or unpinned attestation rejects before any
fact is recomputed.

The checker recomputes

```text
scaled = numerator / denominator * unit_den      (exact Fraction)
expected_down = clamp(-steps, floor(scaled), steps)
expected_up   = clamp(-steps, ceil(scaled), steps)
```

and requires the attestation inputs to equal the wire inputs, the attestation
outputs to equal the wire `down_scaled`/`up_scaled`, those outputs to equal the
recomputed endpoints, and `expected_down ≤ expected_up`.

The spec declares exactly these seven `checked_facts`, each required to be
exactly `True` and to match the checker recomputation:

```text
native_attestation_matches_pin
native_wire_parsed
positive_format_parameters
attestation_inputs_match_wire
native_endpoints_match_mirror
native_endpoints_ordered
stage5_exported_endpoint_order_holds
```

`native_endpoints_match_mirror` is `True` iff the attestation inputs equal the
wire inputs and both attestation and wire outputs equal the recomputed mirror
endpoints. `native_endpoints_ordered` is `True` iff
`native_endpoints_match_mirror` holds and `expected_down ≤ expected_up`. Only
`stage5_exported_endpoint_order_holds` is the conjunction of all six preceding
facts. Recomputed endpoints and the pin are not trusted wire fields.

Focused negative tests must reject: no attestation; an attestation with a wrong
library digest or symbol list; a `Stage5NativeAttestation` subclass or a plain
`dict` substituted for it; a valid-looking attestation whose `library_sha256` is
a `str` subclass or whose `exported_symbols` is a `tuple` subclass (both with
overridden `__eq__`) or whose integer fields are `bool`, `float`, `str`,
`Fraction` or numeric subclasses; false, missing or mismatched facts; tampered
attestation inputs or outputs; a certificate that copies every public pin but
supplies no harness observation; subclassed wire and envelope values;
booleans/floats/strings/`Fraction` objects and decimal strings in integer
fields; out-of-`Int64`-range values; non-positive `unit_den`/`steps`/
`denominator`; tampered native endpoints; reversed order; stale hashes; foreign
claims/checker versions; stateful envelope objects; unknown non-plain fields;
and any sign that `is_certified` changes acceptance. They must also verify
direct/trusted-base parity with the attestation present, that the same
certificate is rejected by the trusted base without it, and that unknown plain
fields are ignored.

## 7. Boundaries and non-goals

- This is one scoped WP-5 slice. C5 remains open; C3/C4 remain open, so GATE-3
  stays `BLOCKER` with P1-2 OPEN and GATE-4 is not passed.
- The claims and checkers of slice 1 and of `stage5_reference` are unchanged;
  no existing proof digest is modified. `stage5_reference` remains a reference
  oracle, not proof of compiled conformance (`GAP_LEVEL3_PLAN.md:262`).
- No theorem about compiler correctness, floating-point reassociation of a
  `double` path, Cython, LLVM, hardware `fenv`, libm, IEEE-754 rounding,
  overflow/underflow policy, NaN/Infinity enclosure or a general
  arbitrary-precision operator is claimed. WP-5 plan steps 3–4
  (`GAP_LEVEL3_PLAN.md:254-256`) remain deferred to later proof-backed slices:
  neither `cython_conformance_is_a_regression_bridge_not_a_kernel_proof` nor
  `proof_inputs_faithfully_serialize_the_mathematical_objects` is removed or
  weakened. This deferral follows step 4 of the D4 protocol
  (`LEVEL3_WP5_D4_EXTRACTED_KERNEL_ADR.md:80-83`).
- `verified_compiled_kernel`, `stage5_extracted_kernel_implementation` and
  `extracted_c_binary_conformance` remain excluded. D5/F-05 is deferred to WP-8,
  D6 to WP-9. Level 3 is not declared. No push is authorized (D1).
- Cross-platform certificate reproduction (F-04) is out of scope; the digest
  pin is specific to the toolchain recorded in §3.

## 8. Governance invariants

- Manifest stays `"stage": "stage6"`, `"status": "declared"`; freeze tag,
  toolchain pin and exactly five `ORACLE_NON_CLAIMS` are untouched.
- The theorem-level excluded-claim list is exactly the nine tokens already used
  by the Stage 5 reference registry entry. No token is added or removed; the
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

- One theorem, one claim, one checker, one POST document, focused tests, a
  pinned build and one fresh-context audit constitute the slice. This ADR is
  committed separately before the slice commit.
- Integration points are exactly: a new root in `proofs/lakefile.toml`; a new
  section in `doc/generate_proof_specs.py` with regenerated
  `doc/src/proof_specs.rst`; new exports in `intvalpy/kernel/__init__.py`; the
  pin constant, claim constant, spec, facts, checker and the stdlib-only
  `Stage5NativeAttestation` dataclass in `intvalpy/kernel/proof_carrying.py`;
  the harness and the dataclass re-export in `intvalpy/kernel/stage5_reference.py`;
  the keyword-only attestation channel
  in `check_certificate_by_trusted_base` and one new key in
  `trusted_base_boundary_facts()`; an entry in `_TRUSTED_BASE_CHECKERS` mirrored
  by `test/test_trusted_base.py`; a theorem entry in
  `proofs/theorem_registry.json`; one allowed claim in `proofs/toolchain.json`;
  regenerated `proofs/theorem_manifest.json`; the compiler assertion and stable
  flags in `proofs/build_stage5_reference.sh`; and focused tests plus the
  existing tests with hardcoded claim/proof-file sets —
  `test/test_generated_proof_specs.py`, `test/test_theorem_manifest.py`,
  `test/test_trusted_base.py`, `test/test_stage5_integration.py`,
  `test/test_stage5_oracle_properties.py`, `test/test_stage5_regression_oracle.py`
  and `test/test_stage5_ci_contract.py`.
- Verification before commit: pinned `lake build IntvalpyKernel`; manifest
  `--generate` then `--check`; `generate_proof_specs.py --check`; focused
  `unittest discover` for the new contract plus generated-spec, manifest,
  trusted-base and Stage 5 contract tests; full `unittest discover` from
  `/tmp/opencode` against the freshly installed wheel; `git diff --check`; two
  independent rebuilds with digest equality and a harness round-trip; removal
  of `build/`, `intvalpy/kernel/interval_arithmetics.cpp` and any temporary
  probe file; no push.
- Audit artifacts and `CURRENT_DESC.md` remain untracked.
