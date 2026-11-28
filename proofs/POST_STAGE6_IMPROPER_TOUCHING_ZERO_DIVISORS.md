# Post-Stage 6 algebraic core: improper touching-zero zero-divisor witness

This document records one narrow Stage 2 slice of the LEVEL3 plan. It adds a new
machine-checked improper zero-divisor witness class inside the frozen rational
boundary. It is not a new formal stage: the manifest remains `"stage": "stage6"`
with `"status": "declared"`. The freeze tag, toolchain pin and Oracle non-claims
are unchanged.

## Claim and theorem

- Bound claim: `kernel.improper_touching_zero_zero_divisor.v1`
- Lean theorem: `improper_touching_zero_zero_divisor`
- Proof file: `kernel/ImproperTouchingZeroDivisors.lean`
- Python checker: `ip.check_improper_touching_zero_divisor_proof`
- Public spec: `ip.improper_touching_zero_divisor_spec_facts`

For finite rational endpoint pairs, one factor is `improperTouchingZero` when it
is `[a, 0]` with `a > 0` or `[0, b]` with `b < 0`. The other factor is
`properContainsZero`: it is proper, contains zero and is not the exact zero
interval. In either order the exact Kaucher product is `[0, 0]` and both factors
are nonzero. The Lean proof unfolds the positive/negative endpoint formula and
reduces both recomputed endpoints to zero in all four touching orientations.

The Python checker recomputes the four descriptive touching/containment flags,
the accepted orientation, both nonzero factors and the exact rational Kaucher
product. It accepts either order and rejects crossing-zero improper factors,
proper factors that do not contain zero, the exact zero interval as a factor,
wrong products, false or missing contract flags, malformed endpoints,
non-dictionary inputs, stale hashes and foreign claims.

## Boundary

This is one explicit improper touching-zero witness class, not a full
classification of zero divisors. The promotion proves nothing about:

- a full classification of all zero-divisor cases;
- a full classification of all improper zero-divisor cases;
- crossing improper zero-divisor witnesses beyond the existing separate slice;
- division, integer powers or transcendental functions;
- polynomial DAG evaluation or point-value enclosure;
- solution-set enclosure or global range optimality;
- optimal or sharp enclosures;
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
the new tests are in `test/test_improper_touching_zero_divisor_core.py`.
