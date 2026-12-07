# C4-strict slice 23 — reversed mixed-sign multiplication negative (spec)

Дата: 2026-12-08.
Baseline: `0c3858c` (C4-strict slice 22 зелёный на 3 ОС с первой попытки).
Двадцать третий slice строгого пути C4: outward для точного отрицательного
произведения обратной ориентации — левый positive (`sign = false`, бинад
`E1`), правый negative (`sign = true`, бинад `E2`, возможно `E2 ≠ E1`) —
с проверенным выходным бинадом F. Зеркало slice 21: тот же знаковый мост
(паттерн доказательства slice 11) поверх того же cross-binade
multiplication-ядра (slice 13), но `decodeSigned`-леммы применены к
противоположным операндам.

## 1. Что уже есть (измерено, не предполагается)

- Slice 21: mixed-sign multiplication negative левой ориентации
  (left negative, right positive) в разных бинадах.
- Slice 22: mixed-sign division negative левой ориентации; завершил
  mixed-sign x-binade семейство четырёх операций левой ориентации.
- Slice 13: cross-binade multiplication (E1/E2/F, positive*positive).

**Не доказано**: reversed-ориентация division/subtraction/addition,
nonpositive cross-binade mixed-sign суммы, automatic policy F, связь с
реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64CrossBinadeMixedSignMultiplicationReversedNegative.lean`
(мост slice 21 с переставленными леммами, ядро — slice 13):

```text
theorem binary64_cross_binade_mixed_sign_multiplication_reversed_negative_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045,
    left.sign = false, right.sign = true,
    left.exponent = E1, right.exponent = E2,
    mantissas < 2^52,
    0 ≤ scaledMantissa F (mL * mR) ≤ 2^52 − 1
────────────────────────────────────────────────────────────
decodeSigned negCeil ≤ decodeSigned left * decodeSigned right ≤ decodeSigned negFloor
```

где `negCeil`/`negFloor` — те же sign-flipped контейнеры.
Отличие от slice 21 только в двух леммах
(`hleft` через `decodeSigned_of_sign_false`,
`hright` через `decodeSigned_of_sign_true`) и финале
(`mL * (-mR) = -(mL*mR)` через `ring`).
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_CROSS_BINADE_MIXED_SIGN_MULTIPLICATION_REVERSED_NEGATIVE_CLAIM =
  'kernel.binary64_cross_binade_mixed_sign_multiplication_reversed_negative.v1'`.
- Spec: 22 checked facts; новые имена знаковых фактов —
  `left_sign_positive` / `right_sign_negative`
  (впервые в проекте: все прошлые mixed-sign контракты фиксировали
  left negative / right positive).
- Facts: левый — positive shape (`left_signed = left_decoded`), правый —
  negative shape (`right_signed = −right_decoded`); контейнеры —
  negative shape (sign-flipped); `magnitude_product = mL * mR`;
  `product = left_signed * right_signed`; `down_signed = −ceil`,
  `up_signed = −floor`; `product_negative_holds` — строгим `< 0`.
- Checker: positive шейп для left, negative для right/containers;
  trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 130
  (`excluded_claims` = 39, канонический набор; в `formal_statement`
  явно исключена left-negative ориентация slice 21).
- `proofs/toolchain.json`: +1 allowed claim, 124 → 125.
- `proofs/lakefile.toml`: root
  `kernel.Binary64CrossBinadeMixedSignMultiplicationReversedNegative`.
- manifest (123 proof files, 130 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_cross_binade_mixed_sign_multiplication_reversed_negative_core.py`
(19 тестов): сгенерирован из теста slice 21 программной заменой с
проверкой уникальности каждой подстановки; знаки входов зеркальные
(left positive, right negative), магнитуды и F те же (базовый кейс F=17);
мутации: negative left / positive right обязаны reject'иться шейпами.
19/19 с первого запуска, без no-op подмен (базовый кейс даёт произведение
`-2^-1006`, не круглое).

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: reversed
  division/subtraction/addition, nonpositive cross-binade mixed-sign
  суммы, automatic policy F, связь с реальным `double` (WP-5, C5 strict
  `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–22, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Кандидаты: reversed division (симметрия slice 22), reversed
subtraction/addition, nonpositive cross-binade mixed-sign суммы, либо
фиксация остатка C4 strict. Level 3/4 не объявляется без отдельного
решения владельца.
