# POST Stage 6: binary64 positive-normal decode core

This document records the scope of WP-3 slice 3a. The envelope remains
`stage6`/`declared`; this is not a Level 3 declaration.

## Claim and theorem

- Bound claim: `kernel.binary64_positive_normal_decode.v1`
- Lean theorem: `binary64_positive_normal_decode_encode`
- Proof file: `kernel/Binary64PositiveNormal.lean`
- Python checker: `ip.check_binary64_positive_normal_decode_proof`

The executable bitwise container stores `sign : Bool`, `exponent : Nat` and
`mantissa : Nat`. Slice 3a covers only positive normal finite patterns:
`sign = false`, `1 ≤ exponent ≤ 2046`, `mantissa < 2^52`. For each such pattern,

```text
decodePositiveNormal(encodePositiveNormal(e, m, proofs))
  = (2^52 + m) * 2^((e : ℤ) - 1075)
```

The exponent is computed in `ℤ`, so negative exponents are not saturated by
`Nat` subtraction. This is an exact rational decode/encode round-trip; it is
not a conversion from an arbitrary rational number to binary64.

## Checker semantics

The wire format uses exact integer fields; `value` is a strict rational pair
`{numerator: int, denominator: int > 0}` parsed into `Fraction`. Float, string
and non-integer inputs are rejected. The checker independently recomputes the
bit-field validity facts and the exact decode using integer powers of two, then
compares every declared `checked_facts` value with the recomputed value.

It additionally requires the integrity facts `bits_decoded`,
`value_rational_holds`, `value_matches_recomputed`, `decode_encode_holds` and
`binary64_positive_normal_decode_holds` to be exactly `True`. Therefore invalid
patterns, substituted values, false facts, stale hashes, other claims, other
checker versions and attempts to influence acceptance via `is_certified` or
declared conformance flags are rejected.

## Boundaries

This slice does not claim:

- outward rounding or IEEE-754 conformance;
- binary64 arithmetic `+ - × /`;
- overflow, underflow, subnormal, NaN or Infinity;
- process-wide `fenv`, exception flags or LLVM/Cython conformance;
- conversion of an arbitrary `Fraction` to binary64 bits;
- removal of `IEEE_754_rounding` from `excluded_claims`;
- any `verified` status or a Level 3 declaration.

The proof has no `sorry`, `admit`, `unsafe` or `axiom` declarations. Its axioms
are `propext`, `Classical.choice` and `Quot.sound`. `external_hypotheses` is
empty. The manifest keeps `stage6`/`declared`, the freeze tag, the toolchain pin
and `ORACLE_NON_CLAIMS` unchanged, and adds exactly one allowed claim.
