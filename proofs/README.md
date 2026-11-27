# Formal kernel proof skeleton

This directory starts Level 3 formalization for `intvalpy`.

Current stage: **skeleton only**. No Stage 1 theorem is claimed yet. The Lean
file defines the intended finite-interval scope and proves only a trivial
reflexivity lemma, so the toolchain and manifest plumbing are exercised without
pretending that KR multiplication or inclusion monotonicity are already
machine-checked.

Pinned toolchain:

```text
Lean 4.36.0, release commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9
mathlib revision 6c9a0a07bbbce9b0205b16c83a17b8458f4bcdf9
```

Commands:

```bash
cd proofs
lake env lean kernel/Stage1Scope.lean
python manage_theorem_manifest.py --generate
python manage_theorem_manifest.py --check
```

`theorem_registry.json` declares future theorems. `theorem_manifest.json` is
generated from the registry plus toolchain and proof-file digests. Do not edit
the manifest manually.

The proof CI job checks this manifest before running the Python proof suite.
It also runs the manifest contract tests alongside the trusted-base tests, so
tampering with a proof file or a toolchain pin is caught without requiring Lean
on the CI runners.

The next implementation step is to add the KR multiplication and inclusion
monotonicity theorems to `theorem_registry.json` and replace the skeleton lemma
with the real formal statements.
