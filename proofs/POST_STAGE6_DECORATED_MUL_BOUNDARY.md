# Post-Stage 6 algebraic core: decorated multiplication boundary policy

This document records one narrow Stage 2 slice of the LEVEL3 plan. It extends the
finite rational proof model with explicit empty and NaI states and with the
five IEEE-style decorations used by the Python trusted base. It is not a new
formal stage: the manifest remains `"stage": "stage6"` with `"status": "declared"`.
The freeze tag, toolchain pin and Oracle non-claims are unchanged.

## Claim and theorem

- Bound claim: `kernel.decorated_mul_boundary_policy.v1`
- Lean theorem: `decorated_mul_boundary_policy`
- Proof file: `kernel/DecoratedMulBoundary.lean`
- Python checker: `ip.check_decorated_mul_boundary_policy_proof`
- Public spec: `ip.decorated_mul_boundary_policy_spec_facts`

The Lean model adds `Decoration` with the order `ILL < TRV < DEF < DAC < COM`,
`decorationMin`, and `DecoratedInterval` with a finite endpoint pair plus
decoration, or explicit `empty` and `nai` states. The multiplication policy is:

1. an `ILL` decoration or a NaI operand produces NaI;
2. otherwise an empty operand produces empty;
3. otherwise the result is the exact rational `krMul` with the minimum of the
   two input decorations.

The theorem states these laws together, including both operand orders and the
finite finite case. The Python checker decodes all three state kinds, rejects
non-canonical empty/NaI decorations, and recomputes every flag and the exact
result. It accepts all boundary cases and rejects false or missing contract
flags, malformed states, wrong results, non-dictionary inputs, stale hashes and
foreign claims.

## Boundary

This is a multiplication-only finite rational boundary policy. The promotion
proves nothing about:

- other decorated operations, such as addition, division or powers;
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
the new tests are in `test/test_decorated_mul_boundary_core.py`.
