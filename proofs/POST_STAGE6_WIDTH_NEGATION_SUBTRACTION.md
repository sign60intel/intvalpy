# Post-Stage 6 algebraic slice: width under negation and subtraction

This document records one narrow algebraic slice added after the frozen Stage 6
rational boundary. It is not a new formal stage: the manifest remains at
`"stage": "stage6"`. The freeze tag, toolchain pin, manifest status and Oracle
non-claims are unchanged.

## Claim and theorem

- Bound claim: `kernel.interval_width_negation_subtraction.v1`
- Lean theorem: `interval_width_negation_subtraction`
- Proof file: `kernel/IntervalWidthNegationSubtraction.lean`
- Python checker: `ip.check_interval_width_negation_subtraction_proof`
- Public spec: `ip.interval_width_negation_subtraction_spec_facts`

The theorem is machine-checked for all rational endpoint pairs, proper or
improper. Endpoint width is `upper - lower`; Kaucher negation swaps and negates
the endpoints, and Kaucher subtraction subtracts the opposite endpoint order.
The identities are `width(neg a) = width a` and
`width(sub a b) = width a + width b`. The proof unfolds `width`, `neg` and
`sub` and closes both goals by ring normalization. The Python checker recomputes
both operations, all four widths and both identities.

## Boundary

The core proves no theorem about:

- solution-set widths or inclusion;
- optimal or sharp enclosures;
- point-value or polynomial DAG evaluation enclosure;
- division, integer powers or transcendental functions;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

Both proper and improper endpoint pairs are accepted. The Python checker
validates the supplied endpoints and does not trust declared derived endpoints,
widths or contract flags.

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
the new tests are in `test/test_interval_width_negation_subtraction_core.py`.
