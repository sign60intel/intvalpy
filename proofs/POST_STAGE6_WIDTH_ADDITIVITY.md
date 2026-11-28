# Post-Stage 6 algebraic slice: interval width additivity

This document records one narrow algebraic slice added after the frozen Stage 6
rational boundary. It is not a new formal stage: the manifest remains at
`"stage": "stage6"`. The freeze tag, toolchain pin, manifest status and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `kernel.interval_width_additivity.v1`
- Lean theorem: `interval_width_additivity`
- Proof file: `kernel/IntervalWidthAdditivity.lean`
- Python checker: `ip.check_interval_width_additivity_proof`
- Public spec: `ip.interval_width_additivity_spec_facts`

The theorem is machine-checked over two proper rational endpoint pairs. Their
endpointwise sum is proper, and the endpoint width of the sum equals the sum of
the endpoint widths. The proof is an exact rational ring identity; it does not
need sign cases.

## Boundary

The core proves no theorem about:

- solution-set widths or solution-set enclosure;
- optimal or sharp enclosures;
- division or integer powers;
- transcendental functions;
- mean-value identities;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

The Python checker recomputes both input intervals, the endpointwise sum, all
three widths and the equality from proof inputs. It does not trust declared
values or flags. Non-proper input intervals are rejected.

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
`test/test_interval_width_additivity_core.py`.
