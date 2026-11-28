# ADR — WP-3 slice 3c1: positive-normal binary64 addition enclosure

Status: `ADR_ACCEPTED` by independent fresh-context review after one revision.
It elaborates `LEVEL3_WP3_BINARY64_MODEL_ADR.md` §5 row 3c as a first narrow
sub-slice. The accepted 3a and 3b slices remain committed and unchanged; this
ADR is recorded in its own commit before any 3c proof code.

## 1. Decision and identifiers

Prove exactly one new theorem: outward enclosure for the **sum of two positive
normal binary64 bit patterns in the same binade**, with the resulting enclosure
expressed in the next binade. Do not attempt subtraction, multiplication,
division, cross-binade renormalization, overflow/underflow, subnormal,
NaN/Infinity, `fenv`, IEEE rounding-mode conformance or compiled conformance.

```text
sub-slice:            3c1 (first part of WP-3 step 3c)
claim / theorem ID:   kernel.binary64_positive_normal_addition.v1
Lean theorem:         binary64_positive_normal_addition_outward
proof file:           kernel/Binary64PositiveNormalAddition.lean
Lean root:            kernel.Binary64PositiveNormalAddition (only new root)
Python checker:       ip.check_binary64_positive_normal_addition_proof
POST document:        proofs/POST_STAGE6_BINARY64_POSITIVE_NORMAL_ADDITION.md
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

Let the two input patterns have common exponent field `E` with:

```text
1 ≤ E ≤ 2044
sign = false (on both inputs)
0 ≤ mL < 2^52
0 ≤ mR < 2^52
```

Their exact rational decodes are:

```text
left  = (2^52 + mL) * step(E)
right = (2^52 + mR) * step(E)
sum   = left + right
```

Because `step(E + 1) = 2 * step(E)`, the sum in the next binade satisfies:

```text
scaledMantissa (E + 1) sum
  = sum / step(E + 1) - 2^52
  = ((mL + mR : ℚ) / 2)
```

and `0 ≤ scaledMantissa (E + 1) sum ≤ (2^52 : ℚ) - 1`. Since `E + 1 ≤ 2045`,
the accepted 3b theorem applies and gives canonical bit patterns
`down_bits` and `up_bits` in binade `E + 1`. The theorem proves:

```text
decodePositiveNormal down_bits ≤ sum
sum ≤ decodePositiveNormal up_bits
```

The proof uses the step identity, the scaled-mantissa identity, and the
already accepted 3b theorem. It must have no `sorry`, `admit`, `unsafe` or
`axiom`; accepted axioms remain `propext`, `Classical.choice`, `Quot.sound`.

## 3. Checker contract

The checker reads only the certificate envelope and proof inputs/facts. It
must not read `is_certified`, declared flags, manifest status or external
configuration.

Wire format:

- `exponent`: exact Python `int` — bools, floats and strings rejected — with
  `1 ≤ exponent ≤ 2044`.
- `left_bits`, `right_bits`: strict bit dictionaries with `sign is False`,
  `exponent == exponent` and exact integer mantissas in `[0, 2^52)`; bools,
  floats and strings are rejected for every field.
- `left_value`, `right_value`, `sum_value`: strict
  `{numerator: int, denominator: int > 0}` parsed into `Fraction`; numerator
  and denominator reject bools, floats and strings.
- `down_bits`, `up_bits`: strict bit dictionaries with `sign is False`,
  `exponent == exponent + 1` and exact integer mantissas in `[0, 2^52)`; bools,
  floats and strings are rejected for every field.
- `down_value`, `up_value`: strict rational decodes of `down_bits`/`up_bits`,
  using the same integer-only rational parsing.
- Contract fields exactly as in
  `binary64_positive_normal_addition_spec_facts`.

The checker independently recomputes both decodes, their exact sum, the step
and scaled significand in binade `E + 1`, the floor/ceil mantissas, both
canonical bit patterns, both endpoint decodes and both enclosure inequalities
using `Fraction`. Every declared `checked_facts` value must equal the
recomputed value *and* be exactly `True`.

Rejected inputs include: float/string/non-integer fields, malformed rational
pairs, missing contract fields, input patterns outside positive-normal form,
input exponents other than `E`, output exponents other than `E + 1`,
substituted decode/sum/endpoint values, false or missing facts, stale hash,
foreign claim/checker version and attempts to force acceptance through
declared flags.

## 4. Boundaries and non-claims

The slice claims only the model-level enclosure above for two canonical
positive normal patterns in the same binade. It explicitly does **not**
claim:

- full binary64 addition or arithmetic `+ - × /`;
- subtraction, multiplication, division or division-by-zero policy;
- correct binade selection or renormalization for arbitrary binary64 inputs;
- overflow, underflow, subnormal patterns, NaN or Infinity;
- IEEE-754 rounding modes, process `fenv`, exception flags or current rounding
  state;
- LLVM/Cython/compiled conformance or endpoints produced by a compiled binary;
- arbitrary `Fraction → bits` conversion;
- removal of `IEEE_754_rounding` from `excluded_claims`;
- any `verified` status or Level 3 declaration.

The base `_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS` is preserved in full. The
3a and 3b boundaries are unchanged. Slice-specific non-claims are:

```text
full_binary64_conformance
binary64_arithmetic
full_binary64_addition
binary64_subtraction
binary64_multiplication
binary64_division
cross_binade_renormalization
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

This slice proves only the enclosure for the declared sum of two same-binade
positive-normal patterns. The wider `full_binary64_outward_rounding` and
`rounding_mode_conformance` remain excluded, so the shared base set and the
accepted 3a boundary are not weakened; the generic `binary64_outward_rounding`
non-claim is not repeated here for the same reason as in accepted slice 3b.

## 5. Governance and verification

`stage6`/`declared`, the freeze tag, toolchain pin and `ORACLE_NON_CLAIMS`
remain unchanged. `allowed_bound_claims` grows by exactly one.
`excluded_claims` must be byte-identical in the Python spec, registry, manifest
and generated docs. The manifest must be regenerated and `--check` current.

This ADR must be accepted by independent fresh-context review before any
proof code is written. Pre-commit checklist:

1. Accept this ADR and record it in its own commit before the slice commit.
2. Regenerate `proofs/theorem_manifest.json` and `doc/src/proof_specs.rst`,
   run `--check`, confirm the 3c1 entry/section is present and `excluded_claims`
   match across spec/registry/manifest/docs.
3. `lake build IntvalpyKernel` and `#print axioms` for the 3c1 theorem.
4. Focused tests, manifest/generated-spec/trusted-base tests, full
   `unittest discover`, and `git diff --check`.
5. Wheel reinstall with removal of `build/` and
   `intvalpy/kernel/interval_arithmetics.cpp`.
6. Independent fresh-context audit with no P0/P1/P2 findings.

Only after all gates pass, commit the slice locally on `master`; do not push.
