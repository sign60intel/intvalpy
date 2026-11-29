# ADR — WP-3 slice 3c4: positive-normal binary64 division enclosure

Status: ADR_ACCEPTED by independent fresh-context review before any 3c4 proof
code was written in the repository. A scratch feasibility prototype
`/tmp/opencode/test_division.lean` was created outside the repository to validate
the zpow reciprocal identity and the quotient scaled-mantissa identity; it
compiled successfully, reported only `propext`, `Classical.choice` and
`Quot.sound`, was deleted after validation and before acceptance, and is not a
slice artifact. This elaborates `LEVEL3_WP3_BINARY64_MODEL_ADR.md` §5 row 3c as a
fourth narrow sub-slice. The accepted 3a, 3b, 3c1, 3c2 and 3c3 slices remain
committed and unchanged.

## 1. Decision and identifiers

Prove exactly one new theorem: outward enclosure for the **quotient of two
positive normal binary64 bit patterns in the same binade**, with the output
binade supplied by the certificate as a checked natural witness. Do not attempt
full binary64 division, arithmetic `+ - × /`, exact quotient representability,
division by zero, zero or subnormal denominators, general renormalization,
overflow/underflow, subnormal patterns, NaN/Infinity, `fenv`, IEEE rounding-mode
conformance or compiled conformance.

```text
sub-slice:            3c4 (fourth part of WP-3 step 3c)
claim / theorem ID:   kernel.binary64_positive_normal_division.v1
Lean theorem:         binary64_positive_normal_division_outward
proof file:           kernel/Binary64PositiveNormalDivision.lean
Lean root:            kernel.Binary64PositiveNormalDivision (only new root)
Python checker:       ip.check_binary64_positive_normal_division_proof
POST document:        proofs/POST_STAGE6_BINARY64_POSITIVE_NORMAL_DIVISION.md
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
witnesses for the output binade and the reciprocal-step shift:

```text
1 ≤ E ≤ 2044
1 ≤ F ≤ 2045
k ≥ 0
F + k = 1023
sign = false (on both inputs)
0 ≤ mL < 2^52, 0 ≤ mR < 2^52
s = 2^52
```

Both input steps are `step(E) = 2^((E : ℤ) - 1075)`, so they cancel exactly:

```text
quotient = decode left / decode right = (s + mL) / (s + mR)
```

This quotient is dimensionless and lies in `(1/2, 2)`. The witness relation
`F + k = 1023` gives

```text
1 / step(F) = 2^(1075 - F) = 2^(52 + k)
```

as an exact rational identity with integer zpow. Therefore

```text
scaledMantissa F quotient =
  2^(52 + k) * (s + mL) / (s + mR) - s
```

where the quotient on the right is exact rational division and `s + mR > 0`.
The certificate supplies `k` and the checker requires the exact rational range
witness

```text
(s : ℚ) ≤ 2^(52 + k) * ((s + mL : Nat) : ℚ) / ((s + mR : Nat) : ℚ) ≤ (2^53 : ℚ) - 1
```

This is equivalent to `0 ≤ scaledMantissa F quotient ≤ (2^52 : ℚ) - 1`.
Because `1 ≤ F ≤ 2045`, the accepted 3b theorem applies and gives canonical bit
patterns `down_bits` and `up_bits` in binade `F`. The theorem proves:

```text
decodePositiveNormal down_bits ≤ quotient
quotient ≤ decodePositiveNormal up_bits
```

The range witness excludes invalid binade witnesses: for same-binade inputs the
only possible values are `F = 1023, k = 0` when `mL ≥ mR`, and
`F = 1022, k = 1` when `mL < mR`. The proof uses the input-step cancellation,
the reciprocal zpow identity, the scaled-mantissa identity, the rational range
witness and the accepted 3b theorem. It must have no `sorry`, `admit`, `unsafe`
or `axiom`; accepted axioms remain `propext`, `Classical.choice`, `Quot.sound`.

## 3. Checker contract

The checker reads only the certificate envelope and proof inputs/facts. It must
not read `is_certified`, declared flags, manifest status or external
configuration.

Wire format — every integer field is an exact Python `int`; bools, floats and
strings are rejected for every field:

- `exponent`: input binade `E`, `1 ≤ exponent ≤ 2044`.
- `output_exponent`: witness binade `F`, `1 ≤ output_exponent ≤ 2045`.
- `shift`: witness `k ≥ 0` with `output_exponent + shift == 1023`.
- `left_bits`, `right_bits`: strict bit dictionaries with `sign is False`,
  `exponent == exponent` and exact integer mantissas in `[0, 2^52)`.
- `left_value`, `right_value`, `quotient_value`, `down_value`, `up_value`:
  strict `{numerator: int, denominator: int > 0}` parsed into `Fraction`;
  numerator and denominator reject bools, floats and strings.
- `down_bits`, `up_bits`: strict bit dictionaries with `sign is False`,
  `exponent == output_exponent` and exact integer mantissas in `[0, 2^52)`.
- Contract fields exactly as in
  `binary64_positive_normal_division_spec_facts`.

The checker independently recomputes, with `Fraction` and exact integer
arithmetic:

1. both input decodes and their exact rational `quotient`;
2. the scaled quotient
   `2^(52 + k) * (2^52 + mL) / (2^52 + mR)` and its exact rational range
   `[2^52, 2^53 - 1]`;
3. the output step, the exact scaled significand
   `quotient / step(F) - 2^52`, and its equality with the scaled quotient minus
   `2^52`;
4. floor/ceil mantissas, both canonical bit patterns, both endpoint decodes
   and both enclosure inequalities.

To avoid uncontrolled exponentiation, `shift` above `1022` is rejected as a
malformed field before computing `2**(52 + shift)`. This cannot reject a
mathematically valid witness: `F ≥ 1` and `F + k = 1023` imply `k ≤ 1022`.
Negative shifts are parsed but rejected by `shift_nonnegative_holds`; a lower
guard rejects values below `-3012` before exponentiation.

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
quotient_matches_recomputed
shifted_quotient_in_range
scaled_matches_shifted_quotient
scaled_in_range
down_bits_encoded
up_bits_encoded
down_mantissa_valid
up_mantissa_valid
down_decodes
up_decodes
down_le_quotient
quotient_le_up
outward_division_holds
```

Rejected inputs include: float/string/bool/non-integer fields, malformed
rational pairs, missing contract fields, input patterns outside positive-normal
form, input exponents other than `E`, output exponents other than `F`, a shift
with `F + k != 1023`, scaled quotients outside `[2^52, 2^53 - 1]`, substituted
decode/quotient/endpoint values, false or missing facts, stale hash, foreign
claim/checker version and attempts to force acceptance through declared flags.

## 4. Boundaries and non-claims

The slice claims only the model-level enclosure above for two canonical
positive normal patterns in the same binade with a checked output-binade
witness. It explicitly does **not** claim:

- full binary64 division or arithmetic `+ - × /`;
- multiplication, addition or subtraction;
- exact representability of the quotient or a single canonical rounding mode;
- division by zero, zero denominators, subnormal denominators or NaN/Infinity;
- general renormalization or binade selection for arbitrary binary64 inputs;
- overflow, underflow or subnormal patterns;
- IEEE-754 rounding modes, process `fenv`, exception flags or current rounding
  state;
- LLVM/Cython/compiled conformance or endpoints produced by a compiled binary;
- arbitrary `Fraction → bits` conversion;
- removal of `IEEE_754_rounding` from `excluded_claims`;
- any `verified` status or Level 3 declaration.

The base `_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS` is preserved except that the
generic `division_support` token is intentionally omitted only for this claim,
because this claim proves one narrow positive-normal division enclosure. The
3a, 3b, 3c1, 3c2 and 3c3 boundaries are unchanged. Slice-specific
`excluded_claims` are:

```text
full_binary64_conformance
binary64_arithmetic
full_binary64_addition
full_binary64_subtraction
full_binary64_multiplication
cross_binade_renormalization
binary64_exact_product
binary64_exact_quotient
division_by_zero_enclosure
improper_denominator_division
binary64_zero_divisor
full_binary64_division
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

`binary64_division` is intentionally omitted as a non-claim here because this
slice proves a narrow, declared division enclosure; `full_binary64_division`,
`binary64_exact_quotient`, `binary64_zero_divisor`,
`division_by_zero_enclosure` and `improper_denominator_division` are excluded
instead. `binary64_exact_product` is retained from the 3c3 boundary so that
this slice does not weaken the multiplication non-claim. The wider
`full_binary64_outward_rounding` and `rounding_mode_conformance` remain
excluded, so the shared base set and the accepted 3a/3b/3c1/3c2/3c3 boundaries
are not otherwise weakened. The generic `binary64_outward_rounding` non-claim is
not repeated for the same reason as in accepted slices 3b, 3c1, 3c2 and 3c3.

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
   run `--check`, confirm the 3c4 entry/section is present and `excluded_claims`
   match across spec/registry/manifest/docs.
3. `lake build IntvalpyKernel` and `#print axioms` for the 3c4 theorem.
4. Focused tests, manifest/generated-spec/trusted-base tests, full
   `unittest discover`, and `git diff --check`.
5. Wheel reinstall with removal of `build/` and
   `intvalpy/kernel/interval_arithmetics.cpp`.
6. Independent fresh-context audit with no P0/P1/P2 findings.

Only after all gates pass, commit the slice locally on `master`; do not push.
