# ADR — WP-3 slice 3d1: positive zero/subnormal binary64 enclosure

Status: ADR_ACCEPTED by independent fresh-context review before any 3d1 proof
code was written in the repository. A scratch feasibility prototype
`/tmp/opencode/test_zero_subnormal.lean` was created outside the repository to
validate the `2^-1074` subnormal-step identities, the floor/ceil enclosure and
the zero-versus-subnormal distinction; it compiled successfully, reported only
`propext`, `Classical.choice` and `Quot.sound`, and was deleted after validation
and before acceptance. It is not a slice artifact. This elaborates
`LEVEL3_WP3_BINARY64_MODEL_ADR.md` §5 row 3d1. The accepted 3a, 3b, 3c1, 3c2,
3c3 and 3c4 slices remain committed and unchanged.

## 1. Decision and identifiers

Prove exactly one new theorem: outward enclosure for an exact rational value on
the **positive zero/subnormal binary64 grid**, with canonical `sign = false`,
`exponent = 0` bit patterns. Mantissa `0` is explicitly interpreted as positive
zero and mantissas `1 … 2^52 - 1` as positive subnormal values. Do not attempt
normal/subnormal transition, overflow/underflow policy, NaN/Infinity, arithmetic
`+ - × /`, exact representability, IEEE rounding-mode conformance, `fenv`,
LLVM/Cython/compiled conformance or a Level 3 declaration.

```text
sub-slice:            3d1 (first part of WP-3 step 3d)
claim / theorem ID:   kernel.binary64_zero_subnormal.v1
Lean theorem:         binary64_zero_subnormal_outward
proof file:           kernel/Binary64ZeroSubnormal.lean
Lean root:            kernel.Binary64ZeroSubnormal (only new root)
Python checker:       ip.check_binary64_zero_subnormal_proof
POST document:        proofs/POST_STAGE6_BINARY64_ZERO_SUBNORMAL.md
```

The broader reserved ID `kernel.binary64_outward_arithmetic.v1` remains
**unused**. The new ID is narrower, contains no `verified`, and
`external_hypotheses` is empty.

## 2. Exact theorem contract

Reuse the accepted 3a `Bits` container. Define the subnormal step and scaling:

```text
step0 = (2 : ℚ)^(-1074 : ℤ)
scaledSubnormal x = x / step0
```

The theorem accepts an exact rational `x` with the checked hypotheses

```text
0 ≤ scaledSubnormal x ≤ (2^52 : ℚ) - 1
```

and no other numerical hypotheses. Let `s = scaledSubnormal x`. The proof uses
`Int.floor s` and `Int.ceil s`, both proved to lie in `[0, 2^52)` from the
scaled bounds, and returns canonical bit patterns:

```text
down_bits = { sign = false, exponent = 0, mantissa = floor(s).toNat }
up_bits   = { sign = false, exponent = 0, mantissa = ceil(s).toNat }
```

Define `decodeSubnormal bits = (bits.mantissa : ℚ) * step0`. Then

```text
decodeSubnormal down_bits ≤ x ≤ decodeSubnormal up_bits
```

because `x = s * step0`, `floor(s) ≤ s ≤ ceil(s)` and `step0 > 0`. A helper
lemma proves
`decodeSubnormal { sign := false, exponent := 0, mantissa := m } = 0 ↔ m = 0`,
equivalently `(m : ℚ) * step0 = 0 ↔ m = 0`, which is the formal distinction
between positive zero (`m = 0`) and positive subnormal (`1 ≤ m < 2^52`).
The proof must have no `sorry`, `admit`, `unsafe` or `axiom`; accepted axioms
remain `propext`, `Classical.choice`, `Quot.sound`.

## 3. Checker contract

The checker reads only the certificate envelope and proof inputs/facts. It must
not read `is_certified`, declared flags, manifest status or external
configuration.

Wire format — every integer field is an exact Python `int`; bools, floats and
strings are rejected for every integer field:

- `value`, `down_value`, `up_value`: strict
  `{numerator: int, denominator: int > 0}` parsed into `Fraction`;
- `down_bits`, `up_bits`: strict bit dictionaries with `sign is False`, exact
  integer `exponent == 0` and exact integer mantissas in `[0, 2^52)`;
- `down_kind`, `up_kind`: exact strings `'zero'` when the corresponding
  mantissa is `0` and `'subnormal'` otherwise; other strings and non-strings
  are rejected;
- contract fields exactly as in `binary64_zero_subnormal_spec_facts`.

The checker independently recomputes, with `Fraction` and exact integer
arithmetic:

1. `step0 = Fraction(1, 2**1074)` and `scaled = value / step0`;
2. the range `0 ≤ scaled ≤ 2^52 - 1`;
3. floor/ceil mantissas, both canonical bit patterns and both classifications;
4. both endpoint decodes and both enclosure inequalities.

Declared `checked_facts` (14 fields), each required to equal the recomputed
value *and* be exactly `True`:

```text
down_exponent_zero_holds
up_exponent_zero_holds
value_rational_holds
scaled_in_range
down_mantissa_valid
up_mantissa_valid
bits_encoded
down_kind_matches
up_kind_matches
down_decodes
up_decodes
down_le_value
value_le_up
outward_zero_subnormal_holds
```

Rejected inputs include: float/string/bool/non-integer fields, malformed
rational pairs, missing contract fields, non-zero output exponents, negative or
too-large mantissas, wrong `'zero'`/`'subnormal'` classifications, scaled values
outside `[0, 2^52 - 1]`, substituted endpoint values, false or missing facts,
stale hash, foreign claim/checker version and attempts to force acceptance
through declared flags.

## 4. Boundaries and non-claims

The slice claims only the model-level outward enclosure above for exact
rational values on the positive zero/subnormal grid with canonical exponent-0
bit containers. It explicitly does **not** claim:

- normal/subnormal transition or renormalization into a normal binade;
- overflow, underflow or underflow-exception policy;
- NaN/Infinity or sign-negative zero/subnormal patterns;
- arithmetic `+ - × /`, multiplication, addition or subtraction;
- exact representability of an arbitrary rational on the subnormal grid;
- full binary64 outward rounding, a single canonical rounding mode or IEEE
  rounding-mode conformance;
- LLVM/Cython/compiled conformance or observed double endpoints;
- arbitrary `Fraction → bits` conversion outside the declared range;
- removal of `IEEE_754_rounding` from `excluded_claims`;
- any `verified` status or Level 3 declaration.

The base `_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS` is preserved unchanged, including
`IEEE_754_rounding` and `division_support`. The compound token
`overflow_underflow_subnormal` used by earlier slices is intentionally omitted
only for this claim and replaced by the more precise
`overflow_underflow_policy`, `underflow_exception_model` and
`normal_subnormal_transition` tokens, because this slice proves a narrow
subnormal enclosure but says nothing about overflow or underflow policy.
The generic `binary64_outward_rounding` non-claim is intentionally not repeated:
this slice proves only the declared model-level outward enclosure and remains
bounded by `full_binary64_outward_rounding` and `rounding_mode_conformance`.
Slice-specific `excluded_claims` are:

```text
full_binary64_conformance
binary64_arithmetic
full_binary64_addition
full_binary64_subtraction
full_binary64_multiplication
full_binary64_division
cross_binade_renormalization
binary64_exact_product
binary64_exact_quotient
binary64_exact_subnormal
normal_subnormal_transition
overflow_underflow_policy
underflow_exception_model
full_binary64_outward_rounding
rounding_mode_conformance
fraction_to_binary64_conversion
NaN_infinity_enclosure
fenv_state
observed_endpoints_produced_by_the_declared_binary
compiler_flags_conformance
observed_float_inputs
```

The 3a, 3b, 3c1, 3c2, 3c3 and 3c4 boundaries are unchanged. No previously
removed non-claim is restored for those slices.

## 5. Governance and verification

`stage6`/`declared`, the freeze tag, toolchain pin and `ORACLE_NON_CLAIMS`
remain unchanged. `allowed_bound_claims` grows by exactly one.
`excluded_claims` must be byte-identical in the Python spec, registry, manifest
and generated docs. The manifest must be regenerated and `--check` current.

This ADR must be accepted by independent fresh-context review before any
proof code is written in the repository. Pre-commit checklist:

1. Accept this ADR and record it in its own commit before the slice commit;
   the scratch prototype has already been deleted before acceptance.
2. Regenerate `proofs/theorem_manifest.json` and `doc/src/proof_specs.rst`,
   run `--check`, confirm the 3d1 entry/section is present and `excluded_claims`
   match across spec/registry/manifest/docs.
3. `lake build IntvalpyKernel` and `#print axioms` for the 3d1 theorem.
4. Focused tests, manifest/generated-spec/trusted-base tests, full
   `unittest discover`, and `git diff --check`.
5. Wheel reinstall with removal of `build/` and
   `intvalpy/kernel/interval_arithmetics.cpp`.
6. Independent fresh-context audit with no P0/P1/P2 findings.

Only after all gates pass, commit the slice locally on `master`; do not push.
