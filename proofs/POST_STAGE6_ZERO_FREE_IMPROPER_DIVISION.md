# Post-Stage 6 algebraic core: zero-free improper-denominator division

This document records one narrow Stage 2 slice of the LEVEL3 plan. It proves
inclusion-isotone Kaucher division when the numerator is a nonnegative proper
rational interval and the denominator is a zero-free reversed-order interval
with strictly positive endpoints. It is not a new formal stage: the manifest
remains `"stage": "stage6"` with `"status": "declared"`. The freeze tag,
toolchain pin and Oracle non-claims are unchanged.

## Claim and theorem

- Bound claim: `kernel.zero_free_improper_division.v1`
- Lean theorem: `included_krDiv_zero_free_improper`
- Proof file: `kernel/ZeroFreeImproperDivision.lean`
- Python checker: `ip.check_zero_free_improper_division_proof`
- Public spec: `ip.zero_free_improper_division_spec_facts`

The theorem takes inner and outer numerators `[lower, upper]` with
`0 ≤ lower ≤ upper` and inner and outer denominators `[lower, upper]` with
`upper < lower` and `0 < upper`. Given the endpointwise inclusions of both
numerators and denominators, it proves the endpointwise inclusion of
`krDiv inner_left inner_right` in `krDiv outer_left outer_right`. The proof
recomputes reciprocal endpoints and the exact rational Kaucher product; the
checker verifies both reciprocals, both division results and the inclusion.

The Python checker rejects wrong reciprocals, wrong division endpoints,
zero-containing or negative improper denominators, proper or negative
numerators, broken inclusions, false or missing contract flags, malformed
endpoints, non-dictionary inputs, stale hashes and foreign claims.

## Boundary

This is a bounded inclusion core for zero-free positive improper denominators
and nonnegative proper numerators only. It proves nothing about:

- full division support or division by zero;
- zero-containing denominators, negative improper denominators or improper
  numerators;
- integer powers or other algebraic operations;
- polynomial DAG evaluation or point-value enclosure;
- solution-set, optimal or sharp enclosure;
- IEEE-754 rounding, Cython, libm, fenv, binary64 or compiled conformance.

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
the new tests are in `test/test_zero_free_improper_division_core.py`.
