# Post-Stage 6 algebraic slice: interval lattice distributivity

This document records one narrow algebraic slice added after the frozen Stage 6
rational boundary. It is not a new formal stage: the manifest remains at
`"stage": "stage6"`. The freeze tag, toolchain pin, manifest status and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `kernel.interval_lattice_distributivity.v1`
- Lean theorem: `interval_lattice_distributivity`
- Proof file: `kernel/LatticeDistributivity.lean`
- Python checker: `ip.check_interval_lattice_distributivity_proof`
- Public spec: `ip.interval_lattice_distributivity_spec_facts`

The theorem is machine-checked for all rational endpoint pairs, proper or
improper. Kaucher meet distributes over join and join distributes over meet:
`a ⊓ (b ⊔ c) = (a ⊓ b) ⊔ (a ⊓ c)` and
`a ⊔ (b ⊓ c) = (a ⊔ b) ⊓ (a ⊔ c)` under endpointwise `max/min` and `min/max`.
The proof unfolds both endpoint operations and applies `max_min_distrib_left`
and `min_max_distrib_left`. The Python checker recomputes both distributivity
identities for concrete endpoints and compares them with declared endpoint
values.

## Boundary

The core proves no theorem about:

- solution-set enclosure or global range optimality;
- optimal or sharp enclosures;
- point-value or polynomial DAG evaluation enclosure;
- division, integer powers or transcendental functions;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

The distributivity laws hold for improper endpoint pairs as well as proper ones.
The Python checker does not trust declared intervals, distributivity endpoints
or contract flags.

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
the new tests are in `test/test_interval_lattice_distributivity_core.py`.
