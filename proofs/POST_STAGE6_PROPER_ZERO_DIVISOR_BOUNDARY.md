# Post-Stage 6 algebraic core: proper zero-divisor boundary

This document records the first WP-2 slice of the LEVEL3 plan. It provides a
finite rational boundary for division whose denominator projection contains
zero, restricted to proper operands with non-ILL decorations. It is not a new
formal stage: the manifest remains `"stage": "stage6"` with
`"status": "declared"`. The freeze tag, toolchain pin and Oracle non-claims are
unchanged. The WP-1 `decDivOptional` slice and its theorem are not modified.

## Claim and theorem

- Bound claim: `kernel.proper_zero_divisor_boundary.v1`
- Lean theorem: `proper_zero_divisor_boundary_laws`
- Proof file: `kernel/ProperZeroDivisorBoundary.lean`
- Python checker: `ip.check_proper_zero_divisor_boundary_proof`
- Public spec: `ip.proper_zero_divisor_boundary_spec_facts`

The theorem proves three laws for proper finite rational operands whose
decorations are not `ILL`:

1. if both projections contain zero, the result is `NaI`;
2. if the numerator projection avoids zero and the denominator is exactly
   `[0, 0]`, the result is `NaI`;
3. if the numerator projection avoids zero and the denominator is a
   nondegenerate zero-containing proper interval, the result is the explicit
   model-level `none`.

`none` is an `Option.none`, not an interval value: it is neither `empty` nor an
endpoint pair, and it asserts no algebraic result for `0/0`. The zero-free
denominator branch uses the same `krDiv` + `decorationMin` formula as WP-1, but
that branch is **not** proved by this theorem: the existing
`dec_div_zero_free_law` applies to `decDivOptional`, not to the new
`decDivProperZeroBoundary`. This slice claims only the three laws above.

The Python checker encodes `none` with the strict sentinel `{"kind": "none"}`
and rejects malformed states, non-finite or improper operands, wrong branch
results, false or missing contract flags, stale hashes and foreign claims.

## Boundary

This is a narrow boundary core for proper zero divisors only. It proves
nothing about:

- full division support, algebraic division by `[0, 0]` or unbounded results;
- improper zero divisors or a full Kaucher zero-divisor classification;
- decorated Python exception flags or infinity/NaN execution;
- IEEE-754 rounding, Cython, libm, fenv, binary64 or compiled conformance;
- integer powers, transcendental operations or Stage 3/4/5 claims;
- polynomial DAG evaluation, solution-set or sharp-enclosure claims.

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
the new tests are in `test/test_proper_zero_divisor_boundary_core.py`.
