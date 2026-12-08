# C4-strict slice 25 — reversed mixed-sign subtraction positive (spec)

Дата: 2026-12-08.
Baseline: `b443ab2` (C4-strict slice 24 зелёный на 3 ОС с первой попытки).
Двадцать пятый slice строгого пути C4: outward для точной положительной
разности обратной ориентации — левый positive (`sign = false`, бинад
`E1`), правый negative (`sign = true`, бинад `E2`, возможно `E2 ≠ E1`) —
с проверенным выходным бинадом F. Зеркало slice 19: тот же мост поверх
того же cross-binade addition-ядра (slice 10), но знаки операндов
переставлены: `mL − (−mR) = mL + mR > 0`, контейнеры — positive
floor/ceil без sign flip.

## 1. Что уже есть (измерено, не предполагается)

- Slice 19: mixed-sign addition positive левой ориентации
  ((-mL) + mR, ядро — slice-12 subtraction).
- Slice 9: то же утверждение в одном бинаде (left positive, right
  negative → сумма магнитуд, `sub_neg_eq_add`).
- Slice 10: cross-binade addition (E1/E2/F, positive+positive).

**Не доказано**: nonpositive cross-binade mixed-sign суммы/разности,
reversed-ориентация addition (left positive, right negative →
`mL + (−mR)`, знак зависит от порядка), automatic policy F, связь с
реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64CrossBinadeMixedSignSubtractionReversedPositive.lean`
(мост slice 19 с переставленными леммами, ядро — slice 10):

```text
theorem binary64_cross_binade_mixed_sign_subtraction_reversed_positive_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045,
    left.sign = false, right.sign = true,
    left.exponent = E1, right.exponent = E2,
    mantissas < 2^52,
    0 ≤ scaledMantissa F (mL + mR) ≤ 2^52 − 1
────────────────────────────────────────────────────────────
decodeSigned posDown ≤ decodeSigned left − decodeSigned right ≤ decodeSigned posUp
```

Доказательство: stripped-копии, `hleft` через `of_sign_false`,
`hright` через `of_sign_true`, вызов
`binary64_cross_binade_addition_outward E1 E2 F` на паре
`(leftPos, rightPos)`, контейнеры — positive (`of_sign_false` + `rfl`),
финал — `rw [hleft, hright, hdown_eq, hup_eq, sub_neg_eq_add]` +
`linarith [hlo/hhi]` по образцу slice 19.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_CROSS_BINADE_MIXED_SIGN_SUBTRACTION_REVERSED_POSITIVE_CLAIM =
  'kernel.binary64_cross_binade_mixed_sign_subtraction_reversed_positive.v1'`.
- Spec: 22 checked facts (зеркало slice 19: `difference_*` вместо
  `sum_*`, `left_sign_positive` / `right_sign_negative`,
  `difference_positive_holds` — строгим рациональным `0 <`,
  `outward_subtraction_holds`).
- Facts: левый — positive shape, правый — negative shape; контейнеры —
  positive shape (без flip); `difference = left_signed − right_signed`;
  scaled от разности напрямую (положительна структурно);
  `down = floor`, `up = ceil`; `difference_positive_holds` структурна
  (`mL + mR > 0` при любых валидных входах) — nonpositive-тест не нужен,
  в отличие от slice 19, где положительность зависела от порядка.
- Checker: positive шейпы для left/down/up, negative для right;
  trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 132
  (`excluded_claims` = 39, канонический набор; в `formal_statement`
  явно исключены nonpositive-кейс и left-negative ориентация).
- `proofs/toolchain.json`: +1 allowed claim, 126 → 127.
- `proofs/lakefile.toml`: root
  `kernel.Binary64CrossBinadeMixedSignSubtractionReversedPositive`.
- manifest (125 proof files, 132 теоремы) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_cross_binade_mixed_sign_subtraction_reversed_positive_core.py`
(19 тестов): сгенерирован из теста slice 19 скриптом с assert'ами
уникальности; знаки входов зеркальные; базовый кейс `(520,521,0,0)`
даёт F=521, разность `3·2^-503` (не круглая — no-op ловушек нет);
подмены `Fraction(1, 2)` genuine. Замены относительно slice 19:
nonpositive-тест удалён (позитивность структурна), добавлен
`test_negative_container_sign_is_rejected` (контейнеры обязаны быть
позитивными — шейпы `sign is False` это и проверяют). 19/19 с первого
запуска.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: reversed
  addition, nonpositive cross-binade mixed-sign суммы/разности,
  automatic policy F, связь с реальным `double` (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–24, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Кандидаты: reversed addition (последняя ориентация; знак зависит от
порядка — аналог slice 19), nonpositive cross-binade mixed-sign суммы,
либо фиксация остатка C4 strict. Level 3/4 не объявляется без отдельного
решения владельца.
