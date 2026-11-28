# Stage 6 review handoff: frozen rational boundary

**Purpose:** hand off the current Stage 6 rational core boundary to an external
reviewer. This document is a review entry point, not a new claim, theorem,
manifest status, or conformance statement.

**Freeze tag (local only):** `stage6-rational-boundary-freeze`, pointing to commit
`4b6293e17b9005c225f89e5e79f1535b8a6f8f0d`. No push is performed. The post-freeze
review-closure commit below does not rewrite this tag.

## 1. Review target

The frozen artifact is the repository tree at the freeze tag. The authoritative
files for the machine-checkable core boundary are:

- `proofs/theorem_manifest.json`
  - SHA-256: `37d819d12e4d2f2fb67787070fabc3e550be551da6e37bd9d375caf4d7b8c684`
  - `stage = "stage6"`, `status = "declared"`
  - 22 theorem records, 17 unique `bound_claim` values, 24 proof-file hashes
- `proofs/theorem_registry.json` — formal statements and theorem-to-proof binding
- `proofs/toolchain.json` — Lean `4.36.0`, release commit
  `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`, mathlib revision
  `6c9a0a07bbbce9b0205b16c83a17b8458f4bcdf9`
- `proofs/STAGE6_RATIONAL_BOUNDARY.md`
  - SHA-256: `a8f3addfdd2c7ec470ae52b0f8dab5ca72d99a6801dca2b01d3e316ef1f11445`
  - compact inventory and common non-claims boundary; this hash is for the
    post-freeze closure tree, while the frozen value remains in the tag
- `doc/src/proof_specs.rst` — regenerated public spec document

The bridge-case claim `kernel.bridge_case_rational_enclosure.v1` remains a single
claim with two Lean theorems: `bridge_case_rational_enclosure_core` and
`bridge_case_rational_enclosure_batch_core`. The second theorem name is inside this
existing claim and is not a new claim ID.

## 2. Checks recorded for the frozen tree

All checks below were run on the tree immediately before this handoff commit;
the handoff commit adds documentation only.

- `lake build IntvalpyKernel`: `Build completed successfully (18328 jobs)`.
- `python -m unittest discover ... -p '*.py'`: `Ran 2025 tests`, `OK`.
- `proofs/manage_theorem_manifest.py --check`: manifest is current.
- `doc/generate_proof_specs.py --check`: generated document is current.
- Manifest/toolchain consistency: 22 theorem records, 17 unique bound claims,
  24 proof-file hashes, declared status, unchanged toolchain pin.
- `git diff --check`: clean.

Reproduction commands used in this environment:

```sh
cd /home/serg/WORK/intvalpy/proofs
PATH=/tmp/opencode/elan/bin:$PATH lake build IntvalpyKernel

cd /tmp/opencode
INTVALPY_STAGE5_REFERENCE_LIBRARY=/tmp/opencode/stage5a_extract/libstage5_reference.so \
  /tmp/opencode/intvalpy-venv/bin/python -m unittest discover \
  -s /home/serg/WORK/intvalpy/test -t /home/serg/WORK/intvalpy/test -p '*.py'

/tmp/opencode/intvalpy-venv/bin/python \
  /home/serg/WORK/intvalpy/proofs/manage_theorem_manifest.py --check
/tmp/opencode/intvalpy-venv/bin/python \
  /home/serg/WORK/intvalpy/doc/generate_proof_specs.py --check
```

## 3. Reviewer checklist

1. Confirm every theorem record has a bound claim registered in
   `ip.trusted_base_checkers()`, and that no theorem or bound-claim ID contains
   `verified`.
2. Confirm the manifest proof-file hashes match the checked-out Lean files and
   that the registry formal statements match the registered theorem names.
3. Confirm the generated spec document is reproducible from the spec generator.
4. Confirm all core statements stay inside finite rational inputs and explicit
   rational bounds, or integer data; real-valued transfer theorems make no
   compiled floating-point conformance claim.
5. Confirm the bridge-case batch checker recomputes endpoint inclusion directly
   from rational endpoints and does not inherit source `conforms`,
   `all_cases_conform`, build hashes, or `is_certified`.
6. Confirm no new claim ID, toolchain pin, trusted-base status, or
   `ORACLE_NON_CLAIMS` expansion was introduced by the freeze.

## 4. Boundary note

This handoff covers only algebraic/relational cores over finite rational inputs
and explicit rational bounds, real-valued transfer theorems with rational bounds,
and the optional integer reference/extraction binding. It does not claim
verification of compiled binary64 arithmetic, IEEE-754 rounding, Cython glue,
fenv, libm, compiler flags, extracted C, analytic Collatz–Wielandt/Krawczyk/
Oettli-converse theorems, quantifier semantics, or conformance of any compiled
artifact. Those remain external hypotheses or excluded claims.

## 5. Review closure

The static review produced `CLEAN` with two INFO findings. Both are resolved in this
post-freeze tree without changing the freeze tag, manifest status, claim IDs, toolchain
pin, trusted base, or `ORACLE_NON_CLAIMS`: the boundary summary and this handoff now
distinguish finite rational inputs/bounds from real-valued transfer values, and the
batch theorem is explicitly inside the existing bridge-case claim. The audit reports
remain historical artifacts; they were not rewritten.
