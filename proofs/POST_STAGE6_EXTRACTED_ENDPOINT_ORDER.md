# POST Stage 6: Stage 5 extracted endpoint order

This document records the first scoped WP-5 slice under the accepted D4 path
`extracted kernel with Python binding`. The envelope remains `stage6`/
`declared`. This is not a Level 3 declaration, not a strict GATE-3 pass, not a
GATE-4 pass, and not a C5 exit. C5 remains open.

## Claim and theorem

- Bound claim: `kernel.stage5_extracted_endpoint_order.v1`
- Lean theorem: `stage5_extracted_endpoints_ordered`
- Proof file: `kernel/Stage5EndpointOrder.lean`
- Python checker: `ip.check_stage5_extracted_endpoint_order_proof`
- POST document: `proofs/POST_STAGE6_EXTRACTED_ENDPOINT_ORDER.md`

For a positive quantum denominator `unitDen`, positive step count `steps`,
positive denominator `den` and any integer `num`, the Stage 5 integer mirror
defines

```text
floor_scaled = num * unitDen / den          (Int division)
ceil_scaled  = -((-(num * unitDen)) / den)
down = clamp(-steps, min(steps, floor_scaled), steps)
up   = clamp(-steps, min(steps, ceil_scaled), steps)
```

The new theorem proves `down ≤ up` unconditionally. `clampScaled_mono` gives
monotonicity of the integer clamp; `floor_scaled_refines` and
`ceil_scaled_refines` identify the scaled floor and ceiling with the rational
floor and ceiling of `(num / den) / (1 / unitDen)`; pinned Mathlib's
`Int.floor_le_ceil` gives `floor ≤ ceil` before clamping. The result covers
saturated out-of-range values, where the earlier in-range enclosure theorems
`round_down_scaled_le_value` and `value_le_round_up_scaled` do not apply. The
proof has no `sorry`, `admit`, `unsafe` or `axiom` declaration.

This is a theorem about the integer mirror only. It does not establish an
enclosure of the exact value outside the finite range, and it says nothing
about generated C, compiler flags, a compiled or extracted binary, Cython,
LLVM, real `double`, `fenv` or libm.

## Checker contract

The checker requires an exact built-in `Certificate` instance. `claim`,
`checker_version` and `inputs_hash` must be built-in `str`, and `proof` must be
a built-in `dict`; subclasses are rejected before digest comparison. The
envelope is read once through `_plain_exact_builtin_envelope` and the wire is
normalized once through `_plain_exact_builtin_wire`. Unknown plain fields inside
`proof.inputs` are ignored; envelope fields are checked strictly.

The six wire fields are `unit_den`, `steps`, `numerator`, `denominator`,
`down_scaled` and `up_scaled`. Each is parsed with `type(value) is int` after
normalization, so booleans, floats, strings, `Fraction` objects, numeric
subclasses and decimal strings are rejected. `unit_den`, `steps` and
`denominator` must be positive.

Guard order is explicit: parse the strict wire, check positive format
parameters, recompute the endpoints as exact `Fraction` values with floor,
ceiling and the symmetric clamp, then check endpoint order. Invalid wire
values never reach the fraction computation. The recomputed values are
internal and are not trusted wire fields.

The six declared facts are recomputed from the wire values:

```text
rational_wire_parsed
positive_format_parameters
endpoints_recomputed
endpoints_ordered
endpoint_order_witness_recomputed
stage5_extracted_endpoint_order_holds
```

`endpoints_ordered` is `True` iff both supplied endpoints equal the recomputed
mirror endpoints and the recomputed down endpoint is at most the recomputed up
endpoint. `endpoint_order_witness_recomputed` is the conjunction of the four
preceding facts, and `stage5_extracted_endpoint_order_holds` mirrors it. False,
missing or mismatched facts are rejected. The checker never reads
`is_certified` or declared conformance flags.

## Scope boundary

- The existing claim `kernel.stage5_reference_rounding.v1`, its checker and
  `proofs/kernel/Stage5Reference.lean` are unchanged. No proof digest of an
  existing theorem is modified.
- `stage5_reference` remains a reference oracle, not proof of compiled
  conformance. No generated C, `cc` version or flags, `.so` digest, native
  symbol, Cython, LLVM, hardware `fenv`, libm, IEEE-754 rounding, real `double`,
  overflow/underflow policy, NaN/Infinity or general arbitrary-precision
  operator is claimed.
- Steps 2–3 of the accepted D4 protocol do not apply to this proof-only slice:
  no C is generated, no `.so` is loaded and no native witness is consumed.
  They remain mandatory for later WP-5 slices that use native artifacts.
- External hypotheses
  `cython_conformance_is_a_regression_bridge_not_a_kernel_proof` and
  `proof_inputs_faithfully_serialize_the_mathematical_objects` remain in force.
  This slice removes or narrows neither.
- Manifest stays `stage6`/`declared`; freeze tag, toolchain pin and the five
  `ORACLE_NON_CLAIMS` are unchanged. One allowed bound claim is added
  (73→74). `external_hypotheses` is empty for this theorem. C5 stays open.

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
