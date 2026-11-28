# Post-Stage 6 algebraic core: zero-free rational division

This document records one narrow Stage 2 slice of the LEVEL3 plan. It adds a
new machine-checked theorem inside the frozen rational boundary. It is not a new
formal stage: the manifest remains `"stage": "stage6"` with
`"status": "declared"`. The freeze tag, toolchain pin and Oracle non-claims are
unchanged.

## Claim and theorem

- Bound claim: `kernel.rational_division_zero_free.v1`
- Lean theorem: `included_krDiv_zero_free`
- Proof file: `kernel/RationalDivisionZeroFree.lean`
- Python checker: `ip.check_rational_division_zero_free_proof`
- Public spec: `ip.rational_division_zero_free_spec_facts`

For proper finite rational endpoint pairs, if the inner left interval is
included in the outer left interval and both denominators are proper, strictly
separated from zero and ordered by inclusion, then `krDiv inner_left
inner_right` is included in `krDiv outer_left outer_right`. The proof combines
reciprocal properness, reciprocal inclusion isotonicity and the already proved
Kaucher multiplication isotonicity.

The Python checker recomputes both denominator reciprocals, both exact rational
divisions and both inclusions. Positive, negative and fractional zero-free
denominators are accepted. Denominators touching or crossing zero, improper
denominators, missing inclusions, false flags, malformed endpoints,
non-dictionary inputs, stale hashes and foreign claims are rejected.

## Boundary

The promotion proves nothing about:

- division by a zero-containing or improper denominator;
- polynomial DAG evaluation or point-value enclosure;
- solution-set enclosure or global range optimality;
- optimal or sharp enclosures;
- integer powers or transcendental functions;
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
the new tests are in `test/test_rational_division_zero_free_core.py`.
