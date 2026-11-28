# Post-Stage 6 algebraic slice: rational interval subdistributivity

This document records one narrow algebraic slice added after the frozen Stage 6
rational boundary. It is not a new formal stage: the manifest remains at
`"stage": "stage6"`. The freeze tag, toolchain pin, manifest status and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `kernel.interval_subdistributivity_proper.v1`
- Lean theorem: `irMul_add_subdistributive`
- Proof file: `kernel/IntervalSubdistributivity.lean`
- Python checker: `ip.check_interval_subdistributivity_proof`
- Public spec: `ip.interval_subdistributivity_spec_facts`

The theorem is machine-checked over proper finite rational endpoint pairs. It
proves the inclusion

`left * (right_left + right_right) ⊆ left * right_left + left * right_right`

for the classical interval product and endpointwise addition. The endpoint proof
uses only the minima and maxima of the four corner products. It establishes
inclusion, not equality distributivity.

## Boundary

The core proves no theorem about:

- equality distributivity;
- improper or Kaucher dual intervals;
- division or integer powers;
- transcendental functions;
- mean-value identities or solution-set inclusion;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

The Python checker recomputes the right-hand sum, both products, their
endpointwise sum and the enclosure relation from proof inputs. It does not
trust declared endpoint values or flags.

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
`test/test_interval_subdistributivity_core.py`.
