# WP-5 strict C5 slice 1 — narrow audit (pinned native conformance)

Дата: 2026-12-10.
Тип: первый proof slice strict C5 по ADR `LEVEL3_WP5_STRICT_C5_ADR.md`.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `b09d04c` (WP-5 strict C5 ADR, ACCEPTED).

## 1. Diff под аудитом

```text
LEVEL3_WP5_STRICT_C5_ADR.md                  : new (ACCEPTED owner decision)
proofs/kernel/Stage5PinnedNativeConformance.lean : new (composed mirror theorem)
proofs/lakefile.toml                         : +root kernel.Stage5PinnedNativeConformance
proofs/theorem_registry.json                 : +1 теорема (172 → 173)
proofs/toolchain.json                        : +1 allowed claim (167 → 168)
proofs/theorem_manifest.json                 : регенерация (173, 166 files)
doc/generate_proof_specs.py                  : +section
doc/src/proof_specs.rst                      : регенерация
intvalpy/kernel/proof_carrying.py            : claim/spec/facts/checker + dispatch
intvalpy/kernel/__init__.py                  : экспорт 4 символов
test/test_stage5_pinned_native_conformance.py : new (22 теста)
test/test_generated_proof_specs.py           : +документационный контракт
test/test_proof_ci_workflow_contract.py      : PROOF_MODULES +1 (143 → 144)
test/test_theorem_manifest.py                : EXPECTED_CLAIMS +1; verified-token
                                               invariant exception для этого claim
test/test_trusted_base.py                    : expected claims +1
test/test_stage5_integration.py              : stage5 claim guard +1
test/test_stage5_oracle_properties.py        : guard +1; conformance ban exception
test/test_stage5_regression_oracle.py        : guard +1; conformance ban exception
.github/workflows/proof.yml                  : proof matrix +1 модуль
proofs/WP5_STRICT_C5_SLICE1_SPEC.md          : spec (new)
proofs/WP5_STRICT_C5_SLICE1_AUDIT.md         : этот файл (new)
```

НЕТ: изменения глобальной `_TRUSTED_BASE_BOUNDARY`, stage/status,
freeze-tag, `verified`-ID, Level 3/4 closure-документов. Другие теоремы
не тронуты.

## 2. N1 — diff и чистое дерево

- Lean-файл: композиция двух принятых exported refinement lemmas; сборка
  локально (`lake build kernel.Stage5PinnedNativeConformance`, exit 0,
  4607 jobs), без `sorry`/`admit`/`axiom`/`unsafe`.
- Python-блок вставлен перед `directed_rounding_value`; использует общий
  `_plain_stage5_native_attestation` и wire-константы Stage 5.
- Dispatch `check_certificate_by_trusted_base` расширен на новый claim
  (keyword-only `native_attestation`), остальные пути без изменений.
- `git diff --check` — exit 0.
- Python-код менялся → dev-venv обновлён копией двух файлов.
- Guard-тесты (три Stage 5 tripwire) обновлены явно: новый claim добавлен
  в точный stage5-список; identifier-ban `conformance` разрешён ровно для
  `kernel.stage5_pinned_native_conformance.v1`. Это осознанное расширение
  scope по owner-решению (ADR), не скрытое.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only`; теорем 173, proof files 166.
- Registry: 173 теоремы, новая — `external_hypotheses = []`, allowed
  axioms, `excluded_claims` = 7 (порядок = spec).
- Toolchain: 168 allowed claims.
- Docs: `--check` current. `PROOF_MODULES` (144) == workflow.
- Live checkers/claims: 191 / 191.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Stage5PinnedNativeConformance (локально) : exit 0 (4607 jobs)
focused unittest (5 модулей)    : Ran 237 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 5134 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

## 5. N5 — честность

- Claim ограничен pinned Linux x86_64 extracted kernel; attestation
  обязательна, digest/symbols/inputs/endpoints проверяются.
- `verified_compiled_kernel` снят только для этого claim; глобальная
  граница и все остальные теоремы по-прежнему его исключают.
- Real `double`, IEEE-754, fenv, libm, Cython, LLVM, overflow, NaN,
  non-Linux builds — non-claims.
- GATE-3 strict `BLOCKER`; GATE-4/GATE-5 strict не пройдены.
- НЕ заявлены: зелёность CI, Level 3 strict, Level 4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 173
proof files           : 166
toolchain claims      : 168
live checkers/claims  : 191 / 191
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze (не двигается)
Level 3/4 closure-docs: НЕ ТРОНУТЫ
GATE-3 strict         : BLOCKER (без изменений)
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI
```

Slice принят к push. Strict C5 closure — отдельным owner-решением после
evidence run. Level 3/4 не объявляются.
