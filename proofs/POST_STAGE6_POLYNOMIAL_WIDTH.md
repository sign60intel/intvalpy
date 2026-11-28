# Post-Stage 6 algebraic slice: polynomial DAG width monotonicity

This document records one narrow algebraic slice added after the frozen Stage 6
rational boundary. It is not a new formal stage: the manifest remains at
`"stage": "stage6"`. The freeze tag, toolchain pin, manifest status and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `expression.polynomial_dag_width_monotonicity.v1`
- Lean theorem: `rational_polynomial_dag_width_monotonicity`
- Proof file: `kernel/PolynomialDagWidthMonotonicity.lean`
- Python checker: `ip.check_polynomial_dag_width_proof`
- Public spec: `ip.polynomial_dag_width_spec_facts`

The theorem is machine-checked over a finite polynomial DAG with proper finite
rational constants and proper input boxes. If the inner box is included in the
outer box, the endpoint width of the inner evaluation is not greater than the
endpoint width of the outer evaluation. The proof uses DAG inclusion
isotonicity and the endpoint definition `width = upper - lower`.

## Boundary

The core proves no theorem about:

- solution-set enclosure or solution-set width;
- optimal or sharp enclosures;
- division or integer powers;
- transcendental functions;
- mean-value identities;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

The Python checker recomputes both DAG evaluations, their endpoint widths and
the monotonicity comparison from proof inputs. It does not trust declared values
or flags and invokes no compiled arithmetic.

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
`test/test_polynomial_dag_width_core.py`.
