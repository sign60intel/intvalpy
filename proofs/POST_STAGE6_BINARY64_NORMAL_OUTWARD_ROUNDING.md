# POST Stage 6: binary64 positive-normal outward rounding

This document records the scope of WP-3 slice 3b. The envelope remains
`stage6`/`declared`; this is not a Level 3 declaration.

## Claim and theorem

- Bound claim: `kernel.binary64_normal_outward_rounding.v1`
- Lean theorem: `binary64_positive_normal_outward_rounding`
- Proof file: `kernel/Binary64OutwardRounding.lean`
- Python checker: `ip.check_binary64_normal_outward_rounding_proof`

For an exponent field `1 ≤ E ≤ 2045` and an exact rational value `x` with

```text
step   = 2^((E : ℤ) - 1075)
scaled = x / step - 2^52
0 ≤ scaled ≤ 2^52 - 1
```

the canonical positive-normal bit patterns are obtained from
`floor(scaled)` and `ceil(scaled)`. The theorem proves:

```text
decodePositiveNormal(roundDownPositiveNormal(E, x, proofs)) ≤ x
x ≤ decodePositiveNormal(roundUpPositiveNormal(E, x, proofs))
```

The exponent is computed in `ℤ`. The theorem covers one declared positive
normal binade and does not cross into the top binade or the zero/subnormal
classes.

## Checker semantics

The checker parses `exponent` and all mantissas as exact integers, and all
values as strict positive-denominator integer rational pairs. It independently
recomputes the step, scaled significand, floor/ceil mantissas, the two bit
patterns, the two decoded endpoints and both enclosure inequalities.

Every declared `checked_facts` value must match the recomputed value and be
exactly `True`. Float, string and non-rational fields, out-of-range exponents
or scaled significands, substituted bit patterns or values, false/missing
facts, stale hashes, foreign claims/checker versions and `is_certified` or
declared-conformance flags are rejected.

## Boundaries

This slice does not claim:

- full binary64 outward rounding or IEEE rounding-mode conformance;
- binary64 arithmetic `+ - × /`;
- division rounding or arbitrary rational-to-binary64 conversion;
- overflow, underflow, subnormal, NaN or Infinity;
- process-wide `fenv`, exception flags or LLVM/Cython conformance;
- removal of `IEEE_754_rounding` from `excluded_claims`;
- any `verified` status or a Level 3 declaration.

The proof has no `sorry`, `admit`, `unsafe` or `axiom` declarations. Its axioms
are `propext`, `Classical.choice` and `Quot.sound`. `external_hypotheses` is
empty. The manifest keeps `stage6`/`declared`, the freeze tag, the toolchain pin
and `ORACLE_NON_CLAIMS` unchanged, and adds exactly one allowed claim.
