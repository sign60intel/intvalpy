# Post-Stage 6 algebraic core: improper crossing × proper touching-zero witness

This document records one narrow Stage 2 slice of the LEVEL3 plan. It closes the
remaining explicit zero-divisor witness pattern found by the rational-grid
review: a crossing improper factor multiplied by a proper factor that touches
zero. It is not a new formal stage: the manifest remains `"stage": "stage6"` with
`"status": "declared"`. The freeze tag, toolchain pin and Oracle non-claims are
unchanged.

## Claim and theorem

- Bound claim: `kernel.improper_crossing_touching_zero_divisor.v1`
- Lean theorem: `improper_crossing_touching_zero_divisor`
- Proof file: `kernel/ImproperCrossingTouchingDivisors.lean`
- Python checker: `ip.check_improper_crossing_touching_zero_divisor_proof`
- Public spec: `ip.improper_crossing_touching_zero_divisor_spec_facts`

The model defines `crossingImproper` as `lower > 0 ∧ upper < 0`, and
`properTouchingZero` as either `[0, b]` with `b > 0` or `[a, 0]` with `a < 0`.
The theorem states that in both operand orders the exact rational Kaucher
product is `[0, 0]` and both factors are nonzero.

The Python checker decodes both factors and the declared product, recomputes both
orientation predicates, both nonzero facts, the exact rational product and the
zero-divisor conclusion. It rejects wrong products, false or missing contract
flags, malformed endpoints, non-dictionary inputs, stale hashes and foreign
claims.

## Boundary

This is one witness class, not a full classification of Kaucher zero divisors.
It proves nothing about:

- a full classification of all zero-divisor cases;
- a full classification of all improper zero-divisor cases;
- division, powers or transcendental functions;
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
the new tests are in `test/test_improper_crossing_touching_zero_divisor_core.py`.
