# Post-Stage 6 algebraic slice: split tree hull equality

This document records one narrow algebraic slice added after the frozen Stage 6
rational boundary. It is not a new formal stage: the manifest remains at
`"stage": "stage6"`. The freeze tag, toolchain pin, manifest status and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `solver.core.split_tree_hull_equality.v1`
- Lean theorem: `split_tree_hull_equality`
- Proof file: `kernel/SplitTreeHullEquality.lean`
- Python checker: `ip.check_split_tree_hull_equality_proof`
- Public spec: `ip.split_tree_hull_equality_spec_facts`

The theorem is machine-checked for a proper finite rational box and a finite
binary split tree valid at every node. Each node splits its expected parent box
between the endpoints of one coordinate and validates its children against the
two split halves. The componentwise hull of all leaves is exactly the root box.
The proof inducts over the tree and applies the one-step `split_hull_equality`
core at every node. The Python checker recursively validates the tree, recomputes
the leaf hull from the declared inputs and compares it with the root box.

## Boundary

The core proves no theorem about:

- solution-set enclosure or solution-set width;
- optimal or sharp widths and convergence rates;
- point-value enclosure;
- polynomial DAG evaluation enclosure;
- global range optimality;
- division, integer powers or transcendental functions;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

Zero-dimensional roots and endpoint cuts are accepted: a leaf tree is valid for
any root box, and an endpoint cut produces one degenerate half. The Python
checker does not trust declared leaf boxes, cuts, coordinates, tree hulls or
contract flags.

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
the new tests are in `test/test_split_tree_hull_equality_core.py`.
