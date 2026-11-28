# Post-Stage 6 algebraic slice: interval inclusion order laws

This document records one narrow algebraic slice added after the frozen Stage 6
rational boundary. It is not a new formal stage: the manifest remains at
`"stage": "stage6"`. The freeze tag, toolchain pin, manifest status and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `kernel.interval_inclusion_order_laws.v1`
- Lean theorem: `interval_inclusion_order_laws`
- Proof file: `kernel/InclusionOrderLaws.lean`
- Python checker: `ip.check_interval_inclusion_order_laws_proof`
- Public spec: `ip.interval_inclusion_order_laws_spec_facts`

The theorem is machine-checked for all rational endpoint pairs, proper or
improper. Kaucher inclusion is reflexive and transitive, antisymmetric, and its
order is reversed by both Kaucher duality and Kaucher opposite. The proof unfolds
the endpoint order and uses `le_trans`, `le_antisymm` and `neg_le_neg_iff`. The
Python checker recomputes all seven inclusion relations for concrete endpoints
and verifies the five law facts.

## Boundary

The core proves no theorem about:

- solution-set enclosure or global range optimality;
- optimal or sharp enclosures;
- point-value or polynomial DAG evaluation enclosure;
- division, integer powers or transcendental functions;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

The order laws hold for improper endpoint pairs as well as proper ones. The
Python checker does not trust declared intervals, inclusion booleans or contract
flags.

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
the new tests are in `test/test_interval_inclusion_order_laws_core.py`.
