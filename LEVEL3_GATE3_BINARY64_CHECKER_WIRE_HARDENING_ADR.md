# ADR: GATE-3 remediation — exact built-in wire discipline for all binary64 checkers

Status: `ADR_ACCEPTED` by independent fresh-context review before the
remediation commit was finalized. The review returned `ADR_ACCEPTED` with
P0/P1 = 0 and two non-blocking P2 wording clarifications, which are applied in
this text. This is a remedial
change to already accepted WP-3 checkers; it introduces no theorem, no claim, no
POST document and no change to Lean proofs. GATE-3 itself remains blocked by
P1-2 (C3/C4 are not closed in the strict GAP sense).

## 1. Problem

GATE-3 found P1-1: the nine inherited binary64 checkers (3a–3d3) compared and
recomputed facts directly on caller-provided values. A `dict` subclass whose
`get()` returned clean values while `items()` returned tampered ones passed the
checker with `is_valid=True, claim_holds=True`, because `canonical_digest`
reads `items()`. A `str` subclass with overridden equality could also pass the
shared envelope with a foreign claim or checker version. Slice 3e already had
an exact-built-in normalizer, but it was local to 3e.

A first remediation attempt was reviewed and returned `AUDIT_NEEDS_REVISION`:
`_plain_binary64_checker_envelope` validated fields through `getattr` and then
read them again, so a stateful `Certificate` subclass could return clean values
on the first read and spoofed subclasses on later reads. Slice 3e also
re-read `certificate.proof` after envelope validation.

## 2. Decision

1. Generalize `_plain_binary64_checker_wire` to all binary64 checkers. It
   recursively rebuilds mappings and sequences with unbound accessors and
   requires exact built-in `dict`, `list`, `tuple`, `str`, `int`, `bool`, `float`
   and `NoneType`. Subclasses in checker-consumed fields are rejected before
   any comparison, digest check or fact recomputation. Unknown plain-built-in
   fields remain ignored by the per-slice fact functions; slice 3e deliberately
   ignores unknown fields before normalization.
2. Make `_plain_binary64_checker_envelope` read `claim`, `checker_version`,
   `inputs_hash`, `proof` and `expected_inputs_hash` exactly once into local
   variables, validate those objects, and build a fresh plain `Certificate`
   from the same snapshot. No checker may re-read the caller's object.
3. Apply the normalizer through `_binary64_normalized_facts` and
   `_binary64_normalized_checker` to the nine inherited facts/checker pairs.
   In 3e, replace `certificate.proof['inputs']` with
   `clean_certificate.proof['inputs']`.
4. Add one cross-cutting test module with ten cross-cutting test methods over
   all ten binary64 checkers: static fact spoofing, envelope string subclasses, proof
   wrapper subclass, expected-hash subclass, numeric subclasses, nested
   container subclass, `bool` in place of an integer, stateful envelope, plus
   positive controls for valid witnesses and ignored plain unknown fields.

## 3. Boundaries and non-goals

- No theorem, claim, spec, registry, manifest, generated doc, toolchain pin,
  oracle non-claim or allowed-claim count changes.
- No Lean file, POST document or ADR for a new slice is introduced.
- No change to IEEE-754 non-claims: `IEEE_754_rounding`,
  `full_binary64_outward_rounding`, `fenv_state`, `real_double_link` and
  compiled conformance remain excluded. C3 and C4 stay open in the strict GAP
  sense, so GATE-3 is not passed by this remediation.
- No process `fenv`, real `double`, LLVM/Cython conformance, overflow/underflow
  policy, elementary functions or WP-4/WP-5 work is added.
- Non-binary64 trusted-base checkers and the shared `check_certificate` helper
  are unchanged.

## 4. Verification required before commit

- `py_compile` of the changed module and test module.
- Reinstall the wheel from the working tree; delete `build/` and
  `intvalpy/kernel/interval_arithmetics.cpp` before commit.
- Hardening module, all binary64 tests, manifest/docs `--check`, and full suite
  pass from `/tmp/opencode` against the installed wheel.
- Direct probes show that both the static `dict`-subclass spoof and the
  stateful-envelope spoof are rejected with `is_valid=False`.
- An independent fresh-context audit returns `AUDIT_CLEAN` for P1-1. The audit
  report (`proofs/AUDIT58_GATE3_BINARY64_WIRE_HARDENING_REPORT.md`) and
  `CURRENT_DESC.md` remain untracked. The audit's P2-1 (`__wrapped__` bypass) is
  closed by deleting `__wrapped__` in both decorators and adding
  `test_facts_wrappers_cannot_be_bypassed`; P2-2 is fixed by the wording in §2;
  P2-3 is satisfied by committing this ADR separately before code and tests.
