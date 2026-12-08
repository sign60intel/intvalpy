# C4-strict slice 28 — reversed nonpositive mixed-sign addition (spec)

Дата: 2026-12-08.
Baseline: `14fbd25` (C4-strict slice 27 зелёный на 3 ОС с первой попытки).
Двадцать восьмой slice строгого пути C4: outward для точной
неположительной суммы обратной ориентации — левый positive
(`sign = false`, бинад `E1`), правый negative (`sign = true`, бинад
`E2`, возможно `E2 ≠ E1`), магнитуда правого не меньше — с проверенным
выходным бинадом F. Зеркало slice 27: `mL + (−mR) = −(mR − mL) ≤ 0`,
знаковый мост поверх cross-binade subtraction-ядра (slice 12) на
переставленной паре `(right, left)` с sign-flipped order-swapped
контейнерами.

## 1. Что уже есть (измерено, не предполагается)

- Slice 27: left-negative nonpositive addition (мост + slice-12 ядро
  на прямой паре; ноль — домен slice 6).
- Slice 19: reversed positive addition (мост + slice-12 ядро на
  переставленной паре, positive контейнеры).
- Slice 8: same-binade nonpositive (нуль исключён через `hlow`).

**Не доказано**: automatic policy F, связь с реальным `double`,
IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64CrossBinadeMixedSignAdditionReversedNonpositive.lean`
(мост slice 27 с переставленными знаками/парой, ядро — slice 12):

```text
theorem binary64_cross_binade_mixed_sign_addition_reversed_nonpositive_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045,
    left.sign = false, right.sign = true,
    left.exponent = E1, right.exponent = E2,
    mantissas < 2^52,
    0 ≤ scaledMantissa F (mR − mL) ≤ 2^52 − 1
────────────────────────────────────────────────────────────
decodeSigned negCeil ≤ decodeSigned left + decodeSigned right ≤ decodeSigned negUp
```

Доказательство: stripped-копии, вызов
`binary64_cross_binade_subtraction_positive_outward E2 E1 F` на паре
`(rightPos, leftPos)`, контейнеры — sign-flipped order-swapped,
финал `neg_le_neg` через `mL + −mR = −(mR − mL)` (`ring`).
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Нулевой кейс

Как в slice 27: равенство магнитуд возможно лишь same-binade;
`scaledMantissa F 0 = −2^52` нарушает `scaled_nonneg`. Точный ноль —
домен slice 6, исключён checked-диапазоном.

### Python

- `BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_REVERSED_NONPOSITIVE_CLAIM =
  'kernel.binary64_cross_binade_mixed_sign_addition_reversed_nonpositive.v1'`.
- Spec: 22 checked facts (`left_sign_positive` / `right_sign_negative`,
  `sum_matches_recomputed`, `sum_nonpositive_holds` — нестрогим `≤ 0`,
  `magnitude_difference = mR − mL`, sign-flipped контейнеры).
- Checker: positive шейп для left, negative для right/containers;
  trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 135
  (`excluded_claims` = 39, канонический набор).
- `proofs/toolchain.json`: +1 allowed claim, 129 → 130.
- `proofs/lakefile.toml`: root
  `kernel.Binary64CrossBinadeMixedSignAdditionReversedNonpositive`.
- manifest (128 proof files, 135 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_cross_binade_mixed_sign_addition_reversed_nonpositive_core.py`
(20 тестов): сгенерирован из теста slice 27 скриптом с assert'ами
уникальности каждой подстановки (знаки, CASES `(520,521)/(600,601)/
(999,1000)/(521,521)`, zero-тест с уравниванием слева, мутации,
non-integer блок). 20/20 с первого запуска, включая
`test_zero_sum_is_rejected` (`sum_nonpositive True`, но `scaled_nonneg
False` → reject). Подмены `Fraction(−1, 2)` genuine.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: automatic
  policy F, связь с реальным `double` (WP-5, C5 strict `OPEN`).
- НЕ покрывает точный ноль (домен slice 6).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–27, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Nonpositive mixed-sign суммы обеих ориентаций завершены (slices 27–28).
Кандидаты: automatic policy F, фиксация остатка C4 strict. Level 3/4 не
объявляется без отдельного решения владельца.
