# Post-Stage 6 algebraic slice: family-hull monotonicity

This document records one narrow algebraic slice added after the frozen Stage 6
rational boundary. It is not a new formal stage: the manifest remains at
`"stage": "stage6"`. The freeze tag, toolchain pin, manifest status and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `kernel.family_hull_monotonicity.v1`
- Lean theorem: `family_hull_monotonicity`
- Proof file: `kernel/FamilyHullMonotonicity.lean`
- Python checker: `ip.check_family_hull_monotonicity_proof`
- Public spec: `ip.family_hull_monotonicity_spec_facts`

The theorem is machine-checked over two nonempty finite families of rational
boxes with the same number of members. If every inner member is endpointwise
included in the corresponding outer member, then the componentwise hull of the
inner family is endpointwise included in the componentwise hull of the outer
family. The proof uses monotonicity of finite image minima and maxima.

## Boundary

The core proves no theorem about:

- solution-set enclosure or solution-set width;
- optimal or sharp enclosures;
- global range optimality;
- division or integer powers;
- transcendental functions;
- mean-value identities;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

The Python checker recomputes both hulls from the member boxes and the endpoint
inclusion. It does not trust declared hull values or flags. Empty families and
different cardinalities are rejected; zero-dimensional boxes are accepted.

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

The Python suite runs through `unittest discover`; the new tests are in
`test/test_family_hull_monotonicity_core.py`.
