# Post-Stage 6 algebraic slice: two-member family hull join

This document records one narrow algebraic slice added after the frozen Stage 6
rational boundary. It is not a new formal stage: the manifest remains at
`"stage": "stage6"`. The freeze tag, toolchain pin, manifest status and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `kernel.family_hull_join_of_two.v1`
- Lean theorem: `family_hull_join_of_two`
- Proof file: `kernel/FamilyHullJoinOfTwo.lean`
- Python checker: `ip.check_family_hull_join_of_two_proof`
- Public spec: `ip.family_hull_join_of_two_spec_facts`

The theorem is machine-checked for a two-member finite family of rational
boxes. Its componentwise hull equals the endpointwise join of the two boxes.
The proof compares endpointwise minima and maxima over `Fin 2` with the
corresponding `min` and `max` of the two member endpoints. The Python checker
recomputes both member boxes, the two-member hull and the endpointwise join
from proof inputs.

## Boundary

The core proves no theorem about:

- solution-set enclosure or solution-set width;
- optimal or sharp enclosures;
- point-value enclosure;
- polynomial DAG evaluation enclosure;
- global range optimality;
- division, integer powers or transcendental functions;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

The theorem does not require proper boxes: it is an endpoint identity valid for
all rational endpoint pairs. The Python checker does not trust declared member
boxes, declared hull or join boxes, or declared contract flags.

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
`test/test_family_hull_join_of_two_core.py`.
