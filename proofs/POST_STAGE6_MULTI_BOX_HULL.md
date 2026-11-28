# Post-Stage 6 algebraic slice: polynomial DAG family-hull enclosure

This document records one narrow algebraic slice added after the frozen Stage 6
rational boundary. It is not a new formal stage: the manifest remains at
`"stage": "stage6"`. The freeze tag, toolchain pin, manifest status and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `expression.polynomial_dag_family_hull_enclosure.v1`
- Lean theorem: `rational_polynomial_dag_family_hull_enclosure`
- Proof file: `kernel/MultiBoxHullEnclosure.lean`
- Python checker: `ip.check_multi_box_hull_enclosure_proof`
- Public spec: `ip.multi_box_hull_enclosure_spec_facts`

The theorem is machine-checked over a nonempty finite family of proper rational
boxes and a finite polynomial DAG with proper rational constants. If a rational
point lies in one family box, then evaluating the DAG at that point is included
in the DAG evaluation on the componentwise hull of the family. The proof applies
DAG inclusion isotonicity first from the point box to the selected member and
then from that member to the family hull.

## Boundary

The core proves no theorem about:

- solution-set enclosure or solution-set width;
- optimal or sharp enclosures;
- global range optimality;
- division or integer powers;
- transcendental functions;
- mean-value identities;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

The Python checker recomputes the family hull, the point/member/hull DAG
evaluations and both inclusions from proof inputs. It does not trust declared
values or flags and invokes no compiled arithmetic. Zero-dimensional boxes are
accepted for DAGs without variables; variable DAGs require a nonempty box.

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
`test/test_multi_box_hull_enclosure_core.py`.
