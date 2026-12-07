# C4-strict slice 20 — cross-binade mixed-sign subtraction negative (spec)

Дата: 2026-12-08.
Baseline: `92a4809` (C4-strict slice 19 зелёный на 3 ОС).
Двадцатый slice строгого пути C4: outward для точной отрицательной
разности знаковых операндов — левый negative (`sign = true`, бинад
`E1`), правый positive (`sign = false`, бинад `E2`, возможно `E2 ≠ E1`) —
с проверенным выходным бинадом F. Симметрия slice 19: знаковый мост
(паттерн доказательства slice 11) поверх cross-binade addition-ядра
(slice 10).

## 1. Что уже есть (измерено, не предполагается)

- Slice 11: mixed-sign subtraction negative в одном бинаде (shift `k`,
  reuse 3c1-ядра на stripped-паре, sign-flipped order-swapped контейнеры).
- Slice 10: cross-binade addition (E1/E2/F, scaled-диапазон, прямой вызов 3b).
- Slice 19: первый знаковый slice в разных бинадах (addition positive).

**Не доказано**: cross-binade mixed-sign multiplication/division,
nonpositive cross-binade mixed-sign суммы, связь с реальным `double`,
IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64CrossBinadeMixedSignSubtractionNegative.lean`
(знаковый мост по образцу доказательства slice 11, ядро — slice 10):

```text
theorem binary64_cross_binade_mixed_sign_subtraction_negative_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045,
    left.sign = true, right.sign = false,
    left.exponent = E1, right.exponent = E2,
    mantissas < 2^52,
    0 ≤ scaledMantissa F (mL + mR) ≤ 2^52 − 1
────────────────────────────────────────────────────────────
decodeSigned negCeil ≤ decodeSigned left − decodeSigned right ≤ decodeSigned negFloor
```

где `negCeil`/`negFloor` — `{roundUp/DownPositiveNormal F (mL+mR) … with sign := true}`.
Доказательство: stripped-копии, `decodeSigned`-леммы, вызов
`binary64_cross_binade_addition_outward E1 E2 F` на паре
`(leftPos, rightPos)`, финал — `neg_le_neg` по образцу slice 11.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs)
— мост slice-19 (`exact henc` через proof irrelevance, без `rw` по
магнитудам) сработал и здесь.

### Python

- `BINARY64_CROSS_BINADE_MIXED_SIGN_SUBTRACTION_NEGATIVE_CLAIM =
  'kernel.binary64_cross_binade_mixed_sign_subtraction_negative.v1'`.
- Spec: 22 checked facts (зеркало slice 19: те же знаковые факты,
  `difference_*` вместо `sum_*`, `difference_negative_holds`,
  `outward_subtraction_holds`).
- Facts: левый — negative shape, правый — позитивный; контейнеры —
  negative shape (sign-flipped); `magnitude_sum = mL + mR` для scaled;
  `difference = left_signed − right_signed`; `down_signed = −ceil`,
  `up_signed = −floor`; `difference_negative_holds` — строгим
  рациональным `< 0`.
- Checker: negative шейпы для контейнеров + mapping на signed-декоды;
  trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 127
  (`excluded_claims` = 39, канонический набор).
- `proofs/toolchain.json`: +1 allowed claim, 121 → 122.
- `proofs/lakefile.toml`: root
  `kernel.Binary64CrossBinadeMixedSignSubtractionNegative`.
- manifest (120 proof files, 127 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_cross_binade_mixed_sign_subtraction_negative_core.py`
(19 тестов): структура slice 19 — CASES `(520,521)`, `(600,601)`,
`(999,1000)`, `(520,520)` с F, выведенным сканированием magnitude-сумм;
знаковые мутации (флипы знаков left/right/containers обязаны
reject'иться шейпами); отдельный тест позитивного знака контейнеров;
отрицательность структурна (`−(mL+mR) < 0` при любых валидных входах),
поэтому nonpositive-тест не нужен — в отличие от slice 19, где
положительность зависела от порядка операндов.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: cross-binade
  mixed-sign multiplication/division, nonpositive cross-binade
  mixed-sign суммы, automatic policy F, связь с реальным `double`
  (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–19, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Кандидат slice 21: cross-binade mixed-sign multiplication
(знак результата зависит от операндов — нетривиальный sign-case разбор)
либо фиксация остатка C4 strict. Level 3/4 не объявляется без отдельного
решения владельца.
