# Formal kernel proof slice

This directory hosts the Level 3 formalization for `intvalpy`.

Current stage: **Stage 3 formal spec slice, declared**. The machine-checked
finite rational slice covers Stage 2 exact operations plus a bounded directed
rounding model (`roundDown`, `roundUp`, saturation), outward endpoints for
`add`, `sub`, `krMul`, `irMul`, `krDiv` and `irDiv`, and an explicit rounding
context restoration model. The formal link to the Python checker is the manifest
`bound_claim` mapping, tested against `ip.trusted_base_checkers()`. The manifest
status remains `declared`; it does not claim full binary64 conformance, compiled
fenv behavior, compiled IEEE-754 evaluation, Cython conformance or verified
kernel implementation.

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

`theorem_registry.json` declares the Stage 1, Stage 2 and Stage 3 theorems.
`theorem_manifest.json` is generated from the registry plus toolchain and
proof-file digests. Do not edit the manifest manually.

The proof CI job checks this manifest, installs the pinned Lean toolchain and
compiles `IntvalpyKernel` before running the Python proof suite. It also runs
the manifest contract tests alongside the trusted-base tests, so tampering with
a proof file or a toolchain pin is caught on the runners.

`kernel/Stage1Scope.lean` remains a compile-only scope note; it is not a
declared theorem.
