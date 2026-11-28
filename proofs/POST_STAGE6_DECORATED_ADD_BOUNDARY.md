# Post-Stage 6 algebraic core: decorated addition boundary policy

This document records one narrow Stage 2 slice of the LEVEL3 plan. It applies the
shared finite rational empty/NaI/decoration model to the Kaucher sum. It is not a
new formal stage: the manifest remains `"stage": "stage6"` with
`"status": "declared"`. The freeze tag, toolchain pin and Oracle non-claims are
unchanged.

## Claim and theorem

- Bound claim: `kernel.decorated_add_boundary_policy.v1`
- Lean theorem: `decorated_add_boundary_policy`
- Proof file: `kernel/DecoratedAddBoundary.lean`
- Python checker: `ip.check_decorated_add_boundary_policy_proof`
- Public spec: `ip.decorated_add_boundary_policy_spec_facts`

The state model and decoration minimum rule are imported from the multiplication
boundary slice. The addition policy is:

1. an `ILL` decoration or a NaI operand produces NaI;
2. otherwise an empty operand produces empty;
3. otherwise the result is the exact rational `add` with the minimum of the two
   input decorations.

The theorem states these laws for both operand orders and the finite-finite
case. The Python checker decodes all three state kinds, rejects non-canonical
empty/NaI decorations, and recomputes every flag and the exact sum. It rejects
false or missing contract flags, malformed states, wrong results, non-dictionary
inputs, stale hashes and foreign claims.

## Boundary

This is an addition-only finite rational boundary policy. It proves nothing
about:

- other decorated operations, such as multiplication, division or powers;
- IEEE 1788 exception flags or thread-local flag execution;
- floating-point NaN and infinity representations;
- a full decorated kernel for all operations;
- solution-set or optimal-enclosure claims;
- Cython, libm, fenv, binary64 or compiled conformance.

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
the new tests are in `test/test_decorated_add_boundary_core.py`.
