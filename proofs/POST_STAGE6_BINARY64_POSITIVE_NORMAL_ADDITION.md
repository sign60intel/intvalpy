# POST Stage 6: binary64 positive-normal addition enclosure

This document records the scope of WP-3 slice 3c1. The envelope remains
`stage6`/`declared`; this is not a Level 3 declaration.

## Claim and theorem

- Bound claim: `kernel.binary64_positive_normal_addition.v1`
- Lean theorem: `binary64_positive_normal_addition_outward`
- Proof file: `kernel/Binary64PositiveNormalAddition.lean`
- Python checker: `ip.check_binary64_positive_normal_addition_proof`

For two positive normal bit patterns with `sign = false`, common exponent
field `1 ≤ E ≤ 2044` and mantissas `mL, mR < 2^52`, let

```text
left  = (2^52 + mL) * 2^((E : ℤ) - 1075)
right = (2^52 + mR) * 2^((E : ℤ) - 1075)
sum   = left + right
```

Because `step(E + 1) = 2 * step(E)`,

```text
scaledMantissa (E + 1) sum = (mL + mR) / 2
```

which lies in `[0, 2^52 - 1]`. The accepted slice 3b theorem then gives
canonical positive-normal bit containers `down_bits` and `up_bits` in binade
`E + 1` with:

```text
decodePositiveNormal down_bits ≤ sum
sum ≤ decodePositiveNormal up_bits
```

## Checker semantics

The checker parses `exponent`, bit fields and rational numerators/denominators
as exact integers; bools, floats and strings are rejected. It recomputes both
decodes, their exact `Fraction` sum, the output-binade step, scaled
significand, floor/ceil mantissas, both bit patterns, both endpoint decodes and
both inequalities.

Every declared `checked_facts` value must match the recomputation and be
exactly `True`. Malformed fields, input patterns outside positive-normal form,
wrong input/output exponents, substituted values, false/missing facts, stale
hashes, foreign claims/checker versions and declared-conformance flags are
rejected.

## Boundaries

This slice does not claim:

- full binary64 addition or arithmetic `+ - × /`;
- subtraction, multiplication, division or division-by-zero policy;
- binade selection or renormalization for arbitrary binary64 inputs;
- overflow, underflow, subnormal, NaN or Infinity;
- IEEE rounding modes, process `fenv`, exception flags or current state;
- LLVM/Cython/compiled conformance or observed double endpoints;
- arbitrary `Fraction → bits` conversion;
- removal of `IEEE_754_rounding` from `excluded_claims`;
- any `verified` status or a Level 3 declaration.

The proof has no `sorry`, `admit`, `unsafe` or `axiom` declarations. Its axioms
are `propext`, `Classical.choice` and `Quot.sound`. `external_hypotheses` is
empty. The manifest keeps `stage6`/`declared`, the freeze tag, the toolchain pin
and `ORACLE_NON_CLAIMS` unchanged, and adds exactly one allowed claim.
