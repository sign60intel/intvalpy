# Post-Stage 6 algebraic core: bounded negative power of a positive proper base

This document records one narrow Stage 2 slice of the LEVEL3 plan. It proves
exact bounded negative exponents of strictly positive proper rational endpoint
pairs. It is not a new formal stage: the manifest remains `"stage": "stage6"`
with `"status": "declared"`. The freeze tag, toolchain pin and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `kernel.positive_proper_negative_power.v1`
- Lean theorem: `positive_proper_negative_power`
- Proof file: `kernel/PositiveProperNegativePower.lean`
- Python checker: `ip.check_positive_proper_negative_power_proof`
- Public spec: `ip.positive_proper_negative_power_spec_facts`

The base must be a finite rational endpoint pair `[lower, upper]` with
`0 < lower ≤ upper`. The exponent magnitude is bounded by the checker to
`1..32`. The theorem defines `krNegPow interval n` as
`krNatPow (reciprocal interval) n` and proves that the result is strictly
positive proper with endpoints `(1 / upper)^n` and `(1 / lower)^n`.

The Python checker independently recomputes the reciprocal endpoints, the
bounded exponent magnitude, the exact rational product recursion and both
endpoint powers. It rejects wrong reciprocals, wrong results, false or missing
contract flags, malformed endpoints, out-of-range or nonnegative exponents,
non-positive or improper bases, non-dictionary inputs, stale hashes and foreign
claims.

## Boundary

This is a bounded negative-power core only. It proves nothing about:

- full integer-power support or natural powers;
- unbounded exponent certificates;
- zero-containing, crossing, negative or improper bases;
- division support beyond the reciprocal used by this theorem;
- polynomial DAG evaluation or point-value enclosure;
- solution-set, optimal or sharp enclosure;
- IEEE-754 rounding, Cython, libm, fenv, binary64 or compiled conformance.

## Verification command set

The Python commands assume the package (including its Cython extension) has
already been built and installed into the active interpreter; the Lean build
builds only the proofs. From the repository root, run `python -m pip install .`
once before the documentation check.

```bash
cd proofs
lake build IntvalpyKernel
python manage_theorem_manifest.py --check
python ../doc/generate_proof_specs.py --check
```

The Python suite runs through `python -m unittest discover` from outside the
source tree, for example
`python -m unittest discover -s /abs/path/to/intvalpy/test -t /abs/path/to/intvalpy/test -p "*.py"`;
the new tests are in `test/test_positive_proper_negative_power_core.py`.
