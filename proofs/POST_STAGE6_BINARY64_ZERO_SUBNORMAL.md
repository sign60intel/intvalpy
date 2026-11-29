# POST Stage 6: binary64 zero/subnormal enclosure

This document records the scope of WP-3 slice 3d1. The envelope remains
`stage6`/`declared`; this is not a Level 3 declaration.

## Claim and theorem

- Bound claim: `kernel.binary64_zero_subnormal.v1`
- Lean theorem: `binary64_zero_subnormal_outward`
- Proof file: `kernel/Binary64ZeroSubnormal.lean`
- Python checker: `ip.check_binary64_zero_subnormal_proof`

The declared grid is the positive zero/subnormal binary64 grid:

```text
step0 = 2^-1074
scaled x = x / step0
0 <= scaled x <= 2^52 - 1
```

For an exact rational `x` in that checked range, the theorem forms the canonical
exponent-zero containers with significands `floor(scaled x)` and
`ceil(scaled x)`. It proves

```text
decodeSubnormal down_bits <= x <= decodeSubnormal up_bits
```

because `x = scaled x * step0`, `floor <= scaled <= ceil` and `step0 > 0`.
Significand `0` is positive zero and significands `1 ... 2^52 - 1` are positive
subnormal values. A helper lemma proves that a canonical exponent-zero container
decodes to zero exactly when its significand is zero. The value need not be
representable, so this is an enclosure, not an exact `Fraction → bits`
conversion.

## Checker semantics

The checker parses `value`, `down_value` and `up_value` as strict integer
numerator/denominator pairs, `down_bits`/`up_bits` as strict bit dictionaries
with `sign = false`, and `down_kind`/`up_kind` as exact strings `'zero'` or
`'subnormal'`. Bools, floats and strings are rejected for integer fields;
non-string classifications are rejected.

It independently recomputes `step0 = 1 / 2^1074`, the exact `Fraction` scaling,
the declared range, floor/ceil significands, canonical bit containers, both
classifications, both endpoint decodes and both enclosure inequalities. Every
declared `checked_facts` value (14 fields) must match the recomputation and be
exactly `True`. Malformed fields, out-of-range scaled values, non-zero output
exponents, negative or too-large significands, wrong classifications,
substituted values, false/missing facts, stale hashes, foreign claims/checker
versions and declared-conformance flags are rejected without reading those
flags and without raising an exception.

Python checks for this slice were run from `/tmp/opencode` against the freshly
installed wheel before the generated extension and `build/` directory were
removed, as required by the local workflow. Consequently the source tree does
not import `intvalpy` directly after cleanup; that absence is expected and is
not a checker failure.

## Boundaries

This slice does not claim:

- the normal/subnormal transition or renormalization into a normal binade;
- overflow, underflow or underflow-exception policy;
- NaN/Infinity, negative zero or negative subnormal patterns;
- arithmetic `+ - × /`, addition, subtraction, multiplication or division;
- exact representability of an arbitrary rational on the subnormal grid;
- full binary64 outward rounding, a canonical rounding mode or IEEE
  rounding-mode conformance;
- arbitrary `Fraction → bits` conversion outside the declared range;
- LLVM/Cython/compiled conformance or observed double endpoints;
- removal of `IEEE_754_rounding` from `excluded_claims`;
- any `verified` status or a Level 3 declaration.

The compound non-claim `overflow_underflow_subnormal` and the generic
`binary64_outward_rounding` non-claim are intentionally omitted only for this
narrow claim and replaced by the precise tokens `overflow_underflow_policy`,
`underflow_exception_model`, `normal_subnormal_transition`,
`full_binary64_outward_rounding` and `rounding_mode_conformance`. The 3a, 3b,
3c1, 3c2, 3c3 and 3c4 boundaries are unchanged.

The proof has no `sorry`, `admit`, `unsafe` or `axiom` declarations. Its axioms
are `propext`, `Classical.choice` and `Quot.sound`. `external_hypotheses` is
empty. The manifest keeps `stage6`/`declared`, the freeze tag, the toolchain pin
and `ORACLE_NON_CLAIMS` unchanged, and adds exactly one allowed claim.
