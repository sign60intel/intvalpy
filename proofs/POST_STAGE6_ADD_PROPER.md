# Post-Stage 6 promotion: addition properness helper

This document records one narrow promotion of an already machine-checked helper
lemma after the frozen Stage 6 rational boundary. It is not a new formal stage
and introduces no new Lean theorem: the manifest remains at `"stage": "stage6"`.
The freeze tag, toolchain pin, manifest status and Oracle non-claims are
unchanged.

## Claim and theorem

- Bound claim: `kernel.add_proper.v1`
- Lean theorem: `add_proper` (promoted, not new)
- Proof file: `kernel/IntervalWidthAdditivity.lean`
- Python checker: `ip.check_add_proper_proof`
- Public spec: `ip.add_proper_spec_facts`

For proper rational intervals `left` and `right`, the endpointwise sum is
proper. The Python checker recomputes the sum and checks both input properness
and sum properness from endpoint data. Input properness is checked, not trusted.

## Boundary

The promotion proves nothing about:

- improper Kaucher intervals;
- solution-set enclosure or global range optimality;
- optimal or sharp enclosures;
- point-value or polynomial DAG evaluation enclosure;
- division, integer powers or transcendental functions;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

Degenerate point intervals are accepted.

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
the new tests are in `test/test_add_proper_core.py`.
