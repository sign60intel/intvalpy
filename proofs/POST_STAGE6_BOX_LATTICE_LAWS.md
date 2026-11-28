# Post-Stage 6 algebraic slice: box lattice laws

This document records one narrow algebraic slice added after the frozen Stage 6
rational boundary. It is not a new formal stage: the manifest remains at
`"stage": "stage6"`. The freeze tag, toolchain pin, manifest status and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `kernel.box_lattice_laws.v1`
- Lean theorem: `box_lattice_laws`
- Proof file: `kernel/BoxLatticeLaws.lean`
- Python checker: `ip.check_box_lattice_laws_proof`
- Public spec: `ip.box_lattice_laws_spec_facts`

The theorem is machine-checked for finite boxes of rational endpoint pairs.
Endpointwise `meet` is below both operands and contains every common lower box
under Kaucher inclusion; endpointwise `join` is above both operands and is
contained in every common upper box. The proof uses the interval lattice laws
from `kernel/LatticeLaws.lean` plus `max_le`/`le_min` endpoint facts.

## Boundary

The core proves no theorem about:

- solution-set enclosure or solution-set width;
- optimal or sharp enclosures;
- global range optimality;
- division or integer powers;
- transcendental functions;
- mean-value identities;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

Properness of endpoint pairs is not required: the laws are endpoint identities
and order facts for arbitrary rational endpoint pairs. The Python checker
recomputes meet, join and all four inclusion relations from proof inputs and
does not trust declared boxes or flags. Zero-dimensional boxes are accepted.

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
`test/test_box_lattice_laws_core.py`.
