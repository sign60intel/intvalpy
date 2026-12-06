# WP-8 independent completion review — DeepSeek V4.1 Flash

Date: 2026-12-06  
Reviewer type: model  
Provider: `opencode-go`  
Model ID: `deepseek-v4.1-flash`  
Isolation: fresh subagent session, no shared conversation history with the
implementer, no prior repository work in this session. Inputs are listed in §2.

Pinned snapshot reviewed:

```text
commit        : 5696add469fa1ff3f159e0b1c19768eef9e9393d
subject       : D8: strict closure of F-04/C6 on three-OS evidence (explicit owner decision)
parent        : 0dfe4c70e4688c4b1de7f1a5bd451f9a3f104312
tracked tree  : clean (`git status --short --untracked-files=no` empty)
git diff --check : exit 0
worktree      : detached /tmp/opencode/wp8-review-5696add (removed after review)
```

The task prose names the subject “WP-6 completion review (scoped C9) with plan
sync”, but that subject belongs to `5993b46`. The hash `5696add` is
authoritative here and is the D8 commit. Newer commits `3df9087` (D9) and
`3e4af2d` (WP-9 sync/audit) were not reviewed.

**This report changes no manifest, registry, claim, non-claim, status, stage,
toolchain or freeze-tag. It declares no Level 3 and no Level 4. It makes no
commit and no push.**

---

## 1. Verdict token

```text
COMPLETION_REVIEW_SCOPED_PASS_PENDING_F04_C10
```

Meaning at this pin: the scoped machine-checked corpus passes independent
technical replay, with no P0/P1 finding. The scheme token is retained because
(a) I could not independently authenticate the remote F-04/C6 proof logs from
this environment, and (b) the strict C3/C4/C5/C9 part remains open by design.
At the governance level the repository records F-04/C6 as `CLOSED_BY_D8` and
C10/D6 as closed; this review does not overturn those owner decisions, but it
does not substitute local replay for remote evidence either.

Independence verdict:

```text
INDEPENDENT_REVIEW_VALID
```

Basis: fresh context, no shared history, documented provider/model ID, and a
model identity distinct from the implementer records (`Muse Spark` / earlier
OpenCode implementer sessions). The three historical GAP reports
(`GAP_AUDIT01/02/03`) were **not** given automatic partial credit and were not
used as evidence for any verdict.

---

## 2. Inputs received / read

Read at pinned commit `5696add` unless noted:

```text
proofs/WP8_INPUT_PACKAGE.md                    (also read its later re-pin at ac8baf5 for context)
COMPLETION_REVIEW_SCHEME.md
proofs/SCOPED_COMPLETION_RECORD.md
proofs/D8_F04_C6_STRICT_CLOSURE_RECORD.md
proofs/WP-5_COMPLETION_REVIEW.md
proofs/WP-6_COMPLETION_REVIEW.md
proofs/COMPLETION_AUDIT_C1_C10_FINAL.md
proofs/D6_SCOPED_ONLY_RECORD.md
proofs/theorem_manifest.json
proofs/theorem_registry.json
proofs/toolchain.json
proofs/kernel/*.lean (axiom grep and spot-checks)
doc/src/proof_specs.rst
doc/generate_proof_specs.py
test/test_proof_ci_workflow_contract.py
.github/workflows/proof.yml
.github/workflows/tests.yml
intvalpy/kernel/proof_carrying.py
intvalpy/kernel/stage5_regression_oracle.py
test/test_sqrt_outward_rounding_core.py
test/test_rational_witness_role.py
test/test_binary64_normal_outward_rounding_core.py
```

The live boundary and checkers were read from the installed wheel at
`/tmp/opencode/intvalpy-venv`, not from the source tree.

---

## 3. Commands, exit codes, counts

All Python replay was run from `/tmp/opencode-clean` against the installed
wheel. The proof-suite `PYTHONPATH` pointed at the pinned worktree’s `test/`
directory, so the test modules were the pinned ones while `intvalpy` itself was
the installed wheel.

| Check | Command (abbreviated) | Result |
|---|---|---|
| Manifest | `ai_env_312/bin/python proofs/manage_theorem_manifest.py --check` | `theorem manifest is current`, exit 0 |
| Docs | `INTVALPY_SOURCE_ROOT=<pinned worktree> intvalpy-venv/bin/python doc/generate_proof_specs.py --check` | `generated document is current`, exit 0 |
| Workflow contract | `... -m unittest test_proof_ci_workflow_contract` | `Ran 16 tests ... OK` |
| 65-module proof suite | `... -m unittest <PROOF_MODULES>` | `Ran 1632 tests ... OK (skipped=4)` |
| Full suite | `... -m unittest discover -s <pinned>/test` | `Ran 3517 tests ... OK (skipped=4)` |
| `lake build IntvalpyKernel` | pinned Lean 4.36.0 `lake build IntvalpyKernel` | **unavailable**: worktree had no Mathlib cache and the environment has no network; lake failed while fetching Mathlib/plausible/LeanSearchClient (`Could not resolve host: github.com`). This is an environment limitation, not a Lean error report. |

The 4 skips are the expected Stage 5 native-attestation branches without a
locally loaded `.so`; the cross-platform proof job intentionally does not build
that library.

Workflow facts verified independently:

```text
proof.yml matrix              : ubuntu-latest, macos-latest, windows-latest
unittest invocations          : exactly 1
modules in workflow           : 65 unique
PROOF_MODULES equality        : exact ordered equality (65 = 65)
pytest / continue-on-error    : absent
GitHub-level `if:`            : absent (only shell-level `if [ -f ... ]`)
Stage 5 native build/library  : only Ubuntu-only tests.yml
```

---

## 4. Axiom audit

All 94 manifest theorems and all 94 registry theorems were inspected.

```text
manifest stage/status          : stage6 / scoped_only
manifest theorems              : 94
registry theorems              : 94 (same theorem-id set as manifest)
proof files in manifest        : 87
.lean files under proofs/kernel: 87
allowed bound claims           : 89 (toolchain == manifest == registry, both directions)
trusted_axioms histogram       : Classical.choice 91, propext 94, quot.sound 92
non-standard/project axioms    : 0
`sorry` in proofs/kernel/*.lean: 0
`admit` in proofs/kernel/*.lean: 0
`unsafe` in proofs/kernel/*.lean: 0
top-level `axiom` declarations : 0
`+native` / `native_decide`    : 0
theorem_id containing "verified": 0
theorems with nonempty external_hypotheses: 0
```

Registry and manifest agree on all non-hash fields for every theorem id; the
registry intentionally omits the two SHA fields. Proof-file SHA-256 values in
the manifest match the files on disk for all 87 files.

The `trusted_axioms` set is exactly the allowed set
`{Classical.choice, propext, quot.sound}`; some theorems use only a subset.

---

## 5. Boundary check (live installed wheel)

`intvalpy.kernel.proof_carrying._TRUSTED_BASE_BOUNDARY` via the installed wheel:

```text
external_hypotheses count : 2
  legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path
  other_transcendental_paths_are_outside_machine_checked_kernel_scope
excluded_claims count     : 10
ORACLE_NON_CLAIMS count   : 5
  cython_conformance
  compiled_binary64_conformance
  verified_kernel_implementation
  full_binary64_coverage
  out_of_range_enclosure
live checkers / claims    : 112 / 112, all callable
```

The three removed broad tokens are absent from the live boundary:

```text
cython_conformance_is_a_regression_bridge_not_a_kernel_proof
proof_inputs_faithfully_serialize_the_mathematical_objects
rational_enclosures_for_exp_log_sin_and_cos_are_sound
```

They survive only in historical ADRs and in negative tests/assertions that
verify their absence. No broad token is active. The two live tokens are scope
declarations, not proved hypotheses.

The WP-6 rational-witness role spec has 9 local excluded claims; they are
identical in manifest, registry and the live spec. The manifest global union of
per-theorem excluded claims is larger (138 tokens), which is expected because it
is a per-theorem union rather than the 10-token live boundary.

---

## 6. Spot-checks end-to-end

Three theorems were checked across claim → Lean theorem → Python checker →
spec → registry → manifest → docs. All three checkers accepted a freshly built
certificate from the pinned test helpers with `is_valid=True, errors=()`.

### 6.1 WP-4 outward rounding: `kernel.sqrt_outward_rounding.v1`

```text
Lean theorem : proofs/kernel/SqrtOutwardRounding.lean:26  `theorem sqrt_outward_rounding`
Python checker: intvalpy/kernel/proof_carrying.py:6476 `check_sqrt_outward_rounding_proof`
spec          : doc/src/proof_specs.rst:5940ff (claim, checked_facts, external_hypotheses: [])
registry      : proofs/theorem_registry.json:255
manifest      : proofs/theorem_manifest.json:2253
docs          : doc/src/proof_specs.rst:2437 (theorem id), 5962-5976 (contract)
trusted_axioms: Classical.choice, propext, quot.sound
direct check  : accepted
```

The Lean statement composes the Mathlib square bracket with the bounded
directed-rounding model (`roundDown lo <= sqrt(arg) <= roundUp hi`). The Python
checker recomputes the rational wire, endpoints, square bounds and directed
rounding; it does not trust a solver flag. The spec explicitly excludes
compiled sqrt, IEEE-754, fenv, libm and series-remainder claims.

### 6.2 Rational-witness role: `kernel.rational_witness_role.v1`

```text
Lean theorem : proofs/kernel/RationalWitnessRole.lean:56
Python checker: intvalpy/kernel/proof_carrying.py:9990 `check_rational_witness_role_proof`
spec          : doc/src/proof_specs.rst:6514ff (external_hypotheses: [])
registry      : proofs/theorem_registry.json:546
manifest      : proofs/theorem_manifest.json:2091
docs          : doc/src/proof_specs.rst:2275 and 6514ff
trusted_axioms: propext
direct check  : accepted
```

The finite Lean theorem is a role classification only: it proves that the four
accepted WP-4 tags are not classified as `unprovedTranscendentalEnclosure`. The
checker separately verifies the exact claim IDs, live checker dispatch, the
narrowed scope token, the preserved excluded claims and the canonical digest.
This matches the WP-6 review’s stated limitation; soundness lives in the four
independent WP-4 theorems, not in this role theorem.

### 6.3 Binary64 outward rounding: `kernel.binary64_normal_outward_rounding.v1`

```text
Lean theorem : proofs/kernel/Binary64OutwardRounding.lean:87
Python checker: intvalpy/kernel/proof_carrying.py:17787 `check_binary64_normal_outward_rounding_proof`
spec          : doc/src/proof_specs.rst:5199ff (external_hypotheses: [])
registry      : proofs/theorem_registry.json:2079
manifest      : proofs/theorem_manifest.json:424
docs          : doc/src/proof_specs.rst:608 and 5199ff
trusted_axioms: Classical.choice, propext, quot.sound
direct check  : accepted
```

The theorem is a model-level enclosure in one declared positive-normal binade
(floor/ceil bit patterns decode to down/up). The docs and excluded claims
explicitly deny full binary64, IEEE rounding-mode conformance, subnormal,
overflow/underflow, NaN/Infinity, fenv and compiled conformance.

---

## 7. C1–C10 verdicts

Tokens follow the scheme’s allowed set. Where a governance decision exists, the
token is annotated with the record; this is not a claim that the governance
decision is a machine-checked proof.

| ID | Scoped | Strict | Basis verified in this review |
|---|---|---|---|
| C1 | `CLOSED` | `CLOSED` | `Basic.lean` fixes the rational `IR`/`KR` model and operations; `DecoratedAddBoundary.lean` / `DecoratedMulBoundary.lean` define explicit `empty`, `nai` and five decorations. Manifest includes decorated-boundary theorems. |
| C2 | `CLOSED` | `CLOSED` | 94 manifest theorems include arithmetic formulas (`kr_arithmetic_formulas`, `kr_multiplication_formula`, `outward_operation_endpoints`), inclusion/lattice laws, width laws, zero-divisor and division boundaries. All have empty `external_hypotheses` and standard axioms. |
| C3 | `SCOPED_SATISFIED` | `PARTIAL` | 12 WP-4/WP-6 directed/outward-rounding and role theorems (10 exp/log/cos/sin/sqrt witness+rounding theorems, plus `sqrt_outward_enclosure` and the rational-witness role theorem) and binary64 positive-normal slices are machine-checked. Strict remains partial: no general IEEE-754, libm, fenv, global argument reduction or series-remainder generality. |
| C4 | `SCOPED_SATISFIED` | `OPEN` | Executable bit-level binary64 model slices exist and replay; strict compiled/IEEE-754 linkage is not claimed. |
| C5 | `SCOPED_SATISFIED` | `OPEN` | Stage 5 extracted/reference/exported/wire role slices and checkers are present; `verified_compiled_kernel` remains excluded. Strict compiled conformance is not established. |
| C6 | `SCOPED_SATISFIED` (workflow artifact) | `UNVERIFIABLE` (remote logs); governance `CLOSED_BY_D8` | 3-OS matrix, exact 65-module contract, one unittest invocation, no pytest/continue-on-error; local suite passes. I could not access the cited GitHub Actions runs from this environment, so I do not treat local replay or CI claims as my own remote verification. |
| C7 | `CLOSED` | `CLOSED` | Manifest `--check` exit 0 and docs `--check` exit 0 on the pinned worktree; generated docs match registry/manifest. |
| C8 | `CLOSED` | `CLOSED` | Axiom audit: only `Classical.choice`, `propext`, `quot.sound`; zero sorry/admit/unsafe/top-level axiom/native. |
| C9 | `CLOSED` (scoped WP-6 exit record) | `OPEN` (strict GATE-3 `BLOCKER`) | Live boundary has exactly the two scope tokens, no broad token, 10 global excluded claims, 5 `ORACLE_NON_CLAIMS`; the 9 WP-6 local exclusions are intact. |
| C10 | `CLOSED` (governance `CLOSED_BY_D6`) | `CLOSED_BY_D6` governance; strict audit outside this scope | Manifest is `stage6` / `scoped_only`; generated docs are current; D6 record and freeze-tag record exist. The summary table still shows strict C10 as `OPEN (audit pending)` while the audit document says `CLOSED`; see finding CR-02/CR-03. |

Scoped satisfaction of C3/C4/C5/C6 is **not** converted into strict `CLOSED`.
C9 remains open in strict reading because strict GATE-3 is a `BLOCKER`.

### F-04, F-05, D5, D6, D8

```text
F-04 : governance CLOSED_BY_D8; independent remote-log verification UNVERIFIABLE
       (no network/gh access; local replay is not remote evidence).
F-05 : CLOSED_BY_D5 (explicit owner decision); this independent scoped review
       supports the closure basis. No retroactive reclassification of the
       three GAP reports.
D5   : ACCEPTED (explicit owner decision), not used as evidence of independence.
D6   : ACCEPTED (explicit owner decision); C10 scoped governance closure.
D8   : ACCEPTED (explicit owner decision); F-04/C6 strict governance closure.
```

The D8 evidence is bound to SHA `0dfe4c7`, not to `5696add`. The delta
`0dfe4c7..5696add` is docs/governance-only (three files:
`GAP_LEVEL3_PLAN.md`, `proofs/D8_F04_C6_STRICT_CLOSURE_RECORD.md`,
`proofs/SCOPED_COMPLETION_RECORD.md`), so there is no Lean/Python code drift;
nevertheless the strict SHA binding is to the parent, not to the review pin.

---

## 8. G0–G5 answers

```text
G0 — data sufficiency: scoped machine-checked corpus is sufficient for a
     scoped technical review; strict conformance, remote CI authentication,
     independent remote logs and WP-9 strict audit are not available here.
G1 — completeness of the remaining-work list: yes in structure (C3/C4/C5/C9
     strict, C6 remote evidence, C10/WP-9, Level 4), but the current summary
     record has stale counters (CR-02) and the input package is stale (CR-01).
G2 — proof-carrying slice honesty: spot-checks show claim → Lean theorem →
     checker → spec → registry → manifest → docs, empty external hypotheses,
     exact built-in wire checks and non-claims consistent with the statements.
G3 — external hypotheses: exactly two live scope tokens, no broad token,
     10 live excluded claims, 9 WP-6 local exclusions, 5 ORACLE_NON_CLAIMS.
G4 — F-04/F-05: F-04 governance-closed by D8 but remote logs not independently
     authenticated here; F-05 closed by D5 and supported by this scoped review.
G5 — closure order / no hidden Level 3: manifest remains stage6/scoped_only;
     strict C3/C4/C5/C9 and GATE-3/GATE-4/GATE-5 strict remain not passed;
     no Level 3/Level 4 declaration is made.
```

---

## 9. Findings

```text
Finding ID: CR-01
Severity: P2
Criterion: C1..C10 / input package / CR1 traceability
Artifact: proofs/WP8_INPUT_PACKAGE.md:3-4 (at pinned commit 5696add)
Evidence: "Pinned commit: b391242..." and 45-module/83-theorem counts, while
          the reviewed snapshot is 5696add with 94 theorems / 87 proof files /
          89 claims / 65 modules and D8/D6 records.
Problem: the package shipped inside the pinned commit describes an older
         snapshot; a reviewer following the package alone would review b391242.
Why it matters: CR1 package↔commit traceability is broken at the exact pin,
         even though a later commit ac8baf5 re-pins the package.
Closure action: move the re-pin into the review snapshot, or require reviewers
         to resolve the package by the explicit commit hash.
Confidence: high
```

```text
Finding ID: CR-02
Severity: P2
Criterion: C7 / C10 / governance summary traceability
Artifact: proofs/SCOPED_COMPLETION_RECORD.md:130-133 (and 117-119)
Evidence: summary still says 83 theorems / 81 proof files / 78 allowed claims /
          fingerprint 04da84aa..., and 45 modules / 1273 tests / 2-OS; actual
          pinned values are 94 / 87 / 89 / toolchain fingerprint
          8ffc50899155793d46c4374e52bb286bf518f33295a4b9e90fe2f0a817ebb60d /
          65 modules / 1632 tests / 3-OS.
Problem: the "confirmed machine-checked counters" section is stale at 5696add.
Why it matters: stale governance evidence can be mistaken for the current
          machine-checked corpus and for fingerprint invariance.
Closure action: update §5 to the pinned counters and the current toolchain
          fingerprint, or mark the section as a historical snapshot.
Confidence: high
```

```text
Finding ID: CR-03
Severity: P2
Criterion: C6 / F-04 / D8
Artifact: proofs/D8_F04_C6_STRICT_CLOSURE_RECORD.md:30-43;
          proofs/SCOPED_COMPLETION_RECORD.md:109,113
Evidence: D8 evidence SHA is 0dfe4c7 (parent), not 5696add; SCOPED §4 says C6
          strict CLOSED_BY_D8 but C10 strict OPEN (audit pending), while
          COMPLETION_AUDIT_C1_C10_FINAL.md:130-134 says C6 strict OPEN and C10
          strict CLOSED.
Problem: strict evidence is bound to the parent SHA, and the governance tables
         still contain contradictory C6/C10 strict values at the pinned commit.
Why it matters: an independent reviewer cannot authenticate the remote run from
         the pin, and the table contradiction invites selective reading.
Closure action: bind the remote run to the review pin (or explicitly record the
         docs-only delta), and reconcile the C6/C10 strict cells in one record.
Confidence: high
```

```text
Finding ID: CR-04
Severity: INFO
Criterion: traceability / review brief
Artifact: task brief vs 5696add
Evidence: brief subject says "WP-6 completion review (scoped C9)", but 5696add
          is "D8: strict closure of F-04/C6"; 5993b46 has the WP-6 subject.
Problem: inconsistent commit subject in the brief.
Why it matters: none for the code snapshot because the hash was followed, but it
          can mislead a future reviewer.
Closure action: correct the brief or cite both hash and subject.
Confidence: high
```

No P0 or P1 finding was identified. In particular, no checker trusts
`is_certified` or a solver flag in the spot-checks, no copied attestation was
accepted, no project-specific axiom exists, and no Level 3/4 declaration was
found in the pinned artifacts.

---

## 10. Explicit limitations and final statement

- The Lean replay (`lake build IntvalpyKernel`) is **unavailable locally** in
  this environment: there is no network and the pinned worktree had no Mathlib
  cache. The main working tree has a 7.8 GB `.lake` cache, but it belongs to
  the newer working tree and was deliberately not used as a substitute for the
  pinned build.
- Remote GitHub Actions logs for F-04/C6 were not accessible. The local suite,
  workflow contract and local replay are technical evidence only; they are not
  remote proof-job logs.
- The three GAP reports were not used as evidence and received no automatic
  partial credit.
- This report does **not** change `proofs/theorem_manifest.json`,
  `proofs/theorem_registry.json`, `proofs/toolchain.json`, any claim/non-claim,
  `ORACLE_NON_CLAIMS`, `stage`/`status`, freeze-tag, or any tracked file.
- This report does **not** declare Level 3 or Level 4 and does **not** close
  F-04 by local replay. Governance statuses remain exactly those recorded by
  the owner decisions D5/D6/D8; strict C3/C4/C5/C9 and GATE-3/GATE-4/GATE-5
  strict remain outside this review.

Final scoped verdict:

```text
COMPLETION_REVIEW_SCOPED_PASS_PENDING_F04_C10
```

Final independence verdict:

```text
INDEPENDENT_REVIEW_VALID
```
