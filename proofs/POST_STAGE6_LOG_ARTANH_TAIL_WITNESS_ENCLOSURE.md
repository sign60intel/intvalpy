# POST Stage 6: log artanh-tail rational witness enclosure

This document records the third scoped WP-4 slice. The envelope remains
`stage6`/`declared`. This is not a Level 3 declaration, not a strict GATE-3
pass, and not a GATE-4 pass: C3 remains open until `sin` and `cos` are
discharged.

## Claim and theorem

- Bound claim: `kernel.log_artanh_tail_rational_witness_enclosure.v1`
- Lean theorem: `log_artanh_tail_rational_witness_enclosure`
- Proof file: `kernel/LogArtanhTailWitness.lean`
- Python checker: `ip.check_log_artanh_tail_witness_enclosure_proof`
- POST document: `proofs/POST_STAGE6_LOG_ARTANH_TAIL_WITNESS_ENCLOSURE.md`

For rational `argument` in `[1, 2]`, positive natural `order`, and rational
endpoints `lo`, `hi`, let

```text
z   = (argument - 1) / (argument + 1)
S_n = Σ_{i<n} z^(2*i+1) / (2*i+1)
R_n = z^(2*n+1) / (1 - z^2)
```

Pinned Mathlib proves `log x = 2 * artanh ((x-1)/(x+1))` for `x ≥ 0`, and
`S_n ≤ artanh z ≤ S_n + R_n` for `0 ≤ z < 1`. When the exact rational witness
values satisfy `lo ≤ 2*S_n` and `2*S_n + 2*R_n ≤ hi`, the theorem concludes
`(lo : ℝ) ≤ Real.log (argument : ℝ) ≤ (hi : ℝ)`. The proof uses
`Real.log_eq_two_mul_artanh`, `Real.sum_range_le_artanh`,
`Real.artanh_le_sum_range_add` and exact casts from rational expressions. It
has no `sorry`, `admit`, `unsafe` or `axiom` declaration.

The remainder is the ready-made Mathlib remainder; it has no extra `(2*n+1)`
divisor. This slice does not reproduce the tighter Oracle-style remainder in
the older `_log_enclosure` helper, and that helper is unchanged.

## Checker contract

The checker reads the envelope once and requires exact built-in `str` fields
for `claim`, `checker_version` and `inputs_hash`, plus a built-in `dict`
`proof`. Subclasses are rejected before digest comparison. Rational wire
values have exactly the shape `{'numerator': <int>, 'denominator': <int>}`
with exact built-in integers and a positive denominator; booleans, floats,
strings, `Fraction` objects and numeric subclasses are rejected. `order` is an
exact built-in positive integer, not a `bool`, float, string, `Fraction` or
numeric subclass. Unknown plain top-level fields are ignored.

Guard order is explicit: the checker parses the strict wire values, checks
`argument_in_bracket`, checks `z_nonneg` and `z_lt_one`, and only then computes
`z`, `S_n` and `R_n` with exact `Fraction` arithmetic. An out-of-range argument
returns a failed check with downstream facts false; no division is attempted
on `argument + 1 = 0` or `1 - z^2 = 0`. For accepted arguments,
`argument + 1 ≥ 2` and `1 - z^2 ≥ 8/9 > 0`.

The nine declared facts are recomputed from the wire values. The finite sum
and tail are internal recomputations, not trusted wire fields.
`log_witness_recomputed` is the conjunction of the seven preceding facts.
False, missing or mismatched facts are rejected. The checker never reads
`is_certified` or declared conformance flags.

## Scope boundary

- The weak `log` transfer in `kernel/ElementaryTransfer.lean` and the existing
  outward-rounding claims are unchanged. No existing claim is replaced or
  weakened.
- No dyadic exponent, `log 2` recombination, global argument reduction,
  compiled log, libm, Cython, LLVM, hardware logarithm, IEEE-754 rounding,
  `fenv`, NaN/Infinity, overflow/underflow, real `double` or general
  arbitrary-precision log operator is claimed.
- No theorem about `sin` or `cos` is added.
- External hypothesis `rational_enclosures_for_exp_log_sin_and_cos_are_sound`
  remains in force. This slice adds a separate machine-checked unit-interval
  theorem; it does not remove or narrow that hypothesis.
- Manifest stays `stage6`/`declared`; freeze tag, toolchain pin and the five
  `ORACLE_NON_CLAIMS` are unchanged. One allowed bound claim is added
  (70→71). `external_hypotheses` is empty for this theorem.

## Excluded claims

The theorem-level excluded-claim list is unchanged from the inherited `sqrt`
and `exp` slices and is byte-identical in the Python spec, registry, manifest,
generated docs and this POST document:

```text
verified_compiled_kernel
IEEE_754_rounding
Cython_extension_conformance
transcendental_operations
machine_checked_series_remainders
verified_libm_conformance
global_argument_reduction
```
