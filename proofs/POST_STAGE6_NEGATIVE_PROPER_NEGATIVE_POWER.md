# Post-Stage 6 algebraic core: negative powers of a negative proper base

This document records one narrow Stage 2 slice of the LEVEL3 plan. It proves
exact bounded negative exponents of strictly negative proper rational endpoint
pairs. It is not a new formal stage: the manifest remains `"stage": "stage6"`
with `"status": "declared"`. The freeze tag, toolchain pin and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `kernel.negative_proper_negative_power.v1`
- Lean theorem: `negative_proper_negative_power`
- Proof file: `kernel/NegativeProperNegativePower.lean`
- Python checker: `ip.check_negative_proper_negative_power_proof`
- Public spec: `ip.negative_proper_negative_power_spec_facts`

The base must be a finite rational endpoint pair `[lower, upper]` with
`lower ≤ upper < 0`. The negative exponent is bounded by the checker to
`-32..-1`. A negative exponent `-n` is the natural power of the reciprocal
interval `[1/upper, 1/lower]`, which is again strictly negative proper. The
Lean theorem proves, by reusing the negative-base natural-power theorem, that:

- even magnitude `2*m` is strictly positive proper with endpoints
  `(1/lower)^(2*m)` and `(1/upper)^(2*m)`;
- odd magnitude `2*m+1` is strictly negative proper with endpoints
  `(1/upper)^(2*m+1)` and `(1/lower)^(2*m+1)`.

The Python checker independently recomputes the reciprocal endpoints, the
repeated exact rational Kaucher product, the parity-dependent endpoint powers
and the sign of the result. It rejects wrong reciprocals, wrong endpoints or
results, false or missing contract flags, malformed endpoints, out-of-range
exponents, non-negative, zero-crossing or improper bases, non-dictionary
inputs, stale hashes and foreign claims.

## Boundary

This is a bounded negative-power core for strictly negative proper bases only.
It proves nothing about:

- full integer-power support or natural powers of negative bases;
- positive, zero-containing, crossing or improper bases;
- unbounded exponent certificates;
- division support;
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
the new tests are in `test/test_negative_proper_negative_power_core.py`.
