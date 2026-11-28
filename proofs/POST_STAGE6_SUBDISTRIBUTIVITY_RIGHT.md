# Post-Stage 6 algebraic slice: right interval subdistributivity

This document records one narrow algebraic slice added after the frozen Stage 6
rational boundary. It is not a new formal stage: the manifest remains at
`"stage": "stage6"`. The freeze tag, toolchain pin, manifest status and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `kernel.interval_subdistributivity_right.v1`
- Lean theorem: `irMul_add_subdistributive_right`
- Proof file: `kernel/IntervalSubdistributivityRight.lean`
- Python checker: `ip.check_interval_subdistributivity_right_proof`
- Public spec: `ip.interval_subdistributivity_right_spec_facts`

The theorem is machine-checked for proper rational endpoint pairs. The classical
interval product of an endpointwise sum is included in the sum of the two
products: `(A + B) · C ⊆ A·C + B·C`. The proof uses only the defining minima and
maxima of the four corner products; properness hypotheses align the statement
with the Python checker's contract. The Python checker recomputes the sum, each
product, their sum and the inclusion.

## Boundary

The core proves no theorem about:

- equality distributivity;
- improper Kaucher intervals;
- solution-set enclosure or global range optimality;
- optimal or sharp enclosures;
- point-value or polynomial DAG evaluation enclosure;
- division, integer powers or transcendental functions;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

Degenerate point intervals are accepted. The Python checker validates the
supplied intervals and does not trust declared derived endpoints or flags.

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
the new tests are in `test/test_interval_subdistributivity_right_core.py`.
