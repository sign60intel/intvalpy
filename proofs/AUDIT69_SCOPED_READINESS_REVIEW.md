# AUDIT69 — Scoped Level 3 local readiness review (pinned commit `0400cc6`)

Fresh-context, read-only subagent review. No push, no commit, no tracked/source
file modified. Authoritative interpretation: `LEVEL3_SCOPED_COMPLETION_ADR.md`
(`ADR_ACCEPTED`, lines 3–12). Local replay is **not** remote evidence.

**Verdict: `READY_FOR_SCOPED_LEVEL3_PENDING_F04`** — scoped machine-checked
criteria are satisfied; C6/F-04 and F-05 remain OPEN; Level 3 is **not**
announced (D6/C10 and completion audit outstanding). P0/P1/P2 = 0 for this
readiness verdict.

## 1. C1–C10 under the accepted scoped definitions

| ID | Verdict | Evidence |
|---|---|---|
| C1 (formal IR/KR model) | SATISFIED (WP-1) | `proofs/kernel/Basic.lean:16–29`; `proofs/kernel/BoundaryStateModel.lean:4–30,39–45`; `proofs/kernel/DecoratedAddBoundary.lean:4–50`; `LEVEL3_BOUNDARY_MODEL_ADR.md:1–13`; ADR `:113` |
| C2 (rational arithmetic/inclusion) | SATISFIED (WP-2) | `proofs/toolchain.json:49–64`; `proofs/theorem_manifest.json:1562–1590,1698–1727,1867–1899,2262–2292`; `CURRENT_DESC.md:8220–8235`; ADR `:113` |
| C3 | **C3_SCOPED_SATISFIED** (not strict) | ADR `:24–31,57–78`; 18 evidence IDs verified below; non-claims retained below |
| C4 | **C4_SCOPED_SATISFIED** (not strict) | ADR `:32–36,80–83`; same binary64/rounding claims with exact built-in wire checkers |
| C5 | **C5_SCOPED_SATISFIED** (not strict) | ADR `:37–43,85–99`; 5 Stage 5 evidence IDs verified below; native channel outside `proof.inputs` |
| C6 (remote cross-platform proof job) | **OPEN** | `CURRENT_DESC.md:10209–10222`; `GAP_LEVEL3_PLAN.md:283–300`; no remote logs; see §5 |
| C7 (manifest/docs `--check`) | CLOSED | `GAP_AUDIT_SCHEME.md:247`; replay §3: both `--check` exit 0 |
| C8 (no project-specific axioms) | CLOSED | `GAP_AUDIT_SCHEME.md:248`; `proofs/toolchain.json:86–90`; axiom audit §2 |
| C9 (external hypotheses) | **CLOSED (scoped WP-6 exit record)** | `CURRENT_DESC.md:10197–10207`; ADR `6eef43e`, slice `d55295e`; `proof_carrying.py:17638–17653` |
| C10 (new boundary fixed / completion audit) | **OPEN / NOT SATISFIED** | `GAP_LEVEL3_PLAN.md:326–342`; ADR `:144–147`; manifest `stage6`/`declared` at `theorem_manifest.json:86–87`; no D6 transition or completion audit |

### C3/C4/C5 evidence verification (23 IDs)

All 23 ADR evidence IDs (`LEVEL3_SCOPED_COMPLETION_ADR.md:57–93`) exist in
`proofs/theorem_manifest.json` and `proofs/theorem_registry.json` (83 each),
have `external_hypotheses = []`, trusted axioms ⊆
`{Classical.choice, propext, quot.sound}`, bound claims in
`proofs/toolchain.json:6–85` (78 allowed), and a live exact checker in
`trusted_base_checkers()` (101 registrations). Checker names verified:
`check_outward_arithmetic_proof`, `check_rounding_context_proof`, the ten
`check_binary64_*` checkers, five `check_*_witness_enclosure_proof`, and
`check_stage5_{extracted_endpoint_order,exported_endpoint_order,bridge_role,wire_serialization}_proof`
plus `check_rational_witness_role_proof`. Zero failures.

Retained non-claims still excluded in the live boundary
(`proof_carrying.py:17632–17653`): exactly two external-hypothesis scope tokens
(`legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path`,
`other_transcendental_paths_are_outside_machine_checked_kernel_scope`) and ten
inherited excluded claims. `machine_checked_transcendental_theorems`,
`machine_checked_series_remainders`, `full_binary64_conformance`,
`compiled_fenv_conformance`, `verified_compiled_kernel`,
`verified_libm_conformance`, `stage5_extracted_kernel_implementation`,
`extracted_c_binary_conformance` are all present in the live boundary;
`IEEE_754_rounding` remains in per-claim `excluded_claims` (e.g.
`theorem_manifest.json:275,336,429,799`). The broad hypothesis
`rational_enclosures_for_exp_log_sin_and_cos_are_sound` is absent.
The nine WP-6 spec-local tokens (`LEVEL3_WP6_EXTERNAL_HYPOTHESES_ADR.md:185–205`)
are byte-identical in spec (`proof_carrying.py:6189–6199`), registry, manifest,
`doc/src/proof_specs.rst`, POST and `test/test_rational_witness_role.py`.

## 2. Axiom audit

Manifest: 83/83 theorems use only `Classical.choice`, `propext`, `quot.sound`.
Pinned Lean (`v4.36.0`) `#print axioms` on all ten new finite-role and
rational-witness theorems (`/tmp/opencode/audit69_axioms.lean`, deleted after
use): `RationalWitnessRole` `[propext]`; `Stage5BridgeRole` `[propext]`;
`Stage5WireSerialization` `[propext, Quot.sound]`; `Stage5EndpointOrder`,
`Stage5ExportedOrder` and the five transcendental witnesses
`[propext, Classical.choice, Quot.sound]`. No forbidden axiom.
Regex scan of all 84 kernel `.lean` files: no `sorry`, `admit`, `unsafe`,
`+native`; the single `axiom` match is the comment `any axiom.` at
`proofs/kernel/KRMultiplication.lean:19`. No new identifier contains
`verified`; `ORACLE_NON_CLAIMS` is exactly five elements
(`stage5_regression_oracle.py:42–48`); manifest toolchain fingerprint
`04da84aa…` unchanged (`theorem_manifest.json:2643–2652`).

## 3. Local replay (from `/tmp/opencode`, installed wheel, pinned env)

- `proofs/manage_theorem_manifest.py --check` → `theorem manifest is current`, exit 0.
- `doc/generate_proof_specs.py --check` → `generated document is current`, exit 0.
- `test/test_rational_witness_role.py` → **26 passed, 49 subtests passed** (0.46 s).
- Trusted-base/proof suite (19 modules from `.github/workflows/proof.yml:84–110`,
  `INTVALPY_SOURCE_ROOT=/home/serg/WORK/intvalpy`,
  `INTVALPY_STAGE5_REFERENCE_LIBRARY=/tmp/opencode/libstage5_adr.so`) →
  **Ran 753 tests — OK**.
- Stage 5 bridge/boundary spot-check (7 modules: integration, bridge role,
  wire serialization, exported order, regression oracle, oracle properties,
  CI contract) → **Ran 125 tests — OK**.

## 4. Bridge / conformance boundary

Stage 5 reference is explicitly a finite-rational reference oracle and
regression detector, not compiled IEEE-754, Cython, or a machine-checked binary
(`stage5_reference.py:1–16`, `stage5_regression_oracle.py:1–18`). Native
attestation is a separate `check_certificate_by_trusted_base` argument
(`proof_carrying.py:6130–6145,17685–17710`) and the boundary declares its
channel as `trusted harness observation outside proof.inputs`
(`proof_carrying.py:17654–17666`). Dispatch selects a checker solely by
`claim` and never reads `external_hypotheses`
(`proof_carrying.py:17691–17710`); `is_certified` delegates to
`check_certificate_by_trusted_base` (e.g. `proof_pipeline.py:64–72`,
`computer_arithmetic_certificates.py:259–267`). Compiled/libm/fenv/C tokens
remain excluded (§1). No compiled-conformance promotion found.

## 5. F-04 / C6 — OPEN (no remote logs)

Open **solely** because D1 was cancelled: `git fetch` succeeded but
`git push origin master` was rejected for lack of GitHub credentials, and the
user then explicitly cancelled step 4 (`CURRENT_DESC.md:10209–10222`). Local
replay (§3) does not close F-04 (`GAP_LEVEL3_PLAN.md:299–300`). Required later:
authenticated push to `origin/master` at the agreed step, start the
cross-platform proof job (`ubuntu-latest`, `windows-latest`, `macos-latest`,
`.github/workflows/proof.yml:9–21`) to collect preliminary evidence, and after
WP-8 fix a commit and run the **final** cross-platform proof job on that commit;
record GATE-5/C6/F-04 closure only from those real remote logs
(`LEVEL3_SCOPED_COMPLETION_ADR.md:129–143`). No proof run before WP-8 counts as
final. **C6/F-04 stay OPEN here.**

## 6. F-05 / D5 — OPEN; no partial credit from the three GAP reports

The three historical reports do **not** demonstrate independent model
isolation: `GAP_AUDIT01_REPORT.md:49–53`, `GAP_AUDIT02_REPORT.md:17–23`, and
`GAP_AUDIT03_REPORT.md:19–24` each state they were written by the same agent
that implemented the code and that they do **not** close F-05. They are repeated
passes by one agent, not independent reviews (`GAP_AUDIT_FINAL.md:20–28`).
Recommendation: D5 should **not** grant partial credit for F-05 on independence
grounds; a fresh independent review (human reviewer, or a model with documented
absence of shared context with the implementer) must be the basis, with
model/date/isolation recorded (`GAP_LEVEL3_PLAN.md:304–323`). This review is
fresh-context but is a subagent in the same harness, not a human or a different
model, so it also cannot close F-05. **F-05 stays OPEN.**

## 7. Final readiness statement

Every machine-checked criterion is scoped-satisfied (C1–C5, C7–C9) and the
boundary/axiom/replay checks pass. This is a *reduction of the claim*, not a
proof of strict GATE-3/GATE-4/GATE-5: strict GATE-3 = `BLOCKER`, strict GATE-4
and GATE-5 = not passed (`CURRENT_DESC.md:10202–10204`; ADR `:17–20,115–116`).
Even with all scoped machine-checked criteria satisfied, **Level 3 cannot be
announced** until the D6 manifest transition from `declared`, new freeze tag,
docs/changelog and completion audit (C10), and F-04/C6 remain OPEN awaiting real
remote logs (F-05 also OPEN pending a truly independent review). No push or
commit was performed; all temporary probes under `/tmp/opencode` were removed.
