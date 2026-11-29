# POST Stage 6: exp rational witness enclosure

This document records the second scoped WP-4 slice. The envelope remains
`stage6`/`declared`. This is not a Level 3 declaration, not a strict GATE-3
pass, and not a GATE-4 pass: C3 remains open until `log`, `sin` and `cos` are
discharged.

## Claim and theorem

- Bound claim: `kernel.exp_rational_witness_enclosure.v1`
- Lean theorem: `exp_rational_witness_enclosure`
- Proof file: `kernel/ExpRationalWitness.lean`
- Python checker: `ip.check_exp_rational_witness_enclosure_proof`
- POST document: `proofs/POST_STAGE6_EXP_RATIONAL_WITNESS_ENCLOSURE.md`

For rational `argument` with `|argument| ≤ 1`, positive natural `order`, and
rational endpoints `lo`, `hi`, Mathlib's pinned `Real.exp_bound` proves

```text
|exp x - S_n(x)| ≤ R_n(x)
S_n(x) = Σ_{m<n} x^m / m.factorial
R_n(x) = |x|^n * (n+1) / (n.factorial * n)
```

When the exact rational witness values satisfy `lo ≤ S_n(argument) - R_n`
and `S_n(argument) + R_n ≤ hi`, the theorem concludes
`(lo : ℝ) ≤ Real.exp (argument : ℝ) ≤ (hi : ℝ)`. The proof uses
`Real.exp_bound`, `abs_sub_le_iff` and exact casts from rational finite sums.
It has no `sorry`, `admit`, `unsafe` or `axiom` declaration. The theorem is a
conditional unit-ball enclosure; it proves no global argument reduction,
dyadic generator or precision-width bound.

## Checker contract

The checker reads the envelope once and requires exact built-in `str` fields
for `claim`, `checker_version` and `inputs_hash`, plus a built-in `dict`
`proof`. Subclasses are rejected before digest comparison. Rational wire
values have exactly the shape `{'numerator': <int>, 'denominator': <int>}`
with exact built-in integers and a positive denominator; booleans, floats,
strings, `Fraction` objects and numeric subclasses are rejected. `order` is an
exact built-in positive integer, not a `bool`, float, string, `Fraction` or
numeric subclass. Unknown plain top-level fields are ignored.

The checker recomputes the Taylor partial sum and the Mathlib remainder with
exact `Fraction` arithmetic and derives every declared fact from the supplied
wire values. `exp_witness_recomputed` is the conjunction of the seven preceding
recomputed validity facts. False, missing or mismatched facts are rejected.
The checker never reads `is_certified` or declared conformance flags. Focused
tests cover false and missing facts, subclassed wire values, invalid
denominators, non-positive orders, arguments outside the unit ball, stale
hashes, foreign claims and checker versions, stateful envelopes, non-plain
expected hashes, unknown plain fields and direct/trusted-base parity.

## Scope boundary

- The weak `exp` transfer in `kernel/ElementaryTransfer.lean` and the existing
  outward-rounding claims are unchanged. No existing claim is replaced or
  weakened.
- No theorem about `log`, `sin` or `cos` is added. No series-remainder
  generality beyond the fixed `Real.exp_bound` remainder, compiled `exp`,
  libm, Cython, LLVM, IEEE-754 rounding, `fenv`, NaN/Infinity,
  overflow/underflow, hardware exponential, real `double`, arbitrary
  argument reduction or global precision claim is made.
- External hypothesis `rational_enclosures_for_exp_log_sin_and_cos_are_sound`
  remains in force. This slice adds a separate machine-checked unit-ball
  theorem; it does not remove or narrow that hypothesis.
- Manifest stays `stage6`/`declared`; freeze tag, toolchain pin and the five
  `ORACLE_NON_CLAIMS` are unchanged. One allowed bound claim is added
  (69→70). `external_hypotheses` is empty for this theorem.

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
