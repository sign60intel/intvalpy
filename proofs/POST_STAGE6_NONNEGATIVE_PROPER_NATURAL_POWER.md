# Post-Stage 6 algebraic core: nonnegative proper natural power

This document records one narrow Stage 2 slice of the LEVEL3 plan. It adds a new
machine-checked exact rational power core inside the frozen rational boundary.
It is not a new formal stage: the manifest remains `"stage": "stage6"` with
`"status": "declared"`. The freeze tag, toolchain pin and Oracle non-claims are
unchanged.

## Claim and theorem

- Bound claim: `kernel.nonnegative_proper_natural_power.v1`
- Lean theorem: `krNatPow_nonnegative_proper`
- Proof file: `kernel/NonnegativeProperNaturalPower.lean`
- Python checker: `ip.check_nonnegative_proper_natural_power_proof`
- Public spec: `ip.nonnegative_proper_natural_power_spec_facts`

For a finite rational endpoint pair with `0 ≤ lower ≤ upper` and natural
exponent `n`, the recursive product `krNatPow interval n` remains nonnegative
proper and has endpoints `lower ^ n` and `upper ^ n`. The Lean proof first shows
that the product of two nonnegative proper rational endpoint pairs uses only the
lower-lower and upper-upper corner products, then inducts on `n` using
`pow_nonneg` and `pow_le_pow_left₀`.

The Python checker recomputes the bounded exponent, the nonnegative proper base,
the exact rational Kaucher power from `(1, 1)` by repeated `_kaucher_mul`, both
ordinary endpoint powers and the declared result. It accepts exponents from `0`
through `32` and rejects negative exponents, unbounded exponents, malformed
endpoints, crossing or improper bases, wrong results, false or missing contract
flags, non-dictionary inputs, stale hashes and foreign claims.

## Boundary

This is one finite rational natural-power core, not full integer power support.
The promotion proves nothing about:

- negative exponents or reciprocal powers;
- zero-crossing, strictly negative or improper bases;
- unbounded certificate exponents;
- full integer power support for all Kaucher interval classes;
- division, transcendental functions or polynomial DAG evaluation;
- point-value, solution-set or optimal/sharp enclosure;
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
the new tests are in `test/test_nonnegative_proper_natural_power_core.py`.
