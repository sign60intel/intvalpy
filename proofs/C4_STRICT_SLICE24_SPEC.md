# C4-strict slice 24 — reversed mixed-sign division negative (spec)

Дата: 2026-12-08.
Baseline: `e141018` (C4-strict slice 23 зелёный на 3 ОС с первой попытки).
Двадцать четвёртый slice строгого пути C4: outward для точного
отрицательного частного обратной ориентации — левый positive
(`sign = false`, бинад `E1`), правый negative (`sign = true`, бинад
`E2`, возможно `E2 ≠ E1`) — с проверенным выходным бинадом F. Зеркало
slice 22: тот же знаковый мост поверх того же cross-binade division-ядра
(slice 14), но `decodeSigned`-леммы применены к противоположным
операндам. Этим завершается reversed-ориентация для mul/div
(slices 23–24) и всё mixed-sign mul/div-покрытие обеих ориентаций
(slices 21–24).

## 1. Что уже есть (измерено, не предполагается)

- Slice 22: mixed-sign division negative левой ориентации
  (left negative, right positive) в разных бинадах.
- Slice 23: reversed mixed-sign multiplication negative.
- Slice 14: cross-binade division (E1/E2/F, positive/positive,
  scaled-диапазон, прямой вызов 3b).

**Не доказано**: reversed-ориентация addition/subtraction,
nonpositive cross-binade mixed-sign суммы, automatic policy F, связь с
реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64CrossBinadeMixedSignDivisionReversedNegative.lean`
(мост slice 22 с переставленными леммами, ядро — slice 14):

```text
theorem binary64_cross_binade_mixed_sign_division_reversed_negative_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045,
    left.sign = false, right.sign = true,
    left.exponent = E1, right.exponent = E2,
    mantissas < 2^52,
    0 ≤ scaledMantissa F (mL / mR) ≤ 2^52 − 1
────────────────────────────────────────────────────────────
decodeSigned negCeil ≤ decodeSigned left / decodeSigned right ≤ decodeSigned negFloor
```

Правая магнитуда — positive normal decode, значит ненулевая (как в
slice 14/22). Финал — `neg_le_neg` через
`mL / (-mR) = -(mL/mR)` (`ring` закрывает деление на атом).
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_CROSS_BINADE_MIXED_SIGN_DIVISION_REVERSED_NEGATIVE_CLAIM =
  'kernel.binary64_cross_binade_mixed_sign_division_reversed_negative.v1'`.
- Spec: 22 checked facts с `left_sign_positive` / `right_sign_negative`
  (второй контракт с такой ориентацией после slice 23).
- Facts: левый — positive shape, правый — negative shape; контейнеры —
  negative shape (sign-flipped); `magnitude_quotient = mL / mR`;
  `quotient = left_signed / right_signed`; `down_signed = −ceil`,
  `up_signed = −floor`; `quotient_negative_holds` — строгим `< 0`.
- Checker: positive шейп для left, negative для right/containers;
  trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 131
  (`excluded_claims` = 39, канонический набор; в `formal_statement`
  явно исключены left-negative ориентация slice 22 и
  addition/subtraction/multiplication).
- `proofs/toolchain.json`: +1 allowed claim, 125 → 126.
- `proofs/lakefile.toml`: root
  `kernel.Binary64CrossBinadeMixedSignDivisionReversedNegative`.
- manifest (124 proof files, 131 теорема) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_cross_binade_mixed_sign_division_reversed_negative_core.py`
(19 тестов): сгенерирован из теста slice 22 скриптом с assert'ами
уникальности; знаки входов зеркальные, магнитуды и F те же (базовый кейс
F=1022, частное `-1/2`); подмены endpoint/quotient сразу `-1/3` с
комментариями (урок slice 22 — `-1/2` был бы no-op). 19/19 с первого
запуска.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: reversed
  addition/subtraction, nonpositive cross-binade mixed-sign суммы,
  automatic policy F, связь с реальным `double` (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–23, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Mixed-sign mul/div обеих ориентаций завершены (slices 21–24).
Кандидаты: reversed addition/subtraction, nonpositive cross-binade
mixed-sign суммы, либо фиксация остатка C4 strict. Level 3/4 не
объявляется без отдельного решения владельца.
