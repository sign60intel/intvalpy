# ADR: WP-5 D4 — extracted kernel with Python binding

Status: `ADR_ACCEPTED` (2026-11-29, independent fresh-context review with
P0/P1 = 0 and three non-blocking P2 wording clarifications applied below). It
records the user's explicit D4 choice made after the scoped P1-2/D4/D5/D6 review
(`proofs/P1_2_D4_D5_D6_SCOPED_REVIEW.md`). It is committed separately before
any Stage 5 conformance proof code is written. It follows
`GAP_LEVEL3_PLAN.md:242-262` and `LEVEL3_FORMAL_KERNEL_ADR.md:352-360`. It does
**not** declare C5 closed, GATE-3
passed, GATE-4 passed, Level 3 achieved, or any hypothesis removed.

## 1. Decision

Adopt **variant C — extracted kernel with Python binding** as the single D4 path
for WP-5. The executable artifact is the C emitted from the core-only Lean
module `proofs/kernel/Stage5Mirror.lean`, compiled into a shared library by
`proofs/build_stage5_reference.sh`, and loaded only through the existing ctypes
binding `intvalpy/kernel/stage5_reference.py` when a caller supplies or
discovers a built artifact. The formal link is the refinement layer in
`proofs/kernel/Stage5Reference.lean`, which relates the exported `Int64` entry
points to the proved integer mirror and to the Stage 3 outward-rounding
specification.

The other two mutually exclusive paths are rejected for WP-5:

- **formal spec → generated kernel code** alone is insufficient because the
  existing generator produces a rational-format integer mirror, not a
  machine-checked link to a real compiled `double` implementation;
- **proved C/Cython conformance** would require pinning compiler version and
  flags and proving that the floating-point path preserves proof-relevant
  behaviour, together with `fenv` state and hardware floating-point semantics
  for the current Cython kernel; this is a much larger new trust surface and is
  not needed to exercise the extracted exact-integer mirror.

This decision selects an implementation path only. It creates no theorem, no
claim, no checker, no POST document and no manifest change.

## 2. Why this path is viable now

The repository already contains the required layers, so no new arithmetic model
is introduced:

- `proofs/kernel/Stage5Mirror.lean:2-8,15-45` is a core-only module (no Mathlib
  import) exporting `stage5a_round_down_scaled_i64` and
  `stage5a_round_up_scaled_i64`; generated C therefore has no Mathlib
  initializer dependency (`proofs/build_stage5_reference.sh:13-17`).
- `proofs/kernel/Stage5Reference.lean:102-126,148-198` proves two links: the
  integer mirror to the Stage 3 `roundDown`/`roundUp` specification, and the
  exported wrappers to that proved mirror.
- `intvalpy/kernel/stage5_reference.py:1-16,129-175` provides a pure-Python exact
  reference plus an optional ctypes binding; importing it never builds or
  downloads anything.
- The claim `kernel.stage5_reference_rounding.v1` and checker
  `ip.check_stage5_reference_proof` already exist
  (`intvalpy/kernel/proof_carrying.py:628,5940-6006`,
  `proofs/theorem_registry.json:360-369`, `proofs/toolchain.json:15`).

Because the extracted computation is integer arithmetic over scaled rationals,
the floating-point reassociation requirement of `GAP_LEVEL3_PLAN.md:252-253`
does not arise inside the proved path. This is a scope fact, **not** a proof
about real `double` arithmetic: C4 and the IEEE-754 / `fenv` / libm non-claims
remain open.

## 3. Scoped WP-5 protocol under this decision

After acceptance and a separate ADR commit, each WP-5 proof slice must be narrow
and must preserve the following order:

1. Keep `Stage5Mirror.lean` as the sole extraction source. Any new executable
   entry point must first be defined there and proved in `Stage5Reference.lean`
   before its generated C is exposed through the binding.
2. Pin the compiler version and the exact `cc` flags in the build contract.
   Reassociation flags are forbidden; the integer-only extraction makes them
   irrelevant, but the pin is recorded explicitly so that no future floating
   point extension can silently change proof-relevant behaviour.
3. Verify that the generated C source and the loaded shared library correspond
   to the proved mirror before treating a native result as a witness. The
   binding remains opt-in; a missing or foreign library must not be mistaken
   for a proof.
4. Handle `cython_conformance_is_a_regression_bridge_not_a_kernel_proof` and
   `proof_inputs_faithfully_serialize_the_mathematical_objects` only in later,
   separate proof-backed slices. This ADR does not remove or weaken either
   hypothesis (`GAP_LEVEL3_PLAN.md:254-256`).
5. Every slice has one claim, one theorem, one checker, one POST document,
   focused tests, a pinned build, wheel-based `unittest discover` runs from
   `/tmp/opencode`, `git diff --check`, removal of `build/` and
   `intvalpy/kernel/interval_arithmetics.cpp`, and one fresh-context audit.
   Audit artifacts and `CURRENT_DESC.md` remain untracked.

The D4 path must not be used to relabel `stage5_reference` as a proof of
compiled conformance (`GAP_LEVEL3_PLAN.md:262`).

## 4. Boundaries and non-goals

- No theorem, claim, checker, registry, manifest, toolchain, docs or POST change
  is made by this ADR. Manifest stays `"stage": "stage6"`, `"status":
  "declared"`; freeze tag, toolchain pin and the five `ORACLE_NON_CLAIMS` are
  untouched.
- `verified_compiled_kernel`, `stage5_extracted_kernel_implementation` and
  `extracted_c_binary_conformance` remain in `excluded_claims`
  (`intvalpy/kernel/proof_carrying.py:16432,16439-16440`); the first is removed
  only by explicit decision no earlier than WP-9 (`GAP_LEVEL3_PLAN.md:258-260`).
- C5 remains open until a later proof-backed WP-5 exit; C3/C4 remain open, so
  GATE-3 stays `BLOCKER` with P1-2 OPEN and GATE-4 is not passed.
- No compiled IEEE-754 kernel, real `double` path, hardware `fenv`, libm,
  Cython conformance, LLVM proof, overflow/underflow policy, NaN/Infinity
  enclosure, or general arbitrary-precision operator is claimed.
- D5 (F-05 independence) is deferred to WP-8 and D6 (`declared` transition) to
  WP-9. Level 3 is not declared.
- This ADR does not authorize a push; D1 still requires separate explicit user
  confirmation after Level 3 completion (`CURRENT_DESC.md:9108-9115`).

## 5. Governance record

The user chose variant C on 2026-11-29 after the scoped review recommended it;
the review is recorded in `proofs/P1_2_D4_D5_D6_SCOPED_REVIEW.md` and
`CURRENT_DESC.md`. Acceptance was recorded as `ADR_ACCEPTED` by an independent
fresh-context reviewer before the ADR commit, and this ADR commit must precede
every WP-5 proof commit.
