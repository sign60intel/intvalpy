# Post-Stage 6 algebraic core: improper crossing zero-divisor witness

This document records one narrow Stage 2 slice of the LEVEL3 plan. It adds a
new machine-checked theorem inside the frozen rational boundary. It is not a new
formal stage: the manifest remains `"stage": "stage6"` with
`"status": "declared"`. The freeze tag, toolchain pin and Oracle non-claims are
unchanged.

## Claim and theorem

- Bound claim: `kernel.improper_crossing_zero_divisor.v1`
- Lean theorem: `improper_crossing_zero_divisor`
- Proof file: `kernel/ImproperZeroDivisors.lean`
- Python checker: `ip.check_improper_crossing_zero_divisor_proof`
- Public spec: `ip.improper_crossing_zero_divisor_spec_facts`

For finite rational endpoint pairs, if one factor is a crossing improper
interval (`0 < lower ∧ upper < 0`) and the other is a crossing proper interval
(`lower < 0 ∧ 0 < upper`), in either order, then their exact Kaucher product is
`[0, 0]` while both factors are nonzero. The Lean proof reduces the exact
positive/negative endpoint formula in both orientations.

The Python checker recomputes both crossing orientations, both nonzero factors
and the exact rational Kaucher product. It accepts either orientation and
rejects touching-zero factors, two proper crossing factors, two improper
crossing factors, false flags, malformed endpoints, non-dictionary inputs,
stale hashes and foreign claims.

## Boundary

This is one explicit improper zero-divisor witness class, not a full
classification. The promotion proves nothing about:

- a full classification of all improper zero-divisor cases;
- division, integer powers or transcendental functions;
- polynomial DAG evaluation or point-value enclosure;
- solution-set enclosure or global range optimality;
- optimal or sharp enclosures;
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
the new tests are in `test/test_improper_crossing_zero_divisor_core.py`.
