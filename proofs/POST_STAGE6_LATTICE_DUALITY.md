# Post-Stage 6 algebraic slice: interval lattice duality

This document records one narrow algebraic slice added after the frozen Stage 6
rational boundary. It is not a new formal stage: the manifest remains at
`"stage": "stage6"`. The freeze tag, toolchain pin, manifest status and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `kernel.interval_lattice_duality.v1`
- Lean theorem: `interval_lattice_duality`
- Proof file: `kernel/LatticeDuality.lean`
- Python checker: `ip.check_interval_lattice_duality_proof`
- Public spec: `ip.interval_lattice_duality_spec_facts`

The theorem is machine-checked for all rational endpoint pairs, proper or
improper. Kaucher dual and opposite satisfy the De Morgan laws over endpointwise
meet and join, and both are involutions:
`dual(a ⊓ b) = dual a ⊔ dual b`, `dual(a ⊔ b) = dual a ⊓ dual b`,
`opp(a ⊓ b) = opp a ⊔ opp b`, `opp(a ⊔ b) = opp a ⊓ opp b`,
`dual(dual a) = a` and `opp(opp a) = a`. The proof unfolds meet, join, dual and
opp, with local lemmas for negation of min/max. The Python checker recomputes
all six identities for concrete endpoints and compares them with declared
endpoint values.

## Boundary

The core proves no theorem about:

- solution-set enclosure or global range optimality;
- optimal or sharp enclosures;
- point-value or polynomial DAG evaluation enclosure;
- division, integer powers or transcendental functions;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

The duality laws hold for improper endpoint pairs as well as proper ones. The
Python checker does not trust declared endpoints, duality endpoints or contract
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
the new tests are in `test/test_interval_lattice_duality_core.py`.
