# Formal kernel proof slice

This directory hosts the Level 3 formalization for `intvalpy`.

Current stage: **partial Stage 2 slice, declared**. The machine-checked finite
rational slice now covers KR multiplication, inclusion monotonicity,
duality/identity laws and the absence of zero divisors among proper intervals.
The full ADR Stage 2 exit criteria — complete `+,-,*,/`, `inv`, lattice laws and
the formal Python link — are not yet machine-checked. The manifest status is
`declared`; it does not claim that the compiled kernel, IEEE-754 evaluation,
Cython extension or transcendental functions are verified.

Pinned toolchain:

```text
Lean 4.36.0, release commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9
mathlib revision 6c9a0a07bbbce9b0205b16c83a17b8458f4bcdf9
```

Commands:

```bash
cd proofs
lake build IntvalpyKernel
python manage_theorem_manifest.py --generate
python manage_theorem_manifest.py --check
```

`theorem_registry.json` declares the Stage 1 and Stage 2 theorems.
`theorem_manifest.json` is generated from the registry plus toolchain and
proof-file digests. Do not edit the manifest manually.

The proof CI job checks this manifest, installs the pinned Lean toolchain and
compiles `IntvalpyKernel` before running the Python proof suite. It also runs
the manifest contract tests alongside the trusted-base tests, so tampering with
a proof file or a toolchain pin is caught on the runners.

`kernel/Stage1Scope.lean` remains a compile-only scope note; it is not a
declared theorem.
