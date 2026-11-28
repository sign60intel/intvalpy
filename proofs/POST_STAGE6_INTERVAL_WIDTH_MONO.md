# Post-Stage 6 promotion: interval width monotonicity helper

This document records one narrow promotion of an already machine-checked helper
lemma after the frozen Stage 6 rational boundary. It is not a new formal stage
and introduces no new Lean theorem: the manifest remains at `"stage": "stage6"`.
The freeze tag, toolchain pin, manifest status and Oracle non-claims are
unchanged.

## Claim and theorem

- Bound claim: `kernel.interval_width_mono.v1`
- Lean theorem: `interval_width_mono` (promoted, not new)
- Proof file: `kernel/PolynomialDagWidthMonotonicity.lean`
- Python checker: `ip.check_interval_width_mono_proof`
- Public spec: `ip.interval_width_mono_spec_facts`

For rational intervals `inner` and `outer` with `Included inner outer`, endpoint
width satisfies `width inner ≤ width outer`. The Python checker recomputes
inclusion and both widths from endpoint data and compares them with the declared
contract. Inclusion is checked, not trusted.

## Boundary

The promotion is an interval inequality only. It proves no theorem about DAG
evaluation, point-value or polynomial DAG enclosure, solution-set widths,
optimal or sharp enclosures, interval division, powers, transcendental
functions, binary64 or compiled IEEE-754 arithmetic, Cython, libm, fenv or
binary64 conformance.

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
the new tests are in `test/test_interval_width_mono_core.py`.
