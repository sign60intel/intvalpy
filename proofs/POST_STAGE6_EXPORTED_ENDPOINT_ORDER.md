# POST Stage 6: Stage 5 exported endpoint order with attested native witness

This document records the second scoped WP-5 slice under the accepted D4 path
`extracted kernel with Python binding`. It follows the separately accepted ADR
`LEVEL3_WP5_EXPORTED_NATIVE_WITNESS_ADR.md` (`da93547`). The envelope remains
`stage6`/`declared`. This is not a Level 3 declaration, not a strict GATE-3
pass, not a GATE-4 pass, and not a C5 exit. C5 remains open.

## Claim, theorem and build pin

- Bound claim: `kernel.stage5_exported_endpoint_order.v1`
- Lean theorem: `stage5_exported_endpoints_ordered`
- Proof file: `kernel/Stage5ExportedOrder.lean`
- Python checker: `ip.check_stage5_exported_endpoint_order_proof`
- Trusted harness: `ip.stage5_native_attestation`
- POST document: `proofs/POST_STAGE6_EXPORTED_ENDPOINT_ORDER.md`

For positive quantum denominator `unitDen`, positive step count `steps`,
positive denominator `den` and any `Int64` numerator bit pattern `num`, the new
theorem rewrites the exported entry points through
`exported_round_down_scaled_toInt` and `exported_round_up_scaled_toInt` and
applies the already proved mirror order theorem
`stage5_extracted_endpoints_ordered`. It covers saturated out-of-range values.
The proof has no `sorry`, `admit`, `unsafe` or `axiom` declaration; its only
trusted axioms are `propext`, `Classical.choice` and `Quot.sound`.

The D4 build contract is pinned separately from the theorem:

| Field | Pinned value |
|---|---|
| compiler first line of `cc --version` | `Ubuntu clang version 22.1.8 (++20260613092327+e80beda6e255-1~exp1~20260613092437.81)` |
| stable ordered `cc` flags | `-shared -fPIC -fno-fast-math -ffp-contract=off -fno-associative-math` |
| generated C SHA-256 | `926f501e848ad9b81aaefd03c3df89cb2711e962f8639e62d8f14e88675393d6` |
| shared library SHA-256 | `c4b4a2dddb9abd8fec158cfae37ee0f53e0fc6027832fbff2024ef7595bb5ba0` |
| exported symbols | `stage5a_round_down_scaled_i64`, `stage5a_round_up_scaled_i64` |

The compiler identity, flags and generated-C digest are build-contract pins
asserted by `proofs/build_stage5_reference.sh` and by two rebuild tests; they
are not certificate-supplied acceptance data. The library digest is measured by
the trusted harness from the bytes of the library it actually loads.

## Trusted harness attestation

`ip.stage5_native_attestation(binding, format, numerator, denominator)` is the
only channel through which a native observation can reach this claim. It
requires an exact `Stage5ReferenceBinding`, hashes the library bytes immediately
before and immediately after calling both exported functions, requires the two
digests to agree, and returns an exact `Stage5NativeAttestation` carrying the
observed digest, symbol tuple, four inputs and two outputs.

`check_certificate_by_trusted_base` accepts one additional keyword-only
`native_attestation` argument, forwarded only to this claim's checker. Every
other registered checker keeps its existing call form. A certificate alone can
never satisfy the claim: with no attestation, or with an attestation whose
digest, symbols, inputs or outputs do not match the pin and the wire, the
checker rejects. Certificate authors cannot satisfy this claim by copying
public pin constants into `proof.inputs`.

The harness is part of the trusted base by explicit governance decision. This
does not add an `external_hypothesis` to the theorem spec; it records the
observation channel in `trusted_base_boundary_facts()` under the new key
`stage5_native_attestation`. The three pre-existing external hypotheses and the
excluded-claim tuple are unchanged.

## Checker contract

The checker requires an exact built-in `Certificate` instance. The envelope and
wire are snapshotted once with `_plain_exact_builtin_envelope` and
`_plain_exact_builtin_wire`; subclasses of `dict`, `list`, `tuple`, `str`, `int`,
`bool` and `float` are rejected before digest comparison and fact recomputation.
Envelope fields are checked strictly; unknown plain fields inside `proof.inputs`
are ignored; `is_certified` is never read.

The six wire fields are `unit_den`, `steps`, `numerator`, `denominator`,
`down_scaled` and `up_scaled`. Each is parsed with `type(value) is int` after
normalization; booleans, floats, strings, `Fraction` objects, numeric subclasses
and decimal strings are rejected. Each must fit in signed `Int64`, and
`unit_den`, `steps` and `denominator` must be positive.

All eight attestation fields are read by explicit attribute access, normalized
through the same subclass-rejecting normalizer, and exact-type checked:
`library_sha256` must be an exact `str`, `exported_symbols` a tuple of exact
`str`, and the six integer fields exact built-in `int`. Guard order is:
attestation presence, exact type and pin match → strict wire parse → `Int64`
range and positive parameters → attestation/wire input equality → exact endpoint
recomputation → native/mirror equality → order check. Invalid wire or
attestation values never reach the fraction computation.

The checker recomputes

```text
scaled = numerator / denominator * unit_den      (exact Fraction)
expected_down = clamp(-steps, floor(scaled), steps)
expected_up   = clamp(-steps, ceil(scaled), steps)
```

and requires the attestation inputs to equal the wire inputs, the attestation
outputs to equal the wire outputs, both output pairs to equal the recomputed
mirror endpoints, and `expected_down <= expected_up`.

The seven declared facts are:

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
endpoints. `native_endpoints_ordered` is `True` iff that fact holds and
`expected_down <= expected_up`. Only
`stage5_exported_endpoint_order_holds` is the conjunction of all six preceding
facts. False, missing or mismatched facts are rejected.

## Scope boundary

- The claims and checkers of the first WP-5 proof-only slice and of
  `stage5_reference` are unchanged; no existing proof digest is modified.
  `stage5_reference` remains a reference oracle, not proof of compiled
  conformance.
- No theorem about compiler correctness, floating-point reassociation of a
  `double` path, Cython, LLVM, hardware `fenv`, libm, IEEE-754 rounding,
  overflow/underflow policy, NaN/Infinity enclosure or a general
  arbitrary-precision operator is claimed. D4 protocol step 4 and WP-5 plan
  steps 3–4 remain deferred to later proof-backed slices.
- `verified_compiled_kernel`, `stage5_extracted_kernel_implementation` and
  `extracted_c_binary_conformance` remain excluded. D5 is deferred to WP-8 and
  D6 to WP-9. Level 3 is not declared. No push is authorized (D1).
- Cross-platform certificate reproduction is out of scope; the digest pin is
  specific to the toolchain recorded above.
- Manifest stays `stage6`/`declared`; freeze tag, toolchain pin and the five
  `ORACLE_NON_CLAIMS` are unchanged. One allowed bound claim is added (74→75).
  `external_hypotheses` is empty for this theorem. C5 stays open.

## Excluded claims

The theorem-level excluded-claim list is identical to the Stage 5 reference
registry entry and is byte-identical in the Python spec, registry, generated
manifest, generated docs and this POST document:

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
