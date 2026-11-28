# ADR — WP-3 slice 3c3: positive-normal binary64 multiplication enclosure

Status: ADR_ACCEPTED by independent fresh-context review before any 3c3 proof
code was written in the repository. A scratch feasibility prototype
`/tmp/opencode/test_multiplication.lean` was created outside the repository to
validate the zpow/scaled-significand identities; it compiled successfully, was
deleted after validation and before acceptance, and is not a slice artifact.
This elaborates `LEVEL3_WP3_BINARY64_MODEL_ADR.md` §5 row 3c as a third narrow
sub-slice. The accepted 3a, 3b, 3c1 and 3c2 slices remain committed and
unchanged.

## 1. Decision and identifiers

Prove exactly one new theorem: outward enclosure for the **product of two
positive normal binary64 bit patterns in the same binade**, with the output
binade supplied by the certificate as a checked natural witness. Do not attempt
full binary64 multiplication, addition, subtraction, division, exact product
representability, overflow/underflow, subnormal, NaN/Infinity, `fenv`, IEEE
rounding-mode conformance or compiled conformance.

```text
sub-slice:            3c3 (third part of WP-3 step 3c)
claim / theorem ID:   kernel.binary64_positive_normal_multiplication.v1
Lean theorem:         binary64_positive_normal_multiplication_outward
proof file:           kernel/Binary64PositiveNormalMultiplication.lean
Lean root:            kernel.Binary64PositiveNormalMultiplication (only new root)
Python checker:       ip.check_binary64_positive_normal_multiplication_proof
POST document:        proofs/POST_STAGE6_BINARY64_POSITIVE_NORMAL_MULTIPLICATION.md
```

The broader reserved ID `kernel.binary64_outward_arithmetic.v1` from the
original ADR remains **unused** until a later slice actually proves the full
`+ - × /` set. The new ID is narrower, contains no `verified`, and
`external_hypotheses` is empty.

## 2. Exact theorem contract

Use the accepted 3a definitions `Bits`, `decodePositiveNormal`, the 3b
definitions `positiveNormalStep`, `scaledMantissa`,
`roundDownPositiveNormal`, `roundUpPositiveNormal`, and the 3b theorem
`binary64_positive_normal_outward_rounding`.

Let the two inputs have common exponent field `E`, and let `F`, `k` be natural
witnesses for the output binade and the step shift:

```text
1 ≤ E ≤ 2044
1 ≤ F ≤ 2045
k ≥ 0
F + 1075 = 2 * E + k
sign = false (on both inputs)
0 ≤ mL < 2^52, 0 ≤ mR < 2^52
P = (2^52 + mL) * (2^52 + mR)          (integer significand product)
```

The exact rational product is

```text
product = decode left * decode right = P * step(E) * step(E)
```

and `step(F) = 2^((F : ℤ) - 1075)`. The relation `F + 1075 = 2 * E + k` gives

```text
2 * (E : ℤ) - 2150 - ((F : ℤ) - 1075) = -(k : ℤ)
```

so

```text
scaledMantissa F product = (P : ℚ) / (2 : ℚ)^k - (2^52 : ℚ)
```

The certificate supplies `k` and the checker requires the exact rational
range witness

```text
(2^52 : ℚ) ≤ (P : ℚ) / (2 : ℚ)^k ≤ (2^53 : ℚ) - 1
```

which yields `0 ≤ scaledMantissa F product ≤ (2^52 : ℚ) - 1`. Because
`1 ≤ F ≤ 2045`, the accepted 3b theorem applies and gives canonical bit
patterns `down_bits` and `up_bits` in binade `F`. The theorem proves:

```text
decodePositiveNormal down_bits ≤ product
product ≤ decodePositiveNormal up_bits
```

This is an enclosure, **not** an assertion that the product is representable:
`P / 2^k` need not be an integer, so the floor/ceil containers of 3b are
essential. The proof uses the step-square identity, the scaled-mantissa
identity, the rational range witness and the accepted 3b theorem. It must have
no `sorry`, `admit`, `unsafe` or `axiom`; accepted axioms remain `propext`,
`Classical.choice`, `Quot.sound`.

## 3. Checker contract

The checker reads only the certificate envelope and proof inputs/facts. It
must not read `is_certified`, declared flags, manifest status or external
configuration.

Wire format — every integer field is an exact Python `int`; bools, floats and
strings are rejected for every field:

- `exponent`: input binade `E`, `1 ≤ exponent ≤ 2044`.
- `output_exponent`: witness binade `F`, `1 ≤ output_exponent ≤ 2045`.
- `shift`: witness `k ≥ 0` with `output_exponent + 1075 == 2 * exponent + shift`.
- `left_bits`, `right_bits`: strict bit dictionaries with `sign is False`,
  `exponent == exponent` and exact integer mantissas in `[0, 2^52)`.
- `left_value`, `right_value`, `product_value`, `down_value`, `up_value`:
  strict `{numerator: int, denominator: int > 0}` parsed into `Fraction`;
  numerator and denominator reject bools, floats and strings.
- `down_bits`, `up_bits`: strict bit dictionaries with `sign is False`,
  `exponent == output_exponent` and exact integer mantissas in `[0, 2^52)`.
- Contract fields exactly as in
  `binary64_positive_normal_multiplication_spec_facts`.

The checker independently recomputes, with `Fraction` and exact integer
arithmetic:

1. both input decodes and their exact rational `product`;
2. the integer significand product `P` and `Fraction(P, 2**k)`, and the exact
   rational range `2^52 ≤ P / 2^k ≤ 2^53 - 1`;
3. the output step, the exact scaled significand
   `product / step(F) - 2^52`, and its equality with `P / 2^k - 2^52`;
4. floor/ceil mantissas, both canonical bit patterns, both endpoint decodes
   and both enclosure inequalities.

To avoid uncontrolled exponentiation, `shift` above 1075 is rejected as a
malformed field before computing `2**shift`. This cannot reject a mathematically
valid witness: since `P ≤ (2^53 - 1)^2 < 2^106` and the range witness requires
`2^52 ≤ P / 2^k`, every valid `k` satisfies `2^k < 2^54`, hence `k ≤ 53`.

Declared `checked_facts` (21 fields), each required to equal the recomputed
value *and* be exactly `True`:

```text
exponent_normal_holds
output_exponent_normal_holds
shift_nonnegative_holds
exponent_relation_holds
left_pattern_valid
right_pattern_valid
left_decode_matches
right_decode_matches
product_matches_recomputed
shifted_product_in_range
scaled_matches_shifted_product
scaled_in_range
down_bits_encoded
up_bits_encoded
down_mantissa_valid
up_mantissa_valid
down_decodes
up_decodes
down_le_product
product_le_up
outward_multiplication_holds
```

Rejected inputs include: float/string/bool/non-integer fields, malformed
rational pairs, missing contract fields, input patterns outside positive-normal
form, input exponents other than `E`, output exponents other than `F`, a shift
with `F + 1075 != 2 * E + k`, shifted products outside
`[2^52, 2^53 - 1]`, substituted decode/product/endpoint values, false or
missing facts, stale hash, foreign claim/checker version and attempts to force
acceptance through declared flags.

## 4. Boundaries and non-claims

The slice claims only the model-level enclosure above for two canonical
positive normal patterns in the same binade with a checked output-binade
witness. It explicitly does **not** claim:

- full binary64 multiplication or arithmetic `+ - × /`;
- addition, subtraction, division or division-by-zero policy;
- exact representability of the product or a single canonical rounding mode;
- general renormalization or binade selection for arbitrary binary64 inputs;
- overflow, underflow, subnormal patterns, NaN or Infinity;
- IEEE-754 rounding modes, process `fenv`, exception flags or current rounding
  state;
- LLVM/Cython/compiled conformance or endpoints produced by a compiled binary;
- arbitrary `Fraction → bits` conversion;
- removal of `IEEE_754_rounding` from `excluded_claims`;
- any `verified` status or Level 3 declaration.

The base `_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS` is preserved in full. The 3a,
3b, 3c1 and 3c2 boundaries are unchanged. Slice-specific non-claims are:

```text
full_binary64_conformance
binary64_arithmetic
full_binary64_addition
full_binary64_subtraction
full_binary64_multiplication
binary64_division
cross_binade_renormalization
binary64_exact_product
full_binary64_outward_rounding
rounding_mode_conformance
fraction_to_binary64_conversion
overflow_underflow_subnormal
NaN_infinity_enclosure
fenv_state
observed_endpoints_produced_by_the_declared_binary
compiler_flags_conformance
observed_float_inputs
```

`binary64_multiplication` is intentionally omitted as a non-claim here because
this slice proves a narrow, declared multiplication enclosure;
`full_binary64_multiplication` and `binary64_exact_product` are excluded
instead. The 3c2-specific `binary64_negative_difference` and
`binary64_zero_difference` tokens are not repeated because they belong to the
unchanged subtraction boundary, where they remain excluded. The wider
`full_binary64_outward_rounding` and `rounding_mode_conformance` remain
excluded, so the shared base set and the accepted 3a/3b/3c1/3c2 boundaries are
not weakened. The generic `binary64_outward_rounding` non-claim is not repeated
for the same reason as in accepted slices 3b, 3c1 and 3c2.

## 5. Governance and verification

`stage6`/`declared`, the freeze tag, toolchain pin and `ORACLE_NON_CLAIMS`
remain unchanged. `allowed_bound_claims` grows by exactly one.
`excluded_claims` must be byte-identical in the Python spec, registry, manifest
and generated docs. The manifest must be regenerated and `--check` current.

This ADR must be accepted by independent fresh-context review before any
proof code is written in the repository. Pre-commit checklist:

1. Accept this ADR and record it in its own commit before the slice commit;
   delete any scratch prototype outside the repository before acceptance.
2. Regenerate `proofs/theorem_manifest.json` and `doc/src/proof_specs.rst`,
   run `--check`, confirm the 3c3 entry/section is present and `excluded_claims`
   match across spec/registry/manifest/docs.
3. `lake build IntvalpyKernel` and `#print axioms` for the 3c3 theorem.
4. Focused tests, manifest/generated-spec/trusted-base tests, full
   `unittest discover`, and `git diff --check`.
5. Wheel reinstall with removal of `build/` and
   `intvalpy/kernel/interval_arithmetics.cpp`.
6. Independent fresh-context audit with no P0/P1/P2 findings.

Only after all gates pass, commit the slice locally on `master`; do not push.
