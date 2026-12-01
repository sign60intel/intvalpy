# WP-L4-1 slice 13 — rebinding the Rohn contract (spec)

Дата: 2026-12-01.
Baseline: `7248a69` (slice 12). Windows закрыт до финализации Level 4.
Настоящий slice привязывает контракт
`solver.theorem.oettli_section_9_1_orthant_cell_feasibility.v1` к ядру slice 12.
Lean/registry/toolchain/manifest НЕ меняются (88/81, `stage6`/`scoped_only`,
fingerprint прежний).

## 1. Канонический instance

Базовое Rohn-доказательство с `witness.kind == 'infeasible'` несёт
элиминационный trace; первый комбинированный шаг trace — это в точности один
шаг Фурье–Моцкина над двумя текущими ограничениями. Linkage берёт этот первый
шаг из base exact данных (частичный replay до первой комбинации через тот же
`_eliminated_row`) и проверяет его ЗАРЕГИСТРИРОВАННЫМ checker'ом
`check_fourier_motzkin_step_soundness_core_proof` через сконструированный
in-memory сертификат (claim/spec/хеш — как у настоящего). Перепроверяется тем
самым: знаки пивота, точное совпадение derived row/bound, флаг. Формулы
базового replay и зарегистрированного checker'а обязаны совпасть — в этом и
состоит привязка (единый источник истины вместо двух дубликатов).

Проверяется только ПЕРВЫЙ комбинированный шаг: он уже доказывает согласие
формул; остальные шаги используют ту же формулу. Trace без комбинированных
операций (пустой trace, только carry, изначальное противоречие) — linkage
неприменим, пропуск без ошибок.

## 1b. Gating

Linkage проверяется ТОЛЬКО когда base принят (`is_valid and claim_holds`) И
`witness.kind == 'infeasible'`. Point-witness контракты (feasible-ячейки) не
содержат элиминации — гипотезы леммы нет, пропуск без ошибок, контракт
остаётся валидным. Безусловное требование ломало бы feasible-кейсы.

## 2. Что меняется

`_SOLVER_THEOREM_SPECS[ORTHANT_CELL_THEOREM_CLAIM]`:

```text
checked_facts += 'fm_step_soundness_linkage_recomputed'   (3 → 4 факта)
```

Новые REQUIRED inputs контракта (только этот claim):

```text
fm_step_linkage : must be True
```

Builder `rohn_cell_feasibility_theorem_certificate(base_certificate)` —
сигнатура НЕ меняется, linkage-флаг auto-included.

Checker (ветка только этого claim после base-верификации, при выполнении
гейта §1b):

1. `fm_step_linkage is True`, иначе ошибка;
2. частичный replay trace до первой комбинации; нет комбинации — пропуск;
3. сконструировать step-сертификат (upper/lower/bounds/pivot/derived/flag
   из base exact данных, строки — точные `str(Fraction)`);
4. прогнать зарегистрированным checker'ом; ошибки — в отчёт.

Шаг, бокс и derived выводятся из base и сверяются checker'ом; подменить
отображение через inputs нельзя (только флаг).

## 3. Что slice 13 НЕ делает

- НЕ меняет `external_hypotheses` (остаются 2) и `excluded_claims`:
  Oettli-характеризация ортанта и soundness элиминации как целого остаются
  external. Сужено — только одношаговая soundness (уже slice 12).
- НЕ заявляет extremal hull Рона, глобальность, полноту перечисления, LP,
  preservation, conformance.
- НЕ меняет Lean, registry (88), toolchain, manifest, status/stage,
  freeze-tag, fingerprint, `library_sha256`.
- НЕ меняет остальные 7 контрактов. НЕ трогает Level 3 closure-документы.
- НЕ открывает Windows. НЕ объявляет Level 4.

## 4. Совместимость

Старые сертификаты без linkage-входа новый checker отвергает. Все живые вызовы
идут через обновлённый builder (сигнатура та же), тесты строят свежие
сертификаты и адаптируются автоматически.

## 5. Тесты

- `RohnCellFeasibilityTheoremContracts`: canonical inputs (flag True); новый
  факт в checked_facts; feasible-контракт — пропуск linkage без ошибок;
  infeasible-контракт — linkage проверен (valid+holds);
  подмены flag/отсутствие (с пересчётом хеша) → reject.
- Остальное без изменений; контракт CI — без изменений (50 модулей).
- Ожидаемо: docs `--check` current после перегенерации (состав 88/81 не менялся);
  полный сьют зелёный.
