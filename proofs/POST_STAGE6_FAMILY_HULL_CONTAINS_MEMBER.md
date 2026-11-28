# Post-Stage 6 promotion: family hull member containment helper

This document records one narrow promotion of an already machine-checked helper
lemma after the frozen Stage 6 rational boundary. It is not a new formal stage
and introduces no new Lean theorem: the manifest remains at `"stage": "stage6"`.
The freeze tag, toolchain pin, manifest status and Oracle non-claims are
unchanged.

## Claim and theorem

- Bound claim: `kernel.family_hull_contains_member.v1`
- Lean theorem: `family_hull_contains_member` (promoted, not new)
- Proof file: `kernel/MultiBoxHullEnclosure.lean`
- Python checker: `ip.check_family_hull_contains_member_proof`
- Public spec: `ip.family_hull_contains_member_spec_facts`

For a nonempty finite family of rational boxes and a selected member index, the
componentwise hull contains that member endpointwise. The Python checker
recomputes the family hull, the selected member and endpointwise inclusion. Empty
families, mismatched dimensions, invalid indices, wrong box data, false flags,
non-dictionary inputs, stale hashes and foreign claims are rejected.
Zero-dimensional boxes are accepted.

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
the new tests are in `test/test_family_hull_contains_member_core.py`.
