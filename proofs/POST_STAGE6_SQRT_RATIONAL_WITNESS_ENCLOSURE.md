# POST Stage 6: sqrt rational witness enclosure

This document records the first scoped WP-4 slice. The envelope remains
`stage6`/`declared`. This is not a Level 3 declaration, not a strict GATE-3
pass, and not a GATE-4 pass: C3 remains open until `exp`, `log`, `sin` and
`cos` are discharged.

## Claim and theorem

- Bound claim: `kernel.sqrt_rational_witness_enclosure.v1`
- Lean theorem: `sqrt_rational_witness_enclosure`
- Proof file: `kernel/SqrtRationalWitness.lean`
- Python checker: `ip.check_sqrt_rational_witness_enclosure_proof`
- POST document: `proofs/POST_STAGE6_SQRT_RATIONAL_WITNESS_ENCLOSURE.md`

For a nonnegative rational argument and rational endpoints `lo`, `hi` with
`0 <= lo`, `0 <= hi`, `lo^2 <= argument` and `argument <= hi^2`, Mathlib proves
`(lo : ℝ) <= Real.sqrt (argument : ℝ) <= (hi : ℝ)`. The proof uses
`Real.sq_sqrt`, `Real.sqrt_nonneg` and `Real.sqrt_le_left`; it has no
`sorry`, `admit`, `unsafe` or `axiom` declaration. The endpoints are supplied
as witnesses; this slice proves no dyadic generator or precision-width bound.

## Checker contract

The checker reads the envelope once and requires exact built-in `str` fields
for `claim`, `checker_version` and `inputs_hash`, plus a built-in `dict`
`proof`. Subclasses are rejected before digest comparison. Rational wire
values have exactly the shape `{'numerator': <int>, 'denominator': <int>}`
with exact built-in integers and a positive denominator; booleans, floats,
strings, `Fraction` objects and numeric subclasses are rejected. Unknown
plain top-level fields are ignored.

The checker recomputes all eight declared facts with exact `Fraction`
arithmetic and rejects any false, missing or mismatched fact. It never reads
`is_certified` or declared conformance flags. Focused tests cover false and
missing facts, subclassed wire values, invalid denominators, stale hashes,
foreign claims and checker versions, stateful envelopes, non-plain expected
hashes, unknown plain fields and direct/trusted-base parity.

## Scope boundary

- The weak `sqrt` bound in `kernel/SqrtOutward.lean` and the directed-rounding
  transfer in `kernel/ElementaryTransfer.lean` are unchanged. No existing
  claim is replaced or weakened.
- No theorem about `exp`, `log`, `sin` or `cos` is included. No series
  remainder, compiled `sqrt`, libm, Cython, LLVM, IEEE-754 rounding, `fenv`,
  NaN/Infinity, overflow/underflow, hardware `SQRTSD`, real `double` or global
  argument reduction is claimed.
- External hypothesis `rational_enclosures_for_exp_log_sin_and_cos_are_sound`
  remains in force; its existing exclusion of `sqrt` is preserved.
- Manifest stays `stage6`/`declared`; freeze tag, toolchain pin and the five
  `ORACLE_NON_CLAIMS` are unchanged. One allowed bound claim is added
  (68→69). `external_hypotheses` is empty for this theorem.

## Excluded claims

The theorem-level excluded-claim list is unchanged from the inherited `sqrt`
slice and is byte-identical in the Python spec, registry, manifest, generated
docs and this POST document:

```text
verified_compiled_kernel
IEEE_754_rounding
Cython_extension_conformance
transcendental_operations
machine_checked_series_remainders
verified_libm_conformance
global_argument_reduction
```
