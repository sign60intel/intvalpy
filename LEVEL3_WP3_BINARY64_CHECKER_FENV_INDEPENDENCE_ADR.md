# ADR: WP-3 slice 3e — binary64 checker `fenv` independence and compiled-interface description

Status: `ADR_ACCEPTED` by independent fresh-context review before any 3e proof
code was written in the repository. The first review returned
`ADR_NEEDS_REVISION` (P1 on Nat bounds for the wire bits, two P2 on the `Bits`
provenance and forbidden-field aliases); the revised ADR returned
`ADR_ACCEPTED` with P0/P1/P2 = 0. The preliminary scratch prototype
`/tmp/opencode/test_checker_fenv_independence.lean` compiled with only
`propext`, `Classical.choice` and `Quot.sound`, and was deleted before
acceptance. This ADR elaborates `LEVEL3_WP3_BINARY64_MODEL_ADR.md` §5 row 3e and
WP-3 steps 4–5. The already accepted 3a, 3b, 3c1, 3c2, 3c3, 3c4, 3d1, 3d2 and
3d3 slices remain committed and unchanged.

## 1. Purpose

WP-3 needs a machine-checked statement that the declared binary64 checker does
not depend on a process rounding state, and an explicit description of the
interface that a future LLVM/Cython layer would have to satisfy. This slice
models only the checker boundary:

- the checker consumes exact bit fields and a syntactic verdict tag;
- it ignores an abstract compiled context containing a rounding mode, exception
  flags and an interface tag;
- the LLVM/Cython connection remains a **description and a non-claim**, to be
  strengthened only in WP-5.

No real `double`, LLVM IR, Cython code, process `fenv`, exception flag, rounding
mode or compiled conformance is verified, observed, substituted or claimed.

## 2. Identifiers

| Artifact | Identifier |
|---|---|
| Bound claim | `kernel.binary64_checker_fenv_independence.v1` |
| Lean theorem | `binary64_checker_fenv_independence` |
| Proof file | `kernel/Binary64CheckerFenvIndependence.lean` |
| Python checker | `ip.check_binary64_checker_fenv_independence_proof` |
| POST document | `proofs/POST_STAGE6_BINARY64_CHECKER_FENV_INDEPENDENCE.md` |

The claim ID contains no `verified`. The spec, registry and manifest have empty
`external_hypotheses`.

## 3. Formal model

The proof imports `kernel.Binary64InfinityNanExclusion` and reuses
`IntvalpyKernel.Binary64.Bits` from slice 3a, imported transitively through that
module. It introduces only finite inductive/structure types:

- `RoundingMode`: four syntactic tags `nearest`, `down`, `up`, `toward_zero`.
  This is not a process `fenv` and not an IEEE rounding-mode implementation.
- `CheckerVerdict`: `accept` or `reject`. This is not a rational or floating
  value.
- `CheckerContext`: an abstract compiled-interface description with fields
  `roundingMode : RoundingMode`, `exceptionFlags : Nat` and
  `interfaceTag : Nat`. These fields model a side channel that the checker does
  not read; they are not observed process state.
- `reservedPatternVerdict bits`: a pure classifier. It returns `accept` exactly
  for `bits.sign = false ∧ bits.exponent = 2047 ∧ bits.mantissa < 2^52`, i.e.
  for `reservedPositivePattern bits` from slice 3d3; otherwise `reject`.
- `checkerInterface ctx bits`: returns `reservedPatternVerdict bits` and
  discards `ctx` by definition.

The theorem statement is exactly:

```lean
theorem binary64_checker_fenv_independence (bits : Bits)
    (c1 c2 : CheckerContext) :
    checkerInterface c1 bits = checkerInterface c2 bits ∧
    (checkerInterface c1 bits = CheckerVerdict.accept ↔
      reservedPositivePattern bits) := ...
```

The first conjunct is context independence: any two abstract compiled contexts
give the same verdict for the same bits. The second conjunct ties the verdict
to the already accepted 3d3 reserved-pattern predicate. There is no decode into
`ℚ`, `Float`, `Real`, LLVM values or NaN payloads, and no arithmetic operation.

The proof must contain no `sorry`, `admit`, `unsafe` or `axiom`, and its axioms
must be a subset of `propext`, `Classical.choice` and `Quot.sound`.

## 4. Python checker contract

The checker accepts `inputs` as a dictionary with:

- `bits`: the strict positive bit container used by slices 3a–3d3 — `sign is
  False` and exact Python integers for `exponent` and `mantissa` (booleans and
  floats are rejected), with `exponent ≥ 0` and `0 ≤ mantissa < 2^52`, matching
  the Lean `Nat` fields and the accepted 3d3 checker;
- `declared_verdict`: an exact string, either `'accept'` or `'reject'`;
- the declared contract fields from `binary64_checker_fenv_independence_spec_facts()`;
- exactly the ten checked facts listed below, each with value exactly `True`.

Forbidden side-channel and decode fields are rejected both at the top level of
`inputs` and inside `bits`:

```text
fenv, rounding_mode, roundingMode, exception_flags, exception_flag,
exceptionFlags, compiled_context, llvm_context, cython_context, interfaceTag,
value, finite_value, rational_value, decode, real_double, float_value
```

The checker recomputes the reserved-pattern verdict from `bits`, compares it
with `declared_verdict`, verifies that no forbidden field is present, and
requires all declared facts to match the recomputation and be exactly `True`.
Any other unknown field outside the declared contract is ignored and cannot
change the verdict: declared flags such as `is_certified` or
`declared_conformant` can never make a false fact acceptable.

Checked facts are exactly:

1. `bits_parsed`
2. `declared_verdict_parsed`
3. `pure_wire_fields_only`
4. `reserved_pattern_verdict_recomputed`
5. `declared_verdict_matches`
6. `no_fenv_fields`
7. `no_compiled_context_fields`
8. `no_numeric_decode_fields`
9. `context_independence_recorded`
10. `binary64_checker_fenv_independence_holds`

`context_independence_recorded` is a required local fact: the checker records
the theorem consequence for the verified reserved-pattern inputs. The universal
context independence is supplied by the Lean theorem and is disclosed here and
in the POST document; it is not replaced by a Python enumeration of rounding
modes. Focused negative tests include negative `exponent`, negative `mantissa`,
`mantissa = 2^52`, booleans or floats in integer fields, wrong verdict tags,
all forbidden fields at both scopes, and false or missing checked facts.

## 5. Boundaries and non-claims

This slice does **not** claim:

- a verified process `fenv`, rounding-mode or exception-flag model;
- LLVM/Cython implementation, binary compatibility or compiled-interface
  conformance;
- a link between Lean bit patterns and a concrete `double`, libm or hardware
  floats;
- IEEE infinity/NaN conformance, quiet/signaling distinctions, payloads,
  signed infinity or NaN comparisons;
- binary64 arithmetic `+ - × /`, overflow/underflow policy, saturation/clamp,
  normal/subnormal transition or arbitrary `Fraction → bits` conversion;
- removal of `IEEE_754_rounding`, `rounding_mode_conformance`, `fenv_state`,
  `compiled_fenv_conformance` or any other earlier non-claim;
- any `verified` status or a Level 3 declaration.

`kernel.binary64_outward_arithmetic.v1` remains unused. The 3a–3d3 artifacts and
boundaries are unchanged.

## 6. Excluded claims

The retained base is `_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS` minus
`division_support`, as in 3c4, 3d1, 3d2 and 3d3. The 3d2 and 3d3 slice-specific
tokens are retained. Exactly six new tokens are appended. The complete ordered
45-token set must be byte-identical in the Python spec, registry, manifest and
generated documentation:

```text
verified_compiled_kernel
IEEE_754_rounding
Cython_extension_conformance
verified_libm_conformance
compiled_fenv_conformance
compiled_binary64_conformance
transcendental_operations
integer_power_support
machine_checked_mean_value_theorem
compiled_kernel_verification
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
verified_process_fenv_independence
LLVM_Cython_implementation_contract
observed_exception_flags
observed_process_rounding_mode
real_double_link
compiled_interface_conformance
```

`division_support`, the compound `overflow_underflow_subnormal` and generic
`binary64_outward_rounding` are not restored.

## 7. Governance and checks

One narrow slice means one theorem, one claim, one checker, one Lean root, one
POST document, focused tests and a fresh-context audit. The accepted ADR is
committed separately before any slice code.

After implementation:

- manifest remains `stage6`/`declared`;
- freeze tag, toolchain pin and the five `ORACLE_NON_CLAIMS` remain unchanged;
- `allowed_bound_claims` grows 67→68 by only the new claim;
- `lake build IntvalpyKernel` succeeds with no `sorry`/`admit`/`unsafe`/`axiom`
  and only allowed axioms;
- manifest/docs `--check`, focused tests, manifest tests, generated-spec tests,
  trusted-base tests and the full `unittest discover` suite pass from
  `/tmp/opencode` against a freshly installed wheel;
- `build/` and `intvalpy/kernel/interval_arithmetics.cpp` are removed before
  commit;
- the scratch prototype is absent before ADR acceptance;
- no push is performed.
