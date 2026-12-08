# C4-strict slice 32 — same-binade reversed mixed division negative (spec)

Дата: 2026-12-08.
Baseline: `880efe6` (C4-strict slice 31 зелёный на 3 ОС с первой попытки).
Тридцать второй slice строгого пути C4: outward для точного
отрицательного частного в одном бинаде обратной ориентации — левый
positive (`sign = false`), правый negative (`sign = true`), общий
экспонент `E` — с проверенным выходным бинадом F и shift-свидетелем
`F + k = 1023`. Зеркало slice 31: `mL / (−mR) = −(mL/mR) < 0`, мост поверх
того же positive-normal division-ядра (slice 3c4) с теми же sign-flipped
order-swapped контейнерами. Завершает same-binade mixed-sign division
обеих ориентаций (slices 31–32) и всё семейство same-binade mixed
mul/div (slices 29–32).

## 1. Что уже есть (измерено, не предполагается)

- Slice 31: same-binade left-negative mixed division (k-relation
  `F + k = 1023`, `mixedDivDown/UpBits`, `quotient_negative_holds`).
- Ревизия остатка C4: same-binade mixed div reversed — открыто;
  slice 32 закрывает.

**Не доказано**: same-binade reversed addition, negative differences
позитивов, cross-binade neg/neg, automatic policy F, связь с реальным
`double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64MixedSignDivisionReversedNegative.lean`
(структура slice 31 с переставленными леммами; новые имена дефов
`mixedDivRevDown/UpBits` + decode-леммы — без коллизий со slice 31):

```text
theorem binary64_mixed_sign_division_reversed_negative_outward
    (E F k : Nat) (left right : Bits),
    1 ≤ E ≤ 2044, 1 ≤ F ≤ 2045, F + k = 1023,
    left.sign = false, right.sign = true,
    exponents = E, 2^52 ≤ 2^(52+k)·(2^52+mL)/(2^52+mR) ≤ 2^53 − 1
────────────────────────────────────────────────────────────
decodeSigned negUp ≤ decodeSigned left / decodeSigned right ≤ decodeSigned negDown
```

Делитель ненулевой структурно. Финал — `mL / −mR = −(mL/mR)` (`ring`) +
`neg_le_neg`. Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой
попытки (4611 jobs).

### Python

- `BINARY64_MIXED_SIGN_DIVISION_REVERSED_NEGATIVE_CLAIM =
  'kernel.binary64_mixed_sign_division_reversed_negative.v1'`.
- Spec: 24 checked facts (зеркало slice 31: `left_sign_positive` /
  `right_sign_negative`, `quotient_negative_holds`).
- Facts/checker: positive шейп left, negative шейпы right/containers;
  scaled от magnitude-частного; mantissa-guard slice 5 сохранён;
  trusted-base, экспорт. Non-claims — канон-39 побайтово.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 139.
- `proofs/toolchain.json`: +1 allowed claim, 133 → 134.
- `proofs/lakefile.toml`: root
  `kernel.Binary64MixedSignDivisionReversedNegative`.
- manifest (132 proof files, 139 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_mixed_sign_division_reversed_negative_core.py`
(21 тест): сгенерирован из теста slice 31 скриптом с зеркальными
знаками; CASES те же (k-relation от знаков не зависит). 21/21 с первого
запуска (генерация прошла чисто — уроки применены заранее).

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: same-binade
  reversed addition, negative differences позитивов, cross-binade
  neg/neg, automatic policy F, связь с реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–31, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Same-binade mixed mul/div обеих ориентаций завершены (slices 29–32).
Кандидаты: same-binade reversed addition, negative differences
позитивов, cross-binade neg/neg. Level 3/4 не объявляется без отдельного
решения владельца.
