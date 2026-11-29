# ADR — WP-3 slice 3d2: binary64 finite-range boundary policy

Status: `ADR_ACCEPTED` by independent fresh-context review before any 3d2
proof code was written in the repository. The first review returned
`ADR_NEEDS_REVISION` with one P1 and two P2 findings; all were fixed and the
follow-up review returned `ADR_ACCEPTED` with P0/P1/P2 = 0. The preliminary
scratch prototype was deleted before acceptance. This ADR elaborates
`LEVEL3_WP3_BINARY64_MODEL_ADR.md` §5 row 3d2. The already accepted 3a, 3b,
3c1, 3c2, 3c3, 3c4 and 3d1 slices remain committed and unchanged.

## 1. Decision and identifiers

Prove exactly one new theorem about the declared finite-range boundary of the
bitwise positive binary64 model:

```text
sub-slice:            3d2 (second part of WP-3 step 3d)
claim / theorem ID:   kernel.binary64_out_of_range_boundary.v1
Lean theorem:         binary64_out_of_range_boundary
proof file:           kernel/Binary64OutOfRangeBoundary.lean
Lean root:            kernel.Binary64OutOfRangeBoundary (only new root)
Python checker:       ip.check_binary64_out_of_range_boundary_proof
POST document:        proofs/POST_STAGE6_BINARY64_OUT_OF_RANGE_BOUNDARY.md
```

The new ID contains no `verified`; `external_hypotheses` is empty. The broader
reserved ID `kernel.binary64_outward_arithmetic.v1` remains unused.

A scratch feasibility prototype was written only outside the repository as
`/tmp/opencode/test_out_of_range_boundary.lean`. It proved the declared finite
upper bound and the subnormal underflow bracket and reported only
`propext`, `Classical.choice` and `Quot.sound`. It must be absent before
acceptance and before the slice commit; it is not a slice artifact.

## 2. Exact theorem contract

Reuse the accepted 3a `Bits` container, 3a `decodePositiveNormal`, the 3d1
`subnormalStep`, `decodeSubnormal`, `roundDownSubnormal` and
`roundUpSubnormal` definitions. Define:

```text
finiteUpperBound = (2 : ℚ) ^ (1024 : ℕ)

validPositiveFinite(bits) =
  bits.sign = false ∧
    ((bits.exponent = 0 ∧ bits.mantissa < 2^52) ∨
     (1 ≤ bits.exponent ∧ bits.exponent ≤ 2046 ∧ bits.mantissa < 2^52))

decodePositiveFinite(bits) =
  if bits.exponent = 0 then decodeSubnormal(bits)
  else decodePositiveNormal(bits)
```

`finiteUpperBound` is a declared strict upper bound for all valid finite
decodes, not the largest finite binary64 value and not an overflow threshold.
No claim is made for `maxFinite ≤ x < finiteUpperBound`.

The theorem `binary64_out_of_range_boundary (x : ℚ)` is a conjunction:

1. If `finiteUpperBound ≤ x`, there is no `bits` satisfying
   `validPositiveFinite(bits)` with `x ≤ decodePositiveFinite(bits)`.
   The proof establishes, for every valid positive finite bit pattern,
   `decodePositiveFinite(bits) < finiteUpperBound`; the contradiction is then
   immediate. This is an absence-of-finite-enclosure statement only: it does
   not substitute infinity, saturate to a maximum value, model an overflow
   exception or claim IEEE overflow policy.
2. For `0 < x` and `x < subnormalStep`, the canonical 3d1 floor/ceil
   containers satisfy
   `scaledSubnormal x ∈ (0, 1)`, `floor = 0`, `ceil = 1`, so the down endpoint
   decodes to positive zero (`0`) and the up endpoint decodes to
   `subnormalStep`. The theorem also retains the 3d1 enclosure
   `down ≤ x ≤ up`. This is a model-level bracket of the underflow region, not
   an underflow exception or gradual-underflow conformance claim.

The proof must contain no `sorry`, `admit`, `unsafe` or `axiom`; accepted
axioms remain `propext`, `Classical.choice` and `Quot.sound`.

## 3. Checker contract

The checker reads only the certificate envelope and proof inputs/facts. It
must not read `is_certified`, declared flags, manifest status or external
configuration.

Wire format — every integer field is an exact Python `int`; bools, floats and
strings are rejected for every integer field:

- `overflow_value` and `underflow_value`: strict
  `{numerator: int, denominator: int > 0}` parsed into `Fraction`;
- `underflow_down_bits` and `underflow_up_bits`: strict bit dictionaries with
  `sign is False`, exact integer exponents and mantissas;
- `underflow_down_value` and `underflow_up_value`: strict rational pairs;
- `underflow_down_kind` and `underflow_up_kind`: exact strings `'zero'` and
  `'subnormal'` respectively;
- contract fields exactly as in
  `binary64_out_of_range_boundary_spec_facts`.

The checker independently recomputes, with exact `Fraction` and integer
arithmetic:

1. `finite_upper_bound = Fraction(2) ** 1024`, `overflow_value` parsing and
   `finite_upper_bound <= overflow_value`;
2. `step0 = Fraction(1, 2**1074)`, `scaled = underflow_value / step0`,
   `0 < scaled` and `scaled < 1`;
3. floor/ceil significands `0` and `1`, canonical exponent-zero bit patterns
   `(0, 0)` and `(0, 1)`, classifications `'zero'` and `'subnormal'`, endpoint
   decodes `0` and `step0`, and both enclosure inequalities.

The checker does not enumerate bit patterns. The universal absence of a finite
enclosure above the bound is supplied by the Lean theorem; the checker verifies
that the witness value satisfies the theorem's boundary hypothesis and records
the theorem-level consequence as a required fact.

Declared `checked_facts` (19 fields), each required to equal the recomputed
value *and* be exactly `True`:

```text
overflow_value_rational_holds
finite_upper_bound_computed
overflow_condition_holds
no_finite_enclosure_holds
underflow_value_rational_holds
subnormal_step_computed
underflow_scaled_positive
underflow_scaled_lt_one
underflow_down_exponent_zero_holds
underflow_up_exponent_zero_holds
underflow_down_mantissa_zero
underflow_up_mantissa_one
underflow_bits_encoded
underflow_down_kind_matches
underflow_up_kind_matches
underflow_endpoints_decode
underflow_down_le_value
underflow_value_le_up
out_of_range_boundary_policy_holds
```

Rejected inputs include float/string/bool/non-integer fields, malformed
rational pairs, wrong finite upper condition, non-positive or non-underflow
values, wrong bit patterns/kinds/values, false or missing facts, stale hash,
foreign claim/checker version and attempts to force acceptance through declared
flags.

## 4. Boundaries and non-claims

This slice claims only the model-level finite upper boundary and the canonical
zero/subnormal bracket of the declared underflow region. It explicitly does
**not** claim:

- IEEE overflow/underflow policy, exception flags or process `fenv`;
- infinity or NaN substitution, saturation/clamping, finite/infinite
  conformance or negative zero/sign-negative patterns;
- the normal/subnormal transition or renormalization into a normal binade;
- exact representability, arbitrary `Fraction → bits` conversion or a canonical
  rounding mode;
- binary64 arithmetic `+ - × /`, same-binade operations or cross-binade
  renormalization;
- full binary64 outward rounding, LLVM/Cython/compiled conformance or observed
  endpoints produced by a compiled binary;
- removal of `IEEE_754_rounding` from `excluded_claims`;
- any `verified` status or Level 3 declaration.

The base `_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS` minus `division_support`
(already omitted in the accepted 3c4 and 3d1 slices) is preserved unchanged,
including `IEEE_754_rounding`. `division_support` is not restored. The compound
token `overflow_underflow_subnormal` and generic
`binary64_outward_rounding` are omitted only for this narrow claim and replaced
by precise tokens, including `overflow_exception_model`,
`underflow_exception_model`, `infinity_substitution`,
`normal_subnormal_transition`, `full_binary64_outward_rounding` and
`rounding_mode_conformance`. The 10 retained base tokens plus the 23
slice-specific tokens below give exactly 33 `excluded_claims` entries.
Keeping `overflow_underflow_policy` excluded is intentional: the theorem proves
only a finite-domain boundary fact, not an IEEE policy. Slice-specific
`excluded_claims` are:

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
```

The 3a, 3b, 3c1, 3c2, 3c3, 3c4 and 3d1 boundaries are unchanged. No previously
removed non-claim is restored for those slices.

## 5. Governance and verification

`stage6`/`declared`, the freeze tag, toolchain pin and `ORACLE_NON_CLAIMS`
remain unchanged. `allowed_bound_claims` grows by exactly one.
`excluded_claims` must be byte-identical in the Python spec, registry, manifest
and generated docs. The manifest must be regenerated and `--check` current.

Independent acceptance is required before proof code is written in the
repository. The scratch prototype must be absent before acceptance and before
the slice commit. Pre-commit checklist:

1. Commit this accepted ADR in its own commit before the slice commit.
2. Regenerate `proofs/theorem_manifest.json` and `doc/src/proof_specs.rst`,
   run `--check`, and confirm the 3d2 entry/section and byte-identical
   `excluded_claims`.
3. `lake build IntvalpyKernel` and `#print axioms` for the 3d2 theorem.
4. Focused tests, manifest/generated-spec/trusted-base tests, full
   `unittest discover`, and `git diff --check`.
5. Reinstall the wheel with removal of `build/` and
   `intvalpy/kernel/interval_arithmetics.cpp`, then run Python checks from
   `/tmp/opencode`.
6. Independent fresh-context slice audit with no P0/P1/P2 findings.

Only after all gates pass, commit the slice locally on `master`; do not push.
