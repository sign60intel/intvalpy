# Post-Stage 6 algebraic core: zero-free product nonzero

This document records one narrow Stage 2 slice of the LEVEL3 plan. It adds a new
machine-checked complementary zero-divisor theorem inside the frozen rational
boundary. It is not a new formal stage: the manifest remains `"stage": "stage6"`
with `"status": "declared"`. The freeze tag, toolchain pin and Oracle non-claims
are unchanged.

## Claim and theorem

- Bound claim: `kernel.zero_free_product_nonzero.v1`
- Lean theorem: `zero_free_product_nonzero`
- Proof file: `kernel/ZeroFreeProductNonzero.lean`
- Python checker: `ip.check_zero_free_product_nonzero_proof`
- Public spec: `ip.zero_free_product_nonzero_spec_facts`

For all rational endpoint pairs `left` and `right`, if both endpoints of each
factor are strictly on the same side of zero (`avoidsZero`), then their exact
Kaucher product is not the exact zero interval `[0, 0]`. Properness is not
required: positive and negative improper endpoint orders are covered. The Lean
proof unfolds `avoidsZero`, splits the four sign cases and contradicts the
recomputed lower endpoint in each case.

The Python checker recomputes both zero-free predicates and the exact rational
Kaucher product. It accepts proper and improper zero-free endpoint orders and
rejects touching-zero factors, crossing-zero factors, wrong declared products,
false contract flags, missing contract fields, malformed endpoints,
non-dictionary inputs, stale hashes and foreign claims.

## Boundary

This slice complements the explicit zero-divisor witnesses but does not give a
full classification of zero divisors. In particular, the promotion proves
nothing about:

- a full classification of all zero-divisor cases;
- improper touching-zero witnesses;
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
the new tests are in `test/test_zero_free_product_nonzero_core.py`.
