# Post-Stage 6 promotion: split boxes subset parent helper

This document records one narrow promotion of an already machine-checked helper
lemma after the frozen Stage 6 rational boundary. It is not a new formal stage
and introduces no new Lean theorem: the manifest remains at `"stage": "stage6"`.
The freeze tag, toolchain pin, manifest status and Oracle non-claims are
unchanged.

## Claim and theorem

- Bound claim: `kernel.split_boxes_subset_parent.v1`
- Lean theorem: `split_boxes_subset_parent` (promoted, not new)
- Proof file: `kernel/SubdivisionHullCore.lean`
- Python checker: `ip.check_split_boxes_subset_parent_proof`
- Public spec: `ip.split_boxes_subset_parent_spec_facts`

For a rational box, a coordinate and a cut between that coordinate's endpoints,
both halves produced by the split are endpointwise subsets of the parent box.
The Python checker recomputes both halves, the cut range and both inclusions.
Endpoint cuts and fractional endpoints are accepted. Empty boxes, invalid
coordinates, out-of-range or malformed cuts, wrong halves, false flags,
non-dictionary inputs, stale hashes and foreign claims are rejected.

## Boundary

The promotion proves nothing about:

- polynomial DAG evaluation or point-value enclosure;
- solution-set enclosure or global range optimality;
- optimal or sharp enclosures;
- solution-set widths;
- division, integer powers or transcendental functions;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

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
the new tests are in `test/test_split_boxes_subset_parent_core.py`.
