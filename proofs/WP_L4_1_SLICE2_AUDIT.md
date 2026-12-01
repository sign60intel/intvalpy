# WP-L4-1 slice 2 — narrow audit (registration of the k-step core)

Дата: 2026-12-01.
Тип: технический replay тем же harness (не independent/human review).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), адаптирована к Level 4 slice.

## 1. Diff под аудитом

```text
intvalpy/kernel/proof_carrying.py  : claim/spec/checker/mappings/exports (+~120 строк)
intvalpy/kernel/__init__.py        : 3 экспорта
proofs/toolchain.json              : allowed_bound_claims 78 → 79
proofs/theorem_registry.json       : +1 theorem (84)
proofs/theorem_manifest.json       : перегенерация (только новая запись)
doc/src/proof_specs.rst            : перегенерация (новый раздел ядра)
test/test_theorem_manifest.py      : EXPECTED_CLAIMS +1, stage_six +1
test/test_solver_core_contracts.py : перечисления +1 claim/spec/checker
test/test_trusted_base.py          : ожидаемый набор claims +1
test/test_solver_preconditioning_iterate_core.py : +10 checker-тестов
proofs/WP_L4_1_SLICE2_SPEC.md      : spec (new)
```

Lean-код НЕ менялся (лемма из slice 1). НЕТ: новых Lean-файлов, `verified`,
status/stage, freeze-tag, fingerprint, non-claims, Windows, Level 4 wording.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефакты в diff не входят.
- Dev-окружение: scratch-venv переустановлен из текущего исходника
  (`--no-build-isolation --no-deps`) только для локального прогона; пины,
  `library_sha256`, ADR, attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest `--check` current; docs `--check` current.
- `bound_claim` нового theorem входит в `allowed_bound_claims` (иначе генератор
  отвергает: проверено правилом `test_generator_rejects_unregistered_bound_claim`).
- `external_hypotheses == []`, axioms — только стандартные три, `proof_file`
  отслеживается, `proof_sha256` совпадает с хешем файла.
- `test_bound_claims_are_registered_in_python_trusted_base`: новый claim в
  trusted base (102-й checker). Остальные наборы (101→102) обновлены только
  перечислениями, без ослаблений.
- Контракт CI: без изменений (модулей по-прежнему 46, матрица 2 ОС).

## 4. N4 — replay

```text
lake build IntvalpyKernel                          : success (18442 jobs, slice 1)
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_solver_preconditioning_iterate_core            : Ran 25 tests — OK
test_solver_core_contracts                          : Ran 114 tests — OK
test_theorem_manifest                               : Ran 23 tests — OK
test_trusted_base (+ исправление набора)            : зелёный в полном сьюте
test_proof_ci_workflow_contract                     : Ran 16 tests — OK
полный unittest (installed wheel, чистый cwd)      : Ran 3181 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`
(причина — скрэтч-двойник в `/tmp/opencode`, см. slice 1 audit).

## 5. N5 — честность сужения

Честная фиксация, что сужено, а что нет:

- Сужено: k-шаговое сжатие `C^k·x ∈ ±r^k·v` — было только Python-хелпером,
  стало зарегистрированным machine-checked ядром
  (`solver.core.preconditioning_weighted_iterate.v1`, theorem 84) с checker'ом
  в trusted base. Остаточный аналитический зазор назван явно:
  `gelfand_spectral_radius_formula` добавлен в excluded нового ядра рядом с
  `collatz_wielandt_spectral_theorem`.
- НЕ сужено: `solver.theorem.preconditioning_section_7_5.v1` — его
  `external_hypotheses` не тронуты. Их перепривязка к новому ядру — slice 3.
- НЕ заявлены: спектральный радиус, применимость, preservation, compiled
  conformance, Windows, Level 4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only (без изменений)
theorems / proof files: 84 / 81 (было 83; +1 запись, файлов столько же)
statement_sha256      : существующие без изменений
fingerprint           : без изменений (toolchain pin тот же; +1 claim в списке)
ORACLE_NON_CLAIMS     : 5; live external_hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 102 / 102 (было 101)
Level 3 closure-docs  : НЕ ТРОНУТЫ (SCOPED_COMPLETION_RECORD, GATE5, D6, D7,
                        COMPLETION_AUDIT, LEVEL3 — описывают границу Level 3)
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 2 принят в узком смысле: регистрация + checker + 10 checker-тестов +
обновлённые перечисления. Следующий шаг — slice 3 (перепривязка контракта
solver-теоремы к новому ядру), затем slice 4+ (Krawczyk). Level 4 не объявляется.
