# ADR — WP-3 slice 3b: positive-normal outward rounding supplement

Status: `ADR_ACCEPTED` by independent fresh-context review after one revision.
It elaborates the accepted `LEVEL3_WP3_BINARY64_MODEL_ADR.md`, §5 row 3b. The
3a slice remains committed and unchanged. Proof artifacts for 3b were prepared
only as an uncommitted candidate while this supplement was under review; this
ADR is recorded in its own commit before the slice commit. Finalization of the
slice is gated on every pre-commit check below.

## 1. Decision

Implement exactly one narrow slice for outward enclosures of exact rational
values in one declared positive normal binade of the bitwise binary64 model
adopted by D2. Keep the executable object a bit container
(`sign : Bool`, `exponent : Nat`, `mantissa : Nat`) and keep all arithmetic in
the theorem in `ℚ`/`ℤ`; no `Float`, no process `fenv`, no LLVM/Cython binding.

Identifiers:

```text
claim / theorem ID: kernel.binary64_normal_outward_rounding.v1
Lean theorem:       binary64_positive_normal_outward_rounding
proof file:         kernel/Binary64OutwardRounding.lean
Python checker:     ip.check_binary64_normal_outward_rounding_proof
POST document:      proofs/POST_STAGE6_BINARY64_NORMAL_OUTWARD_ROUNDING.md
```

The ID contains no `verified`. `external_hypotheses` is empty. Only one new
Lean module root is added to `proofs/lakefile.toml`.

## 2. Exact theorem contract

Let

```text
step   (E) = (2 : ℚ) ^ ((E : ℤ) - 1075)
scaled (E, x) = x / step(E) - (2 ^ 52 : ℚ)
```

For an exponent field `1 ≤ E ≤ 2045` and a rational `x` satisfying

```text
0 ≤ scaled(E, x) ≤ (2 ^ 52 : ℚ) - 1
```

define canonical bit containers with `sign = false`, `exponent = E` and

```text
mantissa_down = Int.floor(scaled(E, x)).toNat
mantissa_up   = Int.ceil(scaled(E, x)).toNat
```

The theorem proves:

```text
decodePositiveNormal(roundDownPositiveNormal(E, x, proofs)) ≤ x
x ≤ decodePositiveNormal(roundUpPositiveNormal(E, x, proofs))
```

where `decodePositiveNormal` is the already accepted 3a decode function. The
proof uses `Int.floor_le`, `Int.le_ceil`, positivity of `step`, and the 3a
decode/encode lemma. The exponent is computed in `ℤ`, never as saturated `Nat`
subtraction. `E ≤ 2045` excludes the top binade, whose overflow/carry policy is
a later slice. The proof must contain no `sorry`, `admit`, `unsafe` or `axiom`;
accepted axioms are only `propext`, `Classical.choice`, `Quot.sound`.

## 3. Checker contract

The checker reads only the certificate envelope and proof inputs/facts. It
must not read `is_certified`, declared flags, manifest status or any external
configuration.

Wire format:

- `exponent`: exact Python `int` (bools, floats and strings rejected).
- `value`, `down_value`, `up_value`: strict
  `{numerator: int, denominator: int > 0}` parsed into `Fraction`.
- `down_bits`, `up_bits`: strict dictionaries with `sign is False` and exact
  integer `exponent`/`mantissa`.
- Contract fields exactly as in `binary64_normal_outward_rounding_spec_facts`.

The checker independently recomputes `step`, `scaled`, both floor/ceil
significands, both bit patterns, both decoded endpoints and both enclosure
inequalities using `Fraction` and `math.floor`/`math.ceil` (exact on rational
inputs). Every `checked_facts` value must equal the recomputed value *and* be
exactly `True`. Out-of-range exponent/scaled significand, substituted bit
patterns or endpoint values, false/missing facts, float/string fields, stale
hash, foreign claim/checker version and attempts to force acceptance through
declared flags are rejected.

## 4. Boundaries and non-claims

The slice claims only the model-level inequality above inside the declared
safe positive-normal binade. It explicitly does **not** claim:

- full binary64 outward rounding, IEEE-754 rounding-mode conformance or any
  other rounding mode;
- binary64 arithmetic `+ - × /`, division rounding or arbitrary `Fraction →
  bits` conversion;
- overflow, underflow, subnormal patterns, NaN or Infinity;
- process-wide `fenv`, exception flags, LLVM/Cython conformance or observed
  endpoints produced by a compiled binary;
- removal of `IEEE_754_rounding` from the shared base non-claims;
- any `verified` status or Level 3 declaration.

The base `_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS` is preserved in full. The 3a
claim and its excluded-claim set are unchanged. For 3b, the slice-specific
non-claims are:

```text
full_binary64_conformance
binary64_arithmetic
full_binary64_outward_rounding
fraction_to_binary64_conversion
overflow_underflow_subnormal
NaN_infinity_enclosure
fenv_state
rounding_mode_conformance
observed_endpoints_produced_by_the_declared_binary
compiler_flags_conformance
observed_float_inputs
```

`binary64_outward_rounding` is intentionally not repeated here: this slice is
precisely a *model-level* outward-rounding claim, and the two replacement terms
`full_binary64_outward_rounding` and `rounding_mode_conformance` delimit it
more sharply than the generic 3a non-claim. This does not weaken the shared
base set or the 3a boundary.

## 5. Governance and verification

`stage6`/`declared`, the freeze tag, toolchain pin and `ORACLE_NON_CLAIMS`
remain unchanged. `allowed_bound_claims` grows by exactly one.
`excluded_claims` must be byte-identical in the Python spec, registry, manifest
and generated docs. The manifest must be regenerated and `--check` current.

Explicit pre-commit checklist:

1. Regenerate `proofs/theorem_manifest.json` with
   `manage_theorem_manifest.py --generate`, then run `--check`; confirm the 3b
   entry is present and its proof/statement SHA values are current.
2. Regenerate `doc/src/proof_specs.rst` with `generate_proof_specs.py` from the
   installed package, then run `--check`; confirm the 3b section is present.
3. Verify `excluded_claims` are byte-identical across the Python spec,
   `theorem_registry.json`, `theorem_manifest.json` and generated docs.
4. `lake build IntvalpyKernel` and `#print axioms` for the 3b theorem.
5. Focused tests, manifest/generated-spec/trusted-base tests, full
   `unittest discover`, and `git diff --check`.
6. Wheel reinstall with removal of `build/` and
   `intvalpy/kernel/interval_arithmetics.cpp`.
7. Independent fresh-context audit with no P0/P1/P2 findings.

Only after all gates pass, commit locally on `master`; do not push. The current
uncommitted proof artifacts are candidates, not an accepted or committed slice.
