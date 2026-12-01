# WP-L4-1 slice 9 — narrow audit (Oettli batch core)

Дата: 2026-12-01.
Тип: технический replay тем же harness (не independent/human review).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), аналог slice 1/4/6 для Oettli.

## 1. Diff под аудитом

```text
proofs/kernel/OettliCore.lean           : OettliWitnessPoint + oettli_united_residual_batch
                                          (разбор гипотез + применение one-point леммы)
intvalpy/kernel/proof_carrying.py       : oettli_batch_residual_bound (pure helper)
intvalpy/kernel/__init__.py            : 1 экспорт
test/test_solver_oettli_batch_core.py  : new, 15 тестов
.github/workflows/proof.yml            : +1 модуль (стало 49)
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1
proofs/theorem_manifest.json           : только дайджест OettliCore.lean
doc/src/proof_specs.rst                : перегенерация (состав тот же, 86/81)
proofs/WP_L4_1_SLICE9_SPEC.md          : spec (new)
```

НЕТ: новых theorem/claim ID, registry (86), toolchain, status/stage,
freeze-tag, fingerprint, spec/checker/контрактов, Windows, Level 4 wording.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефакты в diff не входят.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest `--check` current после перегенерации (только sha OettliCore.lean;
  statement hashes, состав 86/81 без изменений). По пути поправлен порядок
  аргументов вызова one-point леммы (`b`/`bp` — компилятор отклонил перестановку).
- Docs `--check` current. Контракт-тест — точное равенство (49 модулей,
  один unittest-вызов, матрица 2 ОС, Windows deferred).

## 4. N4 — replay

```text
lake build IntvalpyKernel                          : success (18442 jobs)
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_solver_oettli_batch_core                       : Ran 15 tests — OK
test_proof_ci_workflow_contract                     : Ran 16 tests — OK
полный unittest (installed wheel, чистый cwd)      : Ran 3256 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`.

## 5. N5 — честность

Лемма и helper доказывают/проверяют только batch-необходимость (поточечные
неравенства по всем строкам всех кандидатов). НЕ заявлены: достаточность
Oettli, построение возмущённой системы, LP-верификация, ненулевые допуски,
preservation, conformance. Поведение `str`-подкласса tolerance зафиксировано
как есть (наследует `_fraction`: парсится по значению); строгая дисциплина
применена к контейнерам и `int` (`steps`-аналог здесь — tolerance/points).
Регистрация леммы — slice 10, перепривязка Oettli-контракта — slice 11.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 86 / proof files 81
statement_sha256      : без изменений
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 104 / 104 (без изменений)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 9 принят в узком смысле. Следующие шаги — slice 10 (регистрация
batch-ядра) и slice 11 (перепривязка Oettli-контракта). Level 4 не объявляется.
