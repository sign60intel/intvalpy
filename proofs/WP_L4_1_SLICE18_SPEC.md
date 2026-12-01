# WP-L4-1 slice 18 — rebinding the formal AE contracts (spec)

Дата: 2026-12-01.
Baseline: `0d59f39` (slice 17). Windows закрыт до финализации Level 4.
Настоящий slice привязывает ОБА контракта formal AE —
`solver.theorem.formal_ae_inner.v1` и
`solver.theorem.formal_ae_maximality.v1` (общий base checker) —
к зарегистрированному ядру `solver.core.formal_ae_residual_columns.v1`.
Lean/registry/toolchain/manifest НЕ меняются (89/81, `stage6`/`scoped_only`,
fingerprint прежний).

## 1. Канонический linkage

Оба контракта делят base checker `check_formal_ae_proof` и его факты
`formal_ae_proof_facts`. Linkage строит in-memory сертификат ядра из base
exact данных (характеристическая система, решение, произведения, невязки по
формуле ядра, теги столбцов, флаги — всё из `formal_ae_proof_facts`) и
прогоняет его ЗАРЕГИСТРИРОВАННЫМ checker'ом `check_formal_ae_core_proof`.
Сверяются две независимые реализации классификации столбцов: inline-логика
facts-builder'а против `_formal_ae_core_column_tag` ядра (те же теоремы
`classifyColumn_*_iff` с разных сторон). Расхождение означало бы баг —
checker вправе остановить контракт.

Проверяется только отсутствие ошибок sub-проверки, а не её `claim_holds`:
флаги maximality относятся к выводу контракта, а не к пересчёту.
Соответствие `t = m+mid(p)` здесь не нужно — всё выводится из фактов.

## 1b. Gating

Linkage проверяется ТОЛЬКО когда base принят (`is_valid and claim_holds`) И
`tolerance == 0` (ядро — строго нулевого допуска; base в принципе допускает
ненулевой). Иначе — пропуск без ошибок. Kind-гейта нет: ядро работает с
характеристическими эндпоинтами напрямую.

## 2. Что меняется

Оба `_SOLVER_THEOREM_SPECS[...]`:

```text
inner:       checked_facts += 'formal_ae_core_linkage_recomputed'   (4 → 5 фактов)
maximality:  checked_facts += 'formal_ae_core_linkage_recomputed'   (5 → 6 фактов)
```

Новые REQUIRED inputs обоих контрактов:

```text
formal_ae_core_linkage : must be True
```

Builders `formal_ae_inner_theorem_certificate` /
`formal_ae_maximality_theorem_certificate` — сигнатуры НЕ меняются,
linkage-флаг auto-included.

Checker (ветки обоих claim'ов после base-верификации, при выполнении гейта):

1. `formal_ae_core_linkage is True`, иначе ошибка;
2. `facts = formal_ae_proof_facts(base_inputs)`; tolerance фактов обязан быть 0,
   иначе пропуск;
3. core inputs из facts (системы, решение, произведения, невязки по формуле
   ядра, теги, флаги) + spec-поля;
4. сконструированный in-memory сертификат — через зарегистрированный checker;
   успех = отсутствие ошибок sub-проверки.

## 3. Что slice 18 НЕ делает

- НЕ меняет `external_hypotheses` (у каждого свои 2) и `excluded_claims`:
  AE-характеризация, Kaucher-арифметика, теорема 11.4.2 остаются external.
- НЕ заявляет maximality, inclusion, LP/FE-корректность, preservation,
  conformance.
- НЕ меняет Lean, registry (89), toolchain, manifest, status/stage,
  freeze-tag, fingerprint, `library_sha256`.
- НЕ меняет остальные 6 контрактов. НЕ трогает Level 3 closure-документы.
- НЕ открывает Windows. НЕ объявляет Level 4.

## 4. Совместимость

Старые сертификаты без linkage-входа новый checker отвергает. Все живые вызовы
идут через обновлённые builders (сигнатуры те же), тесты строят свежие
сертификаты и адаптируются автоматически.

## 5. Тесты

- `FormalAEInnerTheoremContracts` + maximality-класс: canonical inputs
  (flag True); новый факт в checked_facts; подмены flag/отсутствие (с
  пересчётом хеша) → reject; tolerance-распределение — без linkage-ошибок.
- Остальное без изменений; контракт CI — без изменений (52 модуля).
- Ожидаемо: docs `--check` current после перегенерации (состав 89/81 не менялся);
  полный сьют зелёный.
