# POST Stage 6: binary64 positive-normal division enclosure

This document records the scope of WP-3 slice 3c4. The envelope remains
`stage6`/`declared`; this is not a Level 3 declaration.

## Claim and theorem

- Bound claim: `kernel.binary64_positive_normal_division.v1`
- Lean theorem: `binary64_positive_normal_division_outward`
- Proof file: `kernel/Binary64PositiveNormalDivision.lean`
- Python checker: `ip.check_binary64_positive_normal_division_proof`

For two positive normal bit patterns with `sign = false`, common exponent
field `E` (`1 ≤ E ≤ 2044`), mantissas `mL, mR < 2^52`, and certificate witnesses
`F`, `k` with `1 ≤ F ≤ 2045` and `F + k = 1023`, let

```text
left  = (2^52 + mL) * 2^((E : ℤ) - 1075)
right = (2^52 + mR) * 2^((E : ℤ) - 1075)
s     = 2^52
div   = 2^(52 + k)
quotient = left / right = (s + mL) / (s + mR)
```

The input steps cancel exactly. The checker requires the exact rational range
witness

```text
(s : ℚ) ≤ (2 : ℚ)^(52 + k) * ((s + mL : ℚ) / (s + mR : ℚ)) ≤ (2^53 : ℚ) - 1
```

Because `1 / step(F) = 2^(1075 - F) = 2^(52 + k)`,

```text
scaledMantissa F quotient =
  (2 : ℚ)^(52 + k) * ((s + mL : ℚ) / (s + mR : ℚ)) - s ∈ [0, s - 1]
```

so the accepted slice 3b theorem gives canonical positive-normal bit
containers `down_bits` and `up_bits` in binade `F` with:

```text
decodePositiveNormal down_bits ≤ quotient
quotient ≤ decodePositiveNormal up_bits
```

The quotient need not be an integer, so this is an enclosure, not an assertion
that the quotient is representable. With `k ≥ 0`, the only witnesses satisfying
the range are `F = 1023, k = 0` when `mL ≥ mR`, and `F = 1022, k = 1` when
`mL < mR`; the checker enforces the general relation and range rather than
enumerating these cases.

## Checker semantics

The checker parses `exponent`, `output_exponent`, `shift`, bit fields and
rational numerators/denominators as exact integers; bools, floats and strings
are rejected. It recomputes both decodes, their exact `Fraction` quotient, the
exact shifted quotient `2^(52 + k) * (s + mL)/(s + mR)` and its range, the
output-binade step, scaled significand, its equality with the shifted quotient
minus `s`, floor/ceil mantissas, both bit patterns, both endpoint decodes and
both inequalities. A shift outside the declared binade range is rejected before
exponentiation.

Every declared `checked_facts` value (21 fields) must match the recomputation
and be exactly `True`. Malformed fields, `F + k != 1023`, negative shifts,
wrong input or output exponents, out-of-range input significands (including a
mantissa of `-2^52` that would otherwise create a zero significand
denominator), shifted quotients outside `[2^52, 2^53 - 1]`, substituted values,
false/missing facts, stale hashes, foreign claims/checker versions and
declared-conformance flags are rejected without raising an exception.

Python checks for this slice were run from `/tmp/opencode` against the freshly
installed wheel before the generated extension and `build/` directory were
removed, as required by the local workflow. Consequently the source tree does
not import `intvalpy` directly after cleanup; that absence is expected and is
not a checker failure.

## Boundaries

This slice does not claim:

- full binary64 division or arithmetic `+ - × /`;
- multiplication, addition or subtraction;
- exact representability of the quotient or a single canonical rounding mode;
- division by zero, zero or subnormal denominators, NaN or Infinity;
- general renormalization or binade selection for arbitrary binary64 inputs;
- overflow, underflow or subnormal patterns;
- IEEE rounding modes, process `fenv`, exception flags or current state;
- LLVM/Cython/compiled conformance or observed double endpoints;
- arbitrary `Fraction → bits` conversion;
- removal of `IEEE_754_rounding` from `excluded_claims`;
- any `verified` status or a Level 3 declaration.

The proof has no `sorry`, `admit`, `unsafe` or `axiom` declarations. Its axioms
are `propext`, `Classical.choice` and `Quot.sound`. `external_hypotheses` is
empty. The manifest keeps `stage6`/`declared`, the freeze tag, the toolchain pin
and `ORACLE_NON_CLAIMS` unchanged, and adds exactly one allowed claim.
