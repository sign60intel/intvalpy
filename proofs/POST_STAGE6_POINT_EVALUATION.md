# Post-Stage 6 algebraic slice: polynomial DAG point evaluation

This document records one narrow algebraic slice added after the frozen Stage 6
rational boundary. It is not a new formal stage: the manifest remains at
`"stage": "stage6"`. The freeze tag, toolchain pin, manifest status and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `expression.polynomial_dag_point_evaluation_exact.v1`
- Lean theorem: `polynomial_dag_point_evaluation_exact`
- Proof file: `kernel/PolynomialDagPointEvaluation.lean`
- Python checker: `ip.check_polynomial_dag_point_evaluation_proof`
- Public spec: `ip.polynomial_dag_point_evaluation_spec_facts`

The theorem is machine-checked for finite rational polynomial DAGs whose
constant intervals are degenerate. Evaluating such a DAG on the degenerate box
built from a rational point returns the degenerate interval whose endpoint is
the ordinary rational scalar evaluation. The proof uses the interval `add`,
`neg` and `irMul` endpoint formulas. The Python checker recomputes both the
interval evaluation and the scalar evaluation from proof inputs.

## Boundary

The core proves no theorem about:

- non-degenerate constant intervals;
- solution-set enclosure or solution-set width;
- optimal or sharp enclosures;
- global range optimality;
- division or integer powers;
- transcendental functions;
- mean-value identities;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

Zero-dimensional points are accepted for constant DAGs; variable nodes require
an in-range coordinate. The Python checker does not trust declared point boxes,
interval values, scalar values or flags.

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

The Python suite runs through `python -m unittest discover`; the new tests are in
`test/test_polynomial_dag_point_evaluation_core.py`.
