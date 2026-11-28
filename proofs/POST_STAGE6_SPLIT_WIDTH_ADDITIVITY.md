# Post-Stage 6 algebraic slice: split width additivity

This document records one narrow algebraic slice added after the frozen Stage 6
rational boundary. It is not a new formal stage: the manifest remains at
`"stage": "stage6"`. The freeze tag, toolchain pin, manifest status and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `solver.core.split_width_additivity.v1`
- Lean theorem: `split_width_additivity`
- Proof file: `kernel/SplitWidthAdditivity.lean`
- Python checker: `ip.check_split_width_additivity_proof`
- Public spec: `ip.split_width_additivity_spec_facts`

The theorem is machine-checked for a proper finite rational box split at one
coordinate between its endpoints. At the selected coordinate, the endpoint
width of the lower half plus the endpoint width of the upper half equals the
endpoint width of the parent. The proof reduces both split endpoints by
`simp [splitBox]`, which closes the resulting rational identity.
The Python checker recomputes both split boxes, all three widths and their
equality from proof inputs.

## Boundary

The core proves no theorem about:

- solution-set width or solution-set enclosure;
- optimal or sharp widths;
- convergence rates;
- point-value enclosure;
- polynomial DAG evaluation enclosure;
- division, integer powers or transcendental functions;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

The split coordinate must be in range and the cut must lie between the selected
coordinate endpoints. Endpoint cuts are allowed and produce one zero-width
half. The Python checker does not trust declared split boxes, widths, cut,
coordinate or flags.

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
`test/test_split_width_additivity_core.py`.
