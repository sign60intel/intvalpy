# POST Stage 6: binary64 checker `fenv` independence

This document records the scope of WP-3 slice 3e. The envelope remains
`stage6`/`declared`; this is not a Level 3 declaration.

## Claim and theorem

- Bound claim: `kernel.binary64_checker_fenv_independence.v1`
- Lean theorem: `binary64_checker_fenv_independence`
- Proof file: `kernel/Binary64CheckerFenvIndependence.lean`
- Python checker: `ip.check_binary64_checker_fenv_independence_proof`

The proof reuses `IntvalpyKernel.Binary64.Bits` from slice 3a and the accepted
3d3 predicate `reservedPositivePattern`. It introduces finite syntactic tags
`RoundingMode` and `CheckerVerdict`, plus a `CheckerContext` structure whose
rounding-mode field is a finite tag and whose exception-flag and interface-tag
fields are syntactic `Nat` side-channel data. The entire context is discarded
by the checker. These fields are not a process
`fenv`, an IEEE rounding-mode implementation, observed exception flags, LLVM or
Cython code, or a concrete `double`.

`reservedPatternVerdict` accepts exactly the reserved positive patterns of 3d3:
`sign = false`, `exponent = 2047` and `mantissa < 2^52`. `checkerInterface`
returns that verdict and discards the context. The theorem proves, for every
`Bits` and any two contexts, that the two verdicts are equal and that acceptance
is equivalent to `reservedPositivePattern bits`. The universal claim is over all
abstract contexts; it says nothing about a compiled implementation.

## Checker semantics

The checker parses `bits` as a strict container with `sign is False`, exact
integer `exponent`/`mantissa` (booleans and floats rejected), `exponent ≥ 0` and
`0 ≤ mantissa < 2^52`, matching the Lean `Nat` fields and the 3d3 checker.
`declared_verdict` must be exactly the string `'accept'` or `'reject'`.

Forbidden fields are rejected both at the top level of `inputs` and inside
`bits`:

```text
fenv, rounding_mode, roundingMode, exception_flags, exception_flag,
exceptionFlags, compiled_context, llvm_context, cython_context, interfaceTag,
value, finite_value, rational_value, decode, real_double, float_value
```

Other unknown fields are ignored and cannot alter the verdict; declared flags
such as `is_certified` therefore cannot make a false fact acceptable. The
checker recomputes the reserved-pattern verdict, compares it with
`declared_verdict`, and requires all ten declared `checked_facts` to match the
recomputation and be exactly `True`. `context_independence_recorded` is a
required local fact; the universal independence is supplied by the Lean theorem
and is not replaced by a Python enumeration of rounding modes.

Python checks for this slice are run from `/tmp/opencode` against the freshly
installed wheel before `build/` and `intvalpy/kernel/interval_arithmetics.cpp`
are removed. Consequently the source tree does not import `intvalpy` directly
after cleanup; that absence is expected and is not a checker failure.

## Boundaries

This slice does not claim:

- a verified process `fenv`, rounding mode or exception-flag model;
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

The 39 retained `excluded_claims` tokens plus six new tokens give exactly 45
entries. `division_support`, the compound `overflow_underflow_subnormal` and
generic `binary64_outward_rounding` are not restored.

The proof has no `sorry`, `admit`, `unsafe` or `axiom` declarations. Its axioms
are a subset of `propext`, `Classical.choice` and `Quot.sound`.
`external_hypotheses` is empty. The manifest keeps `stage6`/`declared`, the
freeze tag, the toolchain pin and `ORACLE_NON_CLAIMS` unchanged, and adds
exactly one allowed claim (67→68).
