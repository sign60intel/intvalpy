# WP-L4-1 slice 15 — registration of the refinement core (spec)

Дата: 2026-12-01.
Baseline: `c205a4d` (slice 14). Windows закрыт до финализации Level 4.
Настоящий slice регистрирует лемму slice 14 как machine-checked core
`kernel.family_hull_refinement_monotonicity.v1` (89-й theorem, kernel-неймспейс
как у sibling `family_hull_monotonicity`) и вводит её checker в trusted base
(107-й). Статус/стейдж/фриз/финпринт не меняются.

## 1. Что регистрируется

```text
theorem_id / bound_claim : kernel.family_hull_refinement_monotonicity.v1
theorem_name             : family_hull_refinement_monotonicity
proof_file               : kernel/FamilyHullMonotonicity.lean (без изменений кода)
trusted_axioms           : Classical.choice, propext, quot.sound
external_hypotheses      : [] (машинно-проверенным теоремам положен пустой список)
```

Excluded — зеркало sibling-ядра плюс явно названный остаточный зазор
(секвенциальная гарантия PSS/PPS — то, чего монотонность hull НЕ даёт):

```text
_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
    'solution_set_enclosure',
    'optimal_or_sharp_enclosure',
    'global_range_optimality',
    'sequential_subdivision_guarantee',
)
```

Python: `FAMILY_HULL_REFINEMENT_MONOTONICITY_CLAIM`, spec
(`checked_facts`: families_nonempty/assignment_covers/refinement_inclusions/
hull_nesting recomputed; `conclusion`: refinement_hull_nests_in_coarse_hull),
`check_family_hull_refinement_monotonicity_proof` (envelope + declared fields
+ `subdivision_refinement_hull_bound` + флаг `refinement_holds is True`),
входы в `solver_core_contract_facts`?? — НЕТ: это kernel-ядро, не solver core;
вход только в `_TRUSTED_BASE_CHECKERS` (как у sibling) и экспорты.
В `SOLVER_CONTRACT_CORE_CLAIMS` НЕ входит (там только solver.core.*).

## 2. Что slice 15 НЕ делает

- НЕ меняет контракты (перепривязка subdivision — slice 16).
- НЕ заявляет soundness ячеек, оптимальность PSS/PPS, секвенциальную гарантию,
  скорость сходимости, preservation, conformance.
- НЕ меняет status (`scoped_only`), stage (`stage6`), freeze-tag, fingerprint,
  `library_sha256`. НЕ трогает Level 3 closure-документы.
- НЕ открывает Windows. НЕ объявляет Level 4.

## 3. Тесты

- `test_theorem_manifest.py`: `EXPECTED_CLAIMS` +1; algebraic spec-match
  (+1 запись; registry excluded обязан совпасть как множество — учтено).
- `test_trusted_base.py`: ожидаемый набор +1.
- `test_solver_core_contracts.py`: НЕ трогается (не solver core).
- `test_solver_subdivision_refinement_core.py`: +checker-тесты (валидный
  сертификат, подмены assignment/флага/хеша/версии/claim, детерминизм).
- Проверка экспортов kernel-символов: где sibling покрыт тестами на symbols —
  добавить рядом (выявит прогон).
- Контракт CI: без изменений (51 модуль).
- Ожидаемо: manifest/docs `--check` current после перегенерации;
  полный сьют зелёный; счётчики 89 theorem / 107 checker.
