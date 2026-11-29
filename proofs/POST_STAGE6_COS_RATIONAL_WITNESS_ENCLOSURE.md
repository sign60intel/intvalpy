# POST Stage 6: cos rational witness enclosure

This document records the fourth scoped WP-4 slice. The envelope remains
`stage6`/`declared`. This is not a Level 3 declaration, not a strict GATE-3
pass, and not a GATE-4 pass. C3 remains open until the remaining transcendental
work is discharged; `sin` is deliberately deferred to its own slice.

## Claim and theorem

- Bound claim: `kernel.cos_rational_witness_enclosure.v1`
- Lean theorem: `cos_rational_witness_enclosure`
- Proof file: `kernel/CosRationalWitness.lean`
- Python checker: `ip.check_cos_rational_witness_enclosure_proof`
- POST document: `proofs/POST_STAGE6_COS_RATIONAL_WITNESS_ENCLOSURE.md`

For rational `argument` in `[0, 1]`, positive natural `order`, and rational
endpoints `lo`, `hi`, let

```text
S_n = Σ_{m<n} (-1)^m * argument^(2*m) / (2*m)!
R_n = argument^(2*n) / (2*n)!
```

On `[0, 1]` the terms `f n = argument^(2*n)/(2*n)!` are nonnegative, antitone
and summable. Pinned Mathlib gives
`Real.cos_eq_tsum : cos x = ∑' n, (-1)^n * x^(2*n)/(2*n)!` and
`alternating_series_error_bound`, which yields
`|cos x - S_n| ≤ R_n`. When the exact rational witness values satisfy
`lo ≤ S_n - R_n` and `S_n + R_n ≤ hi`, the theorem concludes
`(lo : ℝ) ≤ Real.cos (argument : ℝ) ≤ (hi : ℝ)`. The proof uses
`Real.summable_pow_div_factorial` composed with `n ↦ 2*n`,
`pow_le_pow_of_le_one`, `Nat.factorial_le`, `abs_sub_le_iff` and exact casts
from rational sums. It has no `sorry`, `admit`, `unsafe` or `axiom`
declaration.

The remainder is Mathlib's symmetric alternating-series remainder. This slice
does not reproduce the parity-aware one-sided bracket in the older
`_alternating_enclosure` helper, and that helper is unchanged.

## Checker contract

The checker reads the envelope once and requires exact built-in `str` fields
for `claim`, `checker_version` and `inputs_hash`, plus a built-in `dict`
`proof`. Subclasses are rejected before digest comparison. Rational wire
values have exactly the shape `{'numerator': <int>, 'denominator': <int>}`
with exact built-in integers and a positive denominator; booleans, floats,
strings, `Fraction` objects and numeric subclasses are rejected. `order` is an
exact built-in positive integer, not a `bool`, float, string, `Fraction` or
numeric subclass. Unknown plain fields inside `proof.inputs` are ignored;
envelope fields are checked strictly.

Guard order is explicit: the checker parses the strict wire values, checks
`order_positive` and `argument_in_unit_interval`, and only then computes `S_n`
and `R_n` with exact `Fraction` arithmetic. An out-of-range argument returns a failed check with
downstream facts false. For accepted arguments `0 ≤ argument ≤ 1`, so both
`S_n` and `R_n` are finite exact rationals and `R_n ≥ 0`.

The nine declared facts are recomputed from the wire values. The finite sum
and remainder are internal recomputations, not trusted wire fields.
`partial_sum_recomputed` and `remainder_recomputed` record successful exact
computation. `cos_witness_recomputed` is the conjunction of the seven
preceding facts, and `cos_rational_witness_enclosure_holds` mirrors it. False,
missing or mismatched facts are rejected. The checker never reads
`is_certified` or declared conformance flags.

## Scope boundary

- The weak `cos` transfer in `kernel/ElementaryTransfer.lean` and the existing
  outward-rounding claims are unchanged. No existing claim is replaced or
  weakened.
- No theorem about `sin` is added. The parity-aware helper
  `_alternating_enclosure` is not changed by this slice.
- No negative-argument reduction, sign reduction, `Real.cos_abs`, periodic or
  `pi` reduction, dyadic precision generator, compiled cosine, libm, Cython,
  LLVM, hardware cosine, IEEE-754 rounding, `fenv`, NaN/Infinity,
  overflow/underflow, real `double` or general arbitrary-precision cosine
  operator is claimed.
- External hypothesis `rational_enclosures_for_exp_log_sin_and_cos_are_sound`
  remains in force. This slice adds a separate machine-checked unit-interval
  theorem; it does not remove or narrow that hypothesis.
- Manifest stays `stage6`/`declared`; freeze tag, toolchain pin and the five
  `ORACLE_NON_CLAIMS` are unchanged. One allowed bound claim is added
  (71→72). `external_hypotheses` is empty for this theorem.

## Excluded claims

The theorem-level excluded-claim list is unchanged from the inherited `sqrt`,
`exp` and `log` slices and is byte-identical in the Python spec, registry,
manifest, generated docs and this POST document:

```text
verified_compiled_kernel
IEEE_754_rounding
Cython_extension_conformance
transcendental_operations
machine_checked_series_remainders
verified_libm_conformance
global_argument_reduction
```
