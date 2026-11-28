# POST Stage 6: binary64 positive-normal multiplication enclosure

This document records the scope of WP-3 slice 3c3. The envelope remains
`stage6`/`declared`; this is not a Level 3 declaration.

## Claim and theorem

- Bound claim: `kernel.binary64_positive_normal_multiplication.v1`
- Lean theorem: `binary64_positive_normal_multiplication_outward`
- Proof file: `kernel/Binary64PositiveNormalMultiplication.lean`
- Python checker: `ip.check_binary64_positive_normal_multiplication_proof`

For two positive normal bit patterns with `sign = false`, common exponent
field `E` (`1 ≤ E ≤ 2044`), mantissas `mL, mR < 2^52`, and certificate witnesses
`F`, `k` with `1 ≤ F ≤ 2045` and `F + 1075 = 2 * E + k`, let

```text
left  = (2^52 + mL) * 2^((E : ℤ) - 1075)
right = (2^52 + mR) * 2^((E : ℤ) - 1075)
P     = (2^52 + mL) * (2^52 + mR)
diff  = (2 : ℚ)^k
product = left * right
```

The checker requires the exact rational range witness

```text
(2^52 : ℚ) ≤ (P : ℚ) / diff ≤ (2^53 : ℚ) - 1
```

Since `step(E)^2 / step(F) = 2^(-k)`,

```text
scaledMantissa F product = (P : ℚ) / diff - (2^52 : ℚ) ∈ [0, 2^52 - 1]
```

so the accepted slice 3b theorem gives canonical positive-normal bit
containers `down_bits` and `up_bits` in binade `F` with:

```text
decodePositiveNormal down_bits ≤ product
product ≤ decodePositiveNormal up_bits
```

The quotient `P / 2^k` need not be an integer, so this is an enclosure, not an
assertion that the product is representable. The range witness excludes
`k = 0` and binades outside the declared output range.

## Checker semantics

The checker parses `exponent`, `output_exponent`, `shift`, bit fields and
rational numerators/denominators as exact integers; bools, floats and strings
are rejected. It recomputes both decodes, their exact `Fraction` product, the
integer significand product `P`, the exact rational `P / 2^k` and its range, the
output-binade step, scaled significand, its equality with `P / 2^k - 2^52`,
floor/ceil mantissas, both bit patterns, both endpoint decodes and both
inequalities. A shift outside the declared binade range is rejected before
exponentiation.

Every declared `checked_facts` value (21 fields) must match the recomputation
and be exactly `True`. Malformed fields, `F + 1075 != 2 * E + k`, wrong input
or output exponents, shifted products outside `[2^52, 2^53 - 1]`, substituted
values, false/missing facts, stale hashes, foreign claims/checker versions and
declared-conformance flags are rejected.

## Boundaries

This slice does not claim:

- full binary64 multiplication or arithmetic `+ - × /`;
- addition, subtraction, division or division-by-zero policy;
- exact representability of the product or a single canonical rounding mode;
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
