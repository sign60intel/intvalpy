# POST Stage 6: binary64 infinity/NaN reserved-pattern exclusion

This document records the scope of WP-3 slice 3d3. The envelope remains
`stage6`/`declared`; this is not a Level 3 declaration.

## Claim and theorem

- Bound claim: `kernel.binary64_infinity_nan_exclusion.v1`
- Lean theorem: `binary64_infinity_nan_exclusion`
- Proof file: `kernel/Binary64InfinityNanExclusion.lean`
- Python checker: `ip.check_binary64_infinity_nan_exclusion_proof`

A reserved positive pattern has `sign = false`, `exponent = 2047` and a valid
52-bit mantissa field. The theorem proves that such a pattern is excluded from
the accepted 3d2 `validPositiveFinite` domain: finite patterns have either
`exponent = 0` or `1 ≤ exponent ≤ 2046`, so `2047` contradicts both branches.
This is a confirmed exclusion from the finite decode domain. It is not an
infinity substitution, a saturation/clamp rule, a rational decode or an IEEE
overflow/NaN policy.

A syntactic `NonFiniteTag` classifies `mantissa = 0` as `infinity` and a
nonzero mantissa as `nan`. No function from this tag to `ℚ`, `Float`, an IEEE
value or a NaN payload is defined. The classification makes no quiet/signaling
distinction, gives no signed-infinity or NaN-comparison semantics and models no
invalid-operation exception.

## Checker semantics

The checker parses `bits` as a strict bit dictionary with `sign is False` and
exact integer `exponent`/`mantissa`, and `declared_tag` as an exact string.
Bools, floats and strings are rejected for integer fields. It recomputes:

- `exponent = 2047` and `0 ≤ mantissa < 2^52`;
- the expected tag from zero versus nonzero mantissa and equality with
  `declared_tag`;
- the finite-domain exclusion as the Lean theorem consequence of the verified
  reserved-pattern hypothesis;
- absence of numeric decode fields `value`, `finite_value`, `rational_value`
  and `decode` both at the top level of `inputs` and inside `bits`.

All ten declared `checked_facts` must match the recomputation and be exactly
`True`. The universal finite-domain exclusion is supplied by the Lean theorem;
the checker verifies the reserved-pattern hypothesis and records that
consequence as a required fact, following the accepted 3d2 precedent. Declared
flags such as `is_certified` are ignored and cannot alter the classification.

Python checks for this slice are run from `/tmp/opencode` against the freshly
installed wheel before the generated extension and `build/` directory are
removed, as required by the local workflow. Consequently the source tree does
not import `intvalpy` directly after cleanup; that absence is expected and is
not a checker failure.

## Boundaries

This slice does not claim:

- IEEE infinity/NaN conformance, finite/infinite conformance or
  `NaN_infinity_enclosure`;
- infinity substitution, saturation/clamping, largest-finite values or any
  out-of-range enclosure;
- quiet versus signaling NaN, NaN payload semantics, signed infinity,
  negative-zero/sign-negative patterns or NaN comparison semantics;
- infinity/NaN arithmetic, invalid-operation flags, exception policy or process
  `fenv`;
- outward rounding, canonical rounding mode, arbitrary `Fraction → bits`
  conversion, exact representability or the normal/subnormal transition;
- binary64 arithmetic `+ - × /`, same-binade operations or cross-binade
  renormalization;
- LLVM/Cython/compiled conformance, observed bits from a compiled binary or a
  link between this syntactic tag model and real `double`;
- removal of `IEEE_754_rounding` from `excluded_claims`;
- any `verified` status or a Level 3 declaration.

The 10 retained base non-claims plus 29 slice-specific tokens give exactly 39
`excluded_claims` entries. `division_support`, the compound
`overflow_underflow_subnormal` and generic `binary64_outward_rounding` are not
restored. The 3a, 3b, 3c1, 3c2, 3c3, 3c4, 3d1 and 3d2 boundaries are unchanged.

The proof has no `sorry`, `admit`, `unsafe` or `axiom` declarations. Its axioms
are a subset of `propext`, `Classical.choice` and `Quot.sound`.
`external_hypotheses` is empty. The manifest keeps `stage6`/`declared`, the
freeze tag, the toolchain pin and `ORACLE_NON_CLAIMS` unchanged, and adds
exactly one allowed claim.
