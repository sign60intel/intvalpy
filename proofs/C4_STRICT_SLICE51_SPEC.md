# C4-strict slice 51 — automatic-binade neg/neg addition (spec)

Дата: 2026-12-09.
Baseline: `9d69b75` (slice 50, CI 3/3 — без отклонений).
Первый slice нового семейства auto neg/neg: оба операнда negative,
`(−mL) + (−mR) = −(mL + mR) < 0` — результат всегда отрицательный,
контейнеры sign-flipped order-swapped (down = negated ceil, up = negated
floor). Зеркало сл. 36 без `output_exponent`-witness'а (схема derived-F
сл. 41).

## 1. Что уже есть (измерено, не предполагается)

- Slice 36: cross-binade neg/neg addition, witnessed F (21 checked
  fact — без positive/nonpositive-флага, т.к. знак безусловный; те же
  CASES) — шаблон Python/теста. Важное отличие от mixed-sign шаблонов:
  `components()` берёт F параметром (не loop), CASES — 5-ки
  `(le, re, F, lm, rm)`; в сл. 51 F выводится loop'ом (проверено: loop
  воспроизводит witnessed-F на всех 4 CASES).
- Slices 41–50: mixed-sign auto-binade закрыто 10/10.
- Slices 36–40: cross-binade neg/neg pointwise (add/neg-sub/neg-neg-sub/
  neg-neg-mul/neg-neg-div).
- Accepted positive-normal outward rounding core — Lean-ядро (через сл. 36).

**Не доказано**: auto neg/neg sub/mul/div, automatic *policy* выбора F
сверх checked range, связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64AutomaticBinadeNegativeAddition.lean`
(теорема `binary64_automatic_binade_negative_addition_outward`;
финал — прямое применение сл.-36 ядра со всеми гипотезами; контейнеры —
его `crossBinadeNegAddDownBits/UpBits`):

```text
theorem binary64_automatic_binade_negative_addition_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = true, right.sign = true,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (mL + mR) ≤ 2^52 − 1
────────────────────────────────────────────
−ceilPos(F, mL+mR) ≤ (−mL) + (−mR) ≤ −floorPos(F, mL+mR)   (negative контейнеры)
```

Это точный аналог пары сл. 10/15: на уровне Lean — restatement
принятого ядра (сл. 36), derived-F живёт в чекере. Дублирование def'ов
контейнеров не потребовалось — переиспользованы сл.-36 определения
через импорт.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_AUTOMATIC_BINADE_NEGATIVE_ADDITION_CLAIM =
  'kernel.binary64_automatic_binade_negative_addition.v1'`.
- Spec: 22 checked facts (21 сл.-36 + `output_exponent_consistent`);
  F выводится из `down_bits[0]`; `down_magnitude`/`up_magnitude`
  (с neg-сверкой в чекере, как в сл. 36) сохранены.
- Checker: negative шейпы всех битов; trusted-base, экспорт.
- Non-claims: канон-39 побайтово (равенство телу сл. 33 проверено
  программно в генераторе).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 158 (после
  `cross_binade_negative_addition`).
- `proofs/toolchain.json`: +1 allowed claim, 152 → 153.
- `proofs/lakefile.toml`: root
  `kernel.Binary64AutomaticBinadeNegativeAddition`.
- manifest (151 proof file, 158 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_automatic_binade_negative_addition_core.py`
(20 тестов): сгенерирован из теста сл. 36 скриптом; `components()` с
F-loop (как в mixed-sign auto-тестах), CASES — 4-ки (witnessed F
совпадает с loop-F — проверено программно до генерации);
`test_positive_container_sign_is_rejected` сохранён; добавлен
`test_output_exponent_must_be_consistent`.
20/20 со второго прогона (первый выявил неубранную ссылку на удалённый
witness-параметр в теле payload — исправлено в генераторе,
перегенерировано, 20/20).

### Процессная находка (scope-инцидент, без последствий)

При генерации Python-блока первичный scope [slice36, slice37) оказался
неконтигуальным: между блоками сл. 36 и сл. 37 лежат блоки сл. 11 и
сл. 12. Guard-ассёрт (`count == 1` для witness-строки) сработал,
вставка остановлена до записи; scope сужен до [slice36, slice11),
проверен ассёртами (контигуальность + неизменность границ), вставка
выполнена чисто (323+/0-). Сlices 11/12 не тронуты.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: auto
  neg/neg sub/mul/div, automatic policy F, связь с реальным `double`
  (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–50, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.
- НЕ меняет семантику сл. 36: witnessed-вариант остаётся отдельным
  клеймом и тестом.

## 4. Дальнейший шаг (после зелёного CI)

Кандидат slice-52: auto neg/neg subtraction — scope требует изучения
(сл. 37/38 покрывают разные ориентации/знаки; какой зеркалить — на
решение владельца). Level 3/4 не объявляется без отдельного решения
владельца.
