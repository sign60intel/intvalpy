# Post-Stage 6 algebraic slice: split hull equality

This document records one narrow algebraic slice added after the frozen Stage 6
rational boundary. It is not a new formal stage: the manifest remains at
`"stage": "stage6"`. The freeze tag, toolchain pin, manifest status and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `solver.core.split_hull_equality.v1`
- Lean theorem: `split_hull_equality`
- Proof file: `kernel/SplitHullEquality.lean`
- Python checker: `ip.check_split_hull_equality_proof`
- Public spec: `ip.split_hull_equality_spec_facts`

The theorem is machine-checked for a proper finite rational box split at one
coordinate between its endpoints. The componentwise hull of the two resulting
subboxes is exactly the parent box. The proof uses the endpoint identities
`min lower cut = lower` and `max cut upper = upper` at the selected coordinate,
and `min`/`max` self-identities elsewhere. The Python checker recomputes the
split boxes and their hull from proof inputs and verifies their equality with
the declared parent box.

## Boundary

The core proves no theorem about:

- point-value enclosure;
- polynomial DAG evaluation enclosure;
- solution-set enclosure or solution-set width;
- optimal or sharp enclosures;
- convergence rates;
- division or integer powers;
- transcendental functions;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

The split coordinate must be in range and the cut must lie between the selected
coordinate endpoints. Endpoint cuts are allowed and produce one degenerate
half. The Python checker does not trust declared split boxes, hull boxes,
coordinate values, cut values or flags.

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
`test/test_split_hull_equality_core.py`.
