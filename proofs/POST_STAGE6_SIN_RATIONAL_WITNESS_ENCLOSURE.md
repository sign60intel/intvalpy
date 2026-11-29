# POST Stage 6: sin rational witness enclosure

This document records the fifth scoped WP-4 slice. The envelope remains
`stage6`/`declared`. This is not a Level 3 declaration, not a strict GATE-3
pass, and not a GATE-4 pass. C3 remains open until the remaining transcendental
work is discharged; the `cos` slice stays separate.

## Claim and theorem

- Bound claim: `kernel.sin_rational_witness_enclosure.v1`
- Lean theorem: `sin_rational_witness_enclosure`
- Proof file: `kernel/SinRationalWitness.lean`
- Python checker: `ip.check_sin_rational_witness_enclosure_proof`
- POST document: `proofs/POST_STAGE6_SIN_RATIONAL_WITNESS_ENCLOSURE.md`

For rational `argument` with `|argument| ≤ 1`, positive natural `order`, and
rational endpoints `lo`, `hi`, let `m = |argument|` and

```text
S_n = Σ_{i<n} (-1)^i * m^(2*i+1) / (2*i+1)!
R_n = m^(2*n+1) / (2*n+1)!
```

On `[0, 1]` the terms `f i = m^(2*i+1)/(2*i+1)!` are nonnegative, antitone and
summable. Pinned Mathlib gives `Real.sin_eq_tsum`,
`Real.summable_pow_div_factorial` composed with `i ↦ 2*i+1`, and
`alternating_series_error_bound`, yielding `S_n ≤ sin m ≤ S_n + R_n`. The
theorem splits on the parsed sign of `argument`: for `argument ≥ 0` it rewrites
`m = argument`, while for `argument < 0` it rewrites the cast as
`(argument : ℝ) = -m` and applies `Real.sin_neg`. The accepted witness bracket
is therefore

```text
argument >= 0 : [S_n - R_n, S_n + R_n]
argument <  0 : [-(S_n + R_n), -(S_n - R_n)]
```

and the theorem concludes `(lo : ℝ) ≤ Real.sin (argument : ℝ) ≤ (hi : ℝ)`.
Rational sums and remainders are cast through `ℚ → ℝ` explicitly. The proof has
no `sorry`, `admit`, `unsafe` or `axiom` declaration.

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

Guard order is explicit: the checker parses the strict wire values (where
non-positive or non-integer orders are already rejected), re-checks
`order_positive` as defense-in-depth, checks `argument_in_unit_ball`, and only
then computes the sign branch, magnitude, `S_n` and `R_n` with exact `Fraction`
arithmetic. An out-of-unit-ball argument returns a failed check with downstream
facts false; no factorial is computed on an invalid wire. For accepted
arguments `|argument| ≤ 1`, so `m ∈ [0, 1]` and both `S_n` and `R_n` are finite
exact rationals with `R_n ≥ 0`.

The nine declared facts are recomputed from the wire values. `m`, `S_n` and
`R_n` are internal recomputations, not trusted wire fields.
`sign_branch_recomputed` records that the checker selected the nonnegative or
negative bracket orientation from the parsed argument.
`series_terms_recomputed` records successful exact computation of `m`, `S_n`
and `R_n`. `lower_witness_recomputed` and `upper_witness_recomputed` verify the
oriented bracket. `sin_witness_recomputed` is the conjunction of the seven
preceding facts, and `sin_rational_witness_enclosure_holds` mirrors it. False,
missing or mismatched facts are rejected. The checker never reads
`is_certified` or declared conformance flags.

## Scope boundary

- The weak `sin` transfer in `kernel/ElementaryTransfer.lean` and the existing
  outward-rounding claims are unchanged. No existing claim is replaced or
  weakened.
- No theorem about `cos` is added. The parity-aware helper
  `_alternating_enclosure` is not changed by this slice.
- Sign handling is limited to the two explicit bracket orientations above and
  `Real.sin_neg`. No periodic or `pi` reduction, dyadic precision generator,
  compiled sine, libm, Cython, LLVM, hardware sine, IEEE-754 rounding, `fenv`,
  NaN/Infinity, overflow/underflow, real `double` or general arbitrary-precision
  sine operator is claimed.
- External hypothesis `rational_enclosures_for_exp_log_sin_and_cos_are_sound`
  remains in force. This slice adds a separate machine-checked unit-ball
  theorem; it does not remove or narrow that hypothesis.
- Manifest stays `stage6`/`declared`; freeze tag, toolchain pin and the five
  `ORACLE_NON_CLAIMS` are unchanged. One allowed bound claim is added
  (72→73). `external_hypotheses` is empty for this theorem.

## Excluded claims

The theorem-level excluded-claim list is unchanged from the inherited `sqrt`,
`exp`, `log` and `cos` slices and is byte-identical in the Python spec,
registry, manifest, generated docs and this POST document:

```text
verified_compiled_kernel
IEEE_754_rounding
Cython_extension_conformance
transcendental_operations
machine_checked_series_remainders
verified_libm_conformance
global_argument_reduction
```
