# Post-Stage 6 algebraic slice: scalar rational midpoint bisection

This document records one narrow algebraic slice added after the frozen Stage 6
rational boundary. It is not a new formal stage: the manifest remains at
`"stage": "stage6"`. The freeze tag, toolchain pin, manifest status and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `kernel.rational_midpoint_bisection_identity.v1`
- Lean theorem: `rational_midpoint_bisection_identity`
- Proof file: `kernel/RationalMidpointBisection.lean`
- Python checker: `ip.check_rational_midpoint_bisection_proof`
- Public spec: `ip.rational_midpoint_bisection_spec_facts`

For rational endpoints `lower ≤ upper`, the scalar rational midpoint is
`mid = (lower + upper) / 2`. The theorem proves `lower ≤ mid ≤ upper`,
`mid - lower = (upper - lower) / 2`, `upper - mid = (upper - lower) / 2` and
`(mid - lower) + (upper - mid) = upper - lower`. The proof uses `linarith` for
the inequalities and `ring` for the equalities. The Python checker recomputes
the midpoint, both distances, their sum and every contract flag.

## Boundary

The core is scalar-ℚ only. It proves no theorem about:

- binary64 or floating-point `.mid`, IEEE-754 rounding or compiled conformance;
- interval midpoints or endpoint operations on Kaucher intervals;
- solution-set enclosure or global range optimality;
- optimal or sharp enclosures;
- point-value or polynomial DAG evaluation enclosure;
- interval division or general division support (only exact halving by 2 in ℚ is
  used), integer powers or transcendental functions.

Unordered endpoints are rejected. The Python checker validates the supplied
endpoints and does not trust declared derived values or contract flags.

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
the new tests are in `test/test_rational_midpoint_bisection_core.py`.
