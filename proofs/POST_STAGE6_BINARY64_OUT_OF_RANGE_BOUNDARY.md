# POST Stage 6: binary64 finite-range boundary

This document records the scope of WP-3 slice 3d2. The envelope remains
`stage6`/`declared`; this is not a Level 3 declaration.

## Claim and theorem

- Bound claim: `kernel.binary64_out_of_range_boundary.v1`
- Lean theorem: `binary64_out_of_range_boundary`
- Proof file: `kernel/Binary64OutOfRangeBoundary.lean`
- Python checker: `ip.check_binary64_out_of_range_boundary_proof`

The declared finite upper bound is

```text
finiteUpperBound = 2^1024
```

This is a strict upper bound on all valid positive finite decodes, not the
largest finite binary64 value and not an overflow threshold. A valid positive
finite pattern has `sign = false` and either `exponent = 0` with
`mantissa < 2^52`, or `1 ≤ exponent ≤ 2046` with `mantissa < 2^52`. The proof
shows every such pattern decodes below `finiteUpperBound`; therefore, for an
exact rational `x` with `finiteUpperBound ≤ x`, no valid finite container can
enclose `x`. No claim is made for `maxFinite ≤ x < finiteUpperBound`.

For the underflow region `0 < x < subnormalStep = 2^-1074`, the subnormal
scaling satisfies `0 < x / step0 < 1`, so the canonical 3d1 floor/ceil
containers have significands `0` and `1`. They decode to positive zero and the
least positive subnormal, and enclose `x`. This is a model-level bracket, not
an underflow exception or gradual-underflow conformance claim.

## Checker semantics

The checker parses `overflow_value`, `underflow_value`,
`underflow_down_value` and `underflow_up_value` as strict integer
numerator/denominator pairs, `underflow_down_bits`/`underflow_up_bits` as
strict bit dictionaries with `sign = false`, and classifications as exact
strings `'zero'` and `'subnormal'`. Bools, floats and strings are rejected for
integer fields; non-string classifications are rejected.

It independently recomputes `2^1024`, the overflow boundary condition, the
subnormal step `1 / 2^1074`, the underflow scaling, strict positivity and the
upper bound `< 1`, the canonical significands `(0, 1)`, bit patterns,
classifications, endpoint decodes `0` and `step0`, and both enclosure
inequalities. All 19 declared `checked_facts` must match the recomputation and
be exactly `True`. The universal absence of a finite enclosure above the bound
is supplied by the Lean theorem; the checker verifies the boundary hypothesis
and records the theorem-level consequence as a required fact.

Python checks for this slice were run from `/tmp/opencode` against the freshly
installed wheel before the generated extension and `build/` directory were
removed, as required by the local workflow. Consequently the source tree does
not import `intvalpy` directly after cleanup; that absence is expected and is
not a checker failure.

## Boundaries

This slice does not claim:

- IEEE overflow/underflow policy, exception flags or process `fenv`;
- infinity or NaN substitution, saturation/clamping, finite/infinite
  conformance or negative zero/sign-negative patterns;
- the normal/subnormal transition or renormalization into a normal binade;
- exact representability, arbitrary `Fraction → bits` conversion or a
  canonical rounding mode;
- binary64 arithmetic `+ - × /`, same-binade operations or cross-binade
  renormalization;
- full binary64 outward rounding, LLVM/Cython/compiled conformance or observed
  endpoints produced by a compiled binary;
- removal of `IEEE_754_rounding` from `excluded_claims`;
- any `verified` status or a Level 3 declaration.

The compound non-claim `overflow_underflow_subnormal` and the generic
`binary64_outward_rounding` non-claim are intentionally omitted only for this
narrow claim and replaced by precise tokens including
`overflow_exception_model`, `underflow_exception_model`,
`infinity_substitution`, `normal_subnormal_transition`,
`full_binary64_outward_rounding` and `rounding_mode_conformance`. The 3a, 3b,
3c1, 3c2, 3c3, 3c4 and 3d1 boundaries are unchanged.

The proof has no `sorry`, `admit`, `unsafe` or `axiom` declarations. Its axioms
are `propext`, `Classical.choice` and `Quot.sound`. `external_hypotheses` is
empty. The manifest keeps `stage6`/`declared`, the freeze tag, the toolchain pin
and `ORACLE_NON_CLAIMS` unchanged, and adds exactly one allowed claim.
