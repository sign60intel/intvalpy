# POST Stage 6: binary64 positive-normal subtraction enclosure

This document records the scope of WP-3 slice 3c2. The envelope remains
`stage6`/`declared`; this is not a Level 3 declaration.

## Claim and theorem

- Bound claim: `kernel.binary64_positive_normal_subtraction.v1`
- Lean theorem: `binary64_positive_normal_subtraction_outward`
- Proof file: `kernel/Binary64PositiveNormalSubtraction.lean`
- Python checker: `ip.check_binary64_positive_normal_subtraction_proof`

For two positive normal bit patterns with `sign = false`, common exponent
field `E` (`1 ≤ E ≤ 2044`), mantissas `mR ≤ mL < 2^52`, and certificate
witnesses `F`, `k` with `1 ≤ F ≤ 2045` and `E = F + k`, let

```text
left  = (2^52 + mL) * 2^((E : ℤ) - 1075)
right = (2^52 + mR) * 2^((E : ℤ) - 1075)
diff  = left - right
d     = mL - mR
```

The checker requires `2^52 ≤ d * 2^k ≤ 2^53 - 1`. Since
`step(E) = 2^k * step(F)`,

```text
scaledMantissa F diff = d * 2^k - 2^52 ∈ [0, 2^52 - 1]
```

so the accepted slice 3b theorem gives canonical positive-normal bit
containers `down_bits` and `up_bits` in binade `F` with:

```text
decodePositiveNormal down_bits ≤ diff
diff ≤ decodePositiveNormal up_bits
```

The range witness excludes `d = 0` and `k = 0`, so zero and degenerate
shifts are not part of this claim.

## Checker semantics

The checker parses `exponent`, `output_exponent`, `shift`, bit fields and
rational numerators/denominators as exact integers; bools, floats and strings
are rejected. It recomputes both decodes, their exact `Fraction` difference,
the integer difference and its shifted range, the output-binade step, scaled
significand, its equality with `d * 2^k - 2^52`, floor/ceil mantissas, both bit
patterns, both endpoint decodes and both inequalities.

Every declared `checked_facts` value (22 fields) must match the recomputation
and be exactly `True`. Malformed fields, `mR > mL`, `E != F + k`, wrong input
or output exponents, shifted differences outside `[2^52, 2^53 - 1]`,
substituted values, false/missing facts, stale hashes, foreign
claims/checker versions and declared-conformance flags are rejected.

## Boundaries

This slice does not claim:

- full binary64 subtraction or arithmetic `+ - × /`;
- addition, multiplication, division or division-by-zero policy;
- zero or negative differences, signed zero, or any `sign = true` pattern;
- general renormalization or binade selection for arbitrary binary64 inputs;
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
