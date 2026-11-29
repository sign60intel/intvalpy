# ADR — WP-3 slice 3d3: binary64 infinity/NaN reserved-pattern exclusion

Status: `ADR_ACCEPTED` by independent fresh-context review before any 3d3
proof code was written in the repository. The review returned `ADR_ACCEPTED`
with P0/P1/P2 = 0; the preliminary scratch prototype was deleted before
acceptance. This ADR elaborates `LEVEL3_WP3_BINARY64_MODEL_ADR.md` §5 row 3d3
and WP-3 step 3. The already accepted 3a, 3b, 3c1, 3c2, 3c3, 3c4, 3d1 and 3d2
slices remain committed and unchanged.

## 1. Decision and identifiers

Prove exactly one new theorem about the `exponent = 2047` reserved patterns of
the bitwise positive binary64 model:

```text
sub-slice:            3d3 (third part of WP-3 step 3d)
claim / theorem ID:   kernel.binary64_infinity_nan_exclusion.v1
Lean theorem:         binary64_infinity_nan_exclusion
proof file:           kernel/Binary64InfinityNanExclusion.lean
Lean root:            kernel.Binary64InfinityNanExclusion (only new root)
Python checker:       ip.check_binary64_infinity_nan_exclusion_proof
POST document:        proofs/POST_STAGE6_BINARY64_INFINITY_NAN_EXCLUSION.md
```

The new ID contains no `verified`; `external_hypotheses` is empty. The broader
reserved ID `kernel.binary64_outward_arithmetic.v1` remains unused.

A scratch feasibility prototype was written only outside the repository as
`/tmp/opencode/test_infinity_nan_exclusion.lean`. It proved the exact theorem
contract below and reported only `propext` and `Quot.sound`. It must be absent
before acceptance and before the slice commit; it is not a slice artifact.

## 2. Exact theorem contract

Reuse the accepted 3a `Bits`, the 3d2 `validPositiveFinite`, and no other slice
definitions. Define only:

```text
reservedPositivePattern(bits) =
  bits.sign = false ∧ bits.exponent = 2047 ∧ bits.mantissa < 2^52

inductive NonFiniteTag where
  | infinity
  | nan

classifyReserved(bits) =
  if bits.mantissa = 0 then infinity else nan
```

`NonFiniteTag` is a syntactic tag only. No function from `NonFiniteTag` to
`ℚ`, `Float`, IEEE infinity or IEEE NaN is defined. The theorem
`binary64_infinity_nan_exclusion (bits : Bits)` takes
`reservedPositivePattern bits` and proves the conjunction:

1. `¬ validPositiveFinite(bits)`. Every valid positive finite pattern has
   `exponent = 0` or `1 ≤ exponent ≤ 2046`; `exponent = 2047` contradicts both
   branches. This is a confirmed exclusion from the finite decode domain. It
   does **not** substitute infinity, saturate to a maximum finite value, claim
   a rational decode, or claim IEEE overflow behavior.
2. `bits.mantissa = 0 ↔ classifyReserved(bits) = infinity`.
3. `bits.mantissa ≠ 0 ↔ classifyReserved(bits) = nan`.

The sign and mantissa bounds are part of the reserved pattern predicate checked
by the Python checker; the finite-domain contradiction itself uses the reserved
exponent. The classification is a zero/nonzero mantissa distinction only. It
does not distinguish quiet from signaling NaN, define NaN payload semantics,
define signed infinity, define NaN comparisons, or model invalid-operation
exceptions.

The proof must contain no `sorry`, `admit`, `unsafe` or `axiom`; accepted axioms
remain a subset of `propext`, `Classical.choice` and `Quot.sound`.

## 3. Checker contract

The checker reads only the certificate envelope and proof inputs/facts. It must
not read `is_certified`, declared flags, manifest status or external
configuration.

Wire format — every integer field is an exact Python `int`; bools, floats and
strings are rejected for every integer field:

- `bits`: strict dictionary with `sign is False`, exact integer `exponent` and
  `mantissa`;
- `declared_tag`: exact string `'infinity'` or `'nan'`;
- contract fields exactly as in `binary64_infinity_nan_exclusion_spec_facts`.

The checker independently recomputes, with exact integer arithmetic:

1. bit parsing, `bits.sign is False`, `exponent = 2047` and
   `0 ≤ mantissa < 2^52`;
2. the expected tag from `mantissa = 0` or `mantissa ≠ 0` and equality with
   `declared_tag`;
3. the finite-domain exclusion as a theorem consequence of the reserved pattern
   hypothesis; the checker verifies that hypothesis and records the consequence
   as a required fact, as in the accepted 3d2 precedent;
4. absence of a numeric decode claim: the inputs must not contain `value`,
   `finite_value`, `rational_value` or `decode` fields. Declared flags such as
   `is_certified` are ignored and cannot alter any classification.

Declared `checked_facts` (10 fields), each required to equal the recomputed
value *and* be exactly `True`:

```text
reserved_bits_parsed
sign_positive_holds
exponent_reserved_holds
mantissa_field_holds
non_finite_tag_matches
finite_domain_excluded
infinity_classification_holds
nan_classification_holds
no_rational_decode_claim_holds
binary64_infinity_nan_exclusion_holds
```

Rejected inputs include float/string/bool/non-integer fields, wrong exponent or
mantissa range, wrong or absent tag, any numeric decode field, false or missing
facts, stale hash, foreign claim/checker version and attempts to force
acceptance through declared flags.

## 4. Boundaries and non-claims

This slice claims only a reserved-pattern exclusion and a syntactic zero/nonzero
tag distinction. It explicitly does **not** claim:

- IEEE infinity/NaN conformance, finite/infinite conformance or
  `NaN_infinity_enclosure`;
- infinity substitution, saturation/clamping, largest-finite values or any
  out-of-range enclosure;
- quiet vs signaling NaN, NaN payload semantics, signed infinity,
  negative-zero/sign-negative patterns or NaN comparison semantics;
- infinity/NaN arithmetic, invalid-operation flags, exception policy or process
  `fenv`;
- outward rounding, canonical rounding mode, arbitrary `Fraction → bits`
  conversion, exact representability or the normal/subnormal transition;
- binary64 arithmetic `+ - × /`, same-binade operations or cross-binade
  renormalization;
- LLVM/Cython/compiled conformance, observed bits from a compiled binary or
  linkage of this tag model to real `double`;
- removal of `IEEE_754_rounding` from `excluded_claims`;
- any `verified` status or Level 3 declaration.

The base `_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS` minus `division_support`
(already omitted in the accepted 3c4, 3d1 and 3d2 slices) is preserved
unchanged, including `IEEE_754_rounding`. `division_support` is not restored.
The compound token `overflow_underflow_subnormal` and generic
`binary64_outward_rounding` are omitted only for this narrow claim and replaced
by precise tokens. The 10 retained base tokens plus the 29 slice-specific
tokens below give exactly 39 `excluded_claims` entries. The 3d2 and earlier
boundaries are unchanged. Slice-specific `excluded_claims` are:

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
overflow_exception_model
underflow_exception_model
infinity_substitution
NaN_infinity_enclosure
full_binary64_outward_rounding
rounding_mode_conformance
fraction_to_binary64_conversion
fenv_state
observed_endpoints_produced_by_the_declared_binary
compiler_flags_conformance
observed_float_inputs
IEEE_754_infinity_nan_conformance
signed_infinity_semantics
quiet_signaling_nan_distinction
nan_payload_semantics
invalid_operation_exception
nan_comparison_semantics
```

## 5. Governance and verification

`stage6`/`declared`, the freeze tag, toolchain pin and `ORACLE_NON_CLAIMS`
remain unchanged. `allowed_bound_claims` grows by exactly one, from 66 to 67.
`excluded_claims` must be byte-identical in the Python spec, registry, manifest
and generated docs. The manifest must be regenerated and `--check` current.

Independent acceptance is required before proof code is written in the
repository. The scratch prototype must be absent before acceptance and before
the slice commit. Pre-commit checklist:

1. Commit this accepted ADR in its own commit before the slice commit.
2. Regenerate `proofs/theorem_manifest.json` and `doc/src/proof_specs.rst`,
   run `--check`, and confirm the 3d3 entry/section and byte-identical
   `excluded_claims`.
3. `lake build IntvalpyKernel` and `#print axioms` for the 3d3 theorem.
4. Focused tests, manifest/generated-spec/trusted-base tests, full
   `unittest discover`, and `git diff --check`.
5. Reinstall the wheel with removal of `build/` and
   `intvalpy/kernel/interval_arithmetics.cpp`, then run Python checks from
   `/tmp/opencode`.
6. Independent fresh-context slice audit with no P0/P1/P2 findings.

Only after all gates pass, commit the slice locally on `master`; do not push.
