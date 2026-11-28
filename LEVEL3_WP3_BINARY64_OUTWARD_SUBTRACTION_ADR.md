# ADR — WP-3 slice 3c2: positive-normal binary64 subtraction enclosure

Status: `ADR_ACCEPTED` by independent fresh-context review after one revision.
Before any 3c2 proof code was written, a scratch feasibility prototype was
written outside the repository (`/tmp/opencode/test_subtraction.lean`); it was deleted after the
first review, is not a slice artifact and is not used by any committed or
generated file. This elaborates `LEVEL3_WP3_BINARY64_MODEL_ADR.md` §5 row 3c as
a second narrow sub-slice. The accepted 3a, 3b and 3c1 slices remain committed
and unchanged.

## 1. Decision and identifiers

Prove exactly one new theorem: outward enclosure for the **difference of two
positive normal binary64 bit patterns in the same binade**, with the output
binade supplied by the certificate as a checked witness. Do not attempt full
binary64 subtraction, negative results, zero results, general cross-binade
renormalization, multiplication, division, overflow/underflow, subnormal,
NaN/Infinity, `fenv`, IEEE rounding-mode conformance or compiled conformance.

```text
sub-slice:            3c2 (second part of WP-3 step 3c)
claim / theorem ID:   kernel.binary64_positive_normal_subtraction.v1
Lean theorem:         binary64_positive_normal_subtraction_outward
proof file:           kernel/Binary64PositiveNormalSubtraction.lean
Lean root:            kernel.Binary64PositiveNormalSubtraction (only new root)
Python checker:       ip.check_binary64_positive_normal_subtraction_proof
POST document:        proofs/POST_STAGE6_BINARY64_POSITIVE_NORMAL_SUBTRACTION.md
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

Let the two input patterns have common exponent field `E` and let `F`, `k` be
natural witnesses for the output binade and the binade shift:

```text
1 ≤ E ≤ 2044
1 ≤ F ≤ 2045
E = F + k                         (k is a Nat, so k ≥ 0)
sign = false (on both inputs)
0 ≤ mR ≤ mL < 2^52                (right mantissa ≤ left mantissa)
d = mL - mR                        (Nat subtraction; d ≥ 1 follows below)
2^52 ≤ d * 2^k ≤ 2^53 - 1          (integer range witness)
```

Their exact rational decodes are:

```text
left  = (2^52 + mL) * step(E)
right = (2^52 + mR) * step(E)
diff  = left - right = d * step(E)
```

Since `E = F + k`, the step decomposition is
`step(E) = 2^k * step(F)`, so

```text
scaledMantissa F diff
  = diff / step(F) - 2^52
  = d * 2^k - 2^52
```

and the integer range witness gives
`0 ≤ scaledMantissa F diff ≤ (2^52 : ℚ) - 1`. Because `1 ≤ F ≤ 2045`, the
accepted 3b theorem applies and gives canonical bit patterns `down_bits` and
`up_bits` in binade `F`. The range witness also excludes both degenerate
cases: `d = 0` and `k = 0` cannot satisfy `2^52 ≤ d * 2^k`, so `d ≥ 1` and
`k ≥ 1` follow without separate hypotheses. The theorem proves:

```text
decodePositiveNormal down_bits ≤ diff
diff ≤ decodePositiveNormal up_bits
```

The proof uses only the step decomposition, the mantissa-difference cast, the
scaled-mantissa identity, the range witnesses and the already accepted 3b
theorem. It must have no `sorry`, `admit`, `unsafe` or `axiom`; accepted axioms
remain `propext`, `Classical.choice`, `Quot.sound`. Zero and negative
differences are excluded by the `2^52 ≤ d * 2^k` witness, so no signed model,
zero pattern or subnormal container is introduced.

## 3. Checker contract

The checker reads only the certificate envelope and proof inputs/facts. It
must not read `is_certified`, declared flags, manifest status or external
configuration.

Wire format — every integer field is an exact Python `int`; bools, floats and
strings are rejected for every field:

- `exponent`: input binade `E`, `1 ≤ exponent ≤ 2044`.
- `output_exponent`: witness binade `F`, `1 ≤ output_exponent ≤ 2045`.
- `shift`: witness `k ≥ 0` with `exponent == output_exponent + shift`.
- `left_bits`, `right_bits`: strict bit dictionaries with `sign is False`,
  `exponent == exponent` and exact integer mantissas `mR ≤ mL < 2^52`.
- `left_value`, `right_value`, `difference_value`, `down_value`, `up_value`:
  strict `{numerator: int, denominator: int > 0}` parsed into `Fraction`;
  numerator and denominator reject bools, floats and strings.
- `down_bits`, `up_bits`: strict bit dictionaries with `sign is False`,
  `exponent == output_exponent` and exact integer mantissas in `[0, 2^52)`.
- Contract fields exactly as in
  `binary64_positive_normal_subtraction_spec_facts`.

The checker independently recomputes, with `Fraction` and exact integer
arithmetic:

1. both input decodes and `diff = left - right`;
2. the integer difference `d = mL - mR`, the shifted integer `d * 2^k` and
   the range `2^52 ≤ d * 2^k ≤ 2^53 - 1`;
3. the output step `step(F)`, the exact scaled significand
   `diff / step(F) - 2^52` and its equality with `d * 2^k - 2^52`;
4. floor/ceil mantissas, both canonical bit patterns, both endpoint decodes
   and both enclosure inequalities.

Declared `checked_facts` (22 fields), each required to equal the recomputed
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
difference_matches_recomputed
difference_nonnegative_holds
shifted_difference_in_range
scaled_matches_shifted_difference
scaled_in_range
down_bits_encoded
up_bits_encoded
down_mantissa_valid
up_mantissa_valid
down_decodes
up_decodes
down_le_difference
difference_le_up
outward_subtraction_holds
```

Rejected inputs include: float/string/bool/non-integer fields, malformed
rational pairs, missing contract fields, input patterns outside positive-normal
form, `mR > mL`, input exponents other than `E`, output exponents other than
`F`, a shift with `E != F + k`, shifted differences outside
`[2^52, 2^53 - 1]`, substituted decode/difference/endpoint values, false or
missing facts, stale hash, foreign claim/checker version and attempts to force
acceptance through declared flags.

## 4. Boundaries and non-claims

The slice claims only the model-level enclosure above for two canonical
positive normal patterns in the same binade with a checked output-binade
witness. It explicitly does **not** claim:

- full binary64 subtraction or arithmetic `+ - × /`;
- addition, multiplication, division or division-by-zero policy;
- negative or zero differences, signed zero, or any `sign = true` pattern;
- general renormalization or binade selection for arbitrary binary64 inputs;
- overflow, underflow, subnormal patterns, NaN or Infinity;
- IEEE-754 rounding modes, process `fenv`, exception flags or current rounding
  state;
- LLVM/Cython/compiled conformance or endpoints produced by a compiled binary;
- arbitrary `Fraction → bits` conversion;
- removal of `IEEE_754_rounding` from `excluded_claims`;
- any `verified` status or Level 3 declaration.

The base `_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS` is preserved in full. The 3a,
3b and 3c1 boundaries are unchanged. Slice-specific non-claims are:

```text
full_binary64_conformance
binary64_arithmetic
full_binary64_addition
full_binary64_subtraction
binary64_multiplication
binary64_division
cross_binade_renormalization
binary64_negative_difference
binary64_zero_difference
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

`binary64_subtraction` is not repeated as a non-claim here because this slice
does prove a narrow, declared subtraction enclosure; `full_binary64_subtraction`
is excluded instead. The wider `full_binary64_outward_rounding` and
`rounding_mode_conformance` remain excluded, so the shared base set and the
accepted 3a/3b/3c1 boundaries are not weakened. The generic
`binary64_outward_rounding` non-claim is not repeated for the same reason as in
accepted slices 3b and 3c1.

## 5. Governance and verification

`stage6`/`declared`, the freeze tag, toolchain pin and `ORACLE_NON_CLAIMS`
remain unchanged. `allowed_bound_claims` grows by exactly one.
`excluded_claims` must be byte-identical in the Python spec, registry, manifest
and generated docs. The manifest must be regenerated and `--check` current.

This ADR must be accepted by independent fresh-context review before any
proof code is written. Pre-commit checklist:

1. Accept this ADR and record it in its own commit before the slice commit.
2. Regenerate `proofs/theorem_manifest.json` and `doc/src/proof_specs.rst`,
   run `--check`, confirm the 3c2 entry/section is present and `excluded_claims`
   match across spec/registry/manifest/docs.
3. `lake build IntvalpyKernel` and `#print axioms` for the 3c2 theorem.
4. Focused tests, manifest/generated-spec/trusted-base tests, full
   `unittest discover`, and `git diff --check`.
5. Wheel reinstall with removal of `build/` and
   `intvalpy/kernel/interval_arithmetics.cpp`.
6. Independent fresh-context audit with no P0/P1/P2 findings.

The discarded feasibility prototype was kept outside the repository and
deleted before acceptance; no 3c2 proof code existed in the repository before
this ADR commit. Only after all gates pass, commit the slice locally on
`master`; do not push.
