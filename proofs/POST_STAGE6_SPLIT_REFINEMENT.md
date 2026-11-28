# Post-Stage 6 algebraic slice: polynomial DAG split refinement enclosure

This document records one narrow algebraic slice added after the frozen Stage 6
rational boundary. It is not a new formal stage: the manifest remains at
`"stage": "stage6"`. The freeze tag, toolchain pin, manifest status and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `expression.polynomial_dag_split_refinement_enclosure.v1`
- Lean theorem: `split_refinement_polynomial_dag_enclosure`
- Proof file: `kernel/SplitRefinementEnclosure.lean`
- Python checker: `ip.check_split_refinement_enclosure_proof`
- Public spec: `ip.split_refinement_enclosure_spec_facts`

The theorem is machine-checked over a finite polynomial DAG with proper finite
rational constants and a proper parent box. If a rational point lies in the
parent box, then the DAG value at that point is included in the interval hull
of the two DAG evaluations obtained by splitting one parent coordinate at a cut
inside that coordinate. The proof uses DAG inclusion isotonicity, splitting
membership and endpointwise hull inclusion.

## Boundary

The core proves no theorem about:

- solution-set enclosure or solution-set width;
- optimal or sharp enclosures;
- division or integer powers;
- transcendental functions;
- mean-value identities;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

The Python checker recomputes the split boxes, all three DAG evaluations and the
interval hull from proof inputs. It does not trust declared values or flags and
invokes no compiled arithmetic.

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
`test/test_polynomial_dag_split_refinement_core.py`.
