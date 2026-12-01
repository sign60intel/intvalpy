# WP-L4-1 slice 4 — narrow audit (Krawczyk n-step iteration)

Дата: 2026-12-01.
Тип: технический replay тем же harness (не independent/human review).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), адаптирована к Level 4 slice.
Аналог slice 1 для Krawczyk: лемма + helper + тесты + CI, без регистрации.

## 1. Diff под аудитом

```text
proofs/kernel/SolverContractCore.lean   : applyBoxPow + krawczyk_iteration_nsteps
                                          (индукция через applyBox_inclusion_isotone)
intvalpy/kernel/proof_carrying.py       : krawczyk_nstep_nesting_bound (pure helper)
intvalpy/kernel/__init__.py            : 1 экспорт
test/test_solver_krawczyk_nstep_core.py : new, 13 тестов
.github/workflows/proof.yml            : +1 модуль (стало 47)
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1
proofs/theorem_manifest.json           : только дайджест SolverContractCore.lean
doc/src/proof_specs.rst                : перегенерация (тот же состав 84)
proofs/WP_L4_1_SLICE4_SPEC.md          : spec (new)
```

НЕТ: новых theorem/claim ID, registry (84), toolchain, status/stage, freeze-tag,
fingerprint, non-claims, spec/checker/контрактов, Windows, Level 4 wording.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефакты в diff не входят.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest `--check` current после перегенерации (только sha файла + 3
  proof_sha256 теорем из него; statement hashes, состав 84/81 без изменений).
- Docs `--check` current. Контракт-тест — точное равенство (47 модулей,
  один unittest-вызов, матрица 2 ОС, Windows deferred).

## 4. N4 — replay

```text
lake build IntvalpyKernel                          : success (18442 jobs)
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_solver_krawczyk_nstep_core                     : Ran 13 tests — OK
test_proof_ci_workflow_contract                     : Ran 16 tests — OK
полный unittest (installed wheel, чистый cwd)      : Ran 3200 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`.

## 5. N5 — честность

Лемма и helper доказывают/проверяют только вложенность consecutive итератов
без количественной скорости. НЕ заявлены: существование неподвижной точки,
скорость сходимости, enclosure истинного якобиана, compiled conformance.
Fixed-point theorem остаётся external — как в one-step ядре. Регистрация
леммы и перепривязка Krawczyk-контракта — slice 5–6, не настоящий slice.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 84 / proof files 81
statement_sha256      : без изменений
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 102 / 102 (без изменений)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 4 принят в узком смысле. Следующие шаги — slice 5 (регистрация
n-step ядра) и slice 6 (перепривязка Krawczyk-контракта). Level 4 не объявляется.
