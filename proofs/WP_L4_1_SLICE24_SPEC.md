# WP-L4-1 slice 24 — completion gap-fillers (spec)

Дата: 2026-12-01.
Baseline: `118476c` (LEVEL4_PLAN sync). Windows закрыт до финализации Level 4.
Настоящий slice — точечное закрытие двух пробелов, найденных при подготовке
WP-L4-2 completion review. Новой функциональности нет; production-код не
тронут (только тесты). Lean/registry/toolchain/manifest НЕ меняются.

## 1. Что закрывается

1. **Toolchain-tamper тест.** План WP-L4-2 требует негативный тест на
   «несовместимый toolchain»; checker-версия покрыта
   (`test_incompatible_base_checker_version`), а подмена toolchain-файлов —
   нет. Добавлен `test_check_rejects_tampered_toolchain`: порча
   `mathlib_rev` в копии proofs-дерева → `check_manifest` возвращает False.
   Используется существующий `_temporary_root` harness; паттерн — как у
   соседних tamper-тестов.
2. **Krawczyk missing-base тест.** Покрытие missing-base было 7/8
   (Preconditioning, Oettli, Rohn, Jansson, Subdivision, FormalAE inner,
   FormalAE maximality — есть; Krawczyk — нет). Добавлен зеркальный тест;
   заодно восстановлен случайно затёртый при вставке
   `test_applicable_witness_yields_certified_contract` (тело теста уцелело
   как часть нового — замечено при ревью диффа, обе версии на месте,
   дублирующийся assert убран).

Оба — чистые добавления тестов; production-код не меняется.

## 2. Что slice НЕ делает

- НЕ меняет production-код, Lean, registry (89), toolchain, manifest,
  status/stage, freeze-tag, fingerprint, docs, CI-матрицу.
- НЕ заявляет ничего нового; Level 3/4 статусы не трогает.
- НЕ открывает Windows.

## 3. Ожидаемо

- 2 новых теста в существующих файлах (без новых CI-модулей).
- Полный сьют зелёный (состав 89/107 не меняется).
