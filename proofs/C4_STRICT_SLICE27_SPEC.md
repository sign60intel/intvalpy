# C4-strict slice 27 — cross-binade mixed-sign addition nonpositive (spec)

Дата: 2026-12-08.
Baseline: `596ad0d` (C4-strict slice 26 зелёный на 3 ОС с первой попытки).
Двадцать седьмой slice строгого пути C4: outward для точной
неположительной суммы — левый negative (`sign = true`, бинад `E1`),
правый positive (`sign = false`, бинад `E2`, возможно `E2 ≠ E1`),
магнитуда левого не меньше — с проверенным выходным бинадом F. Аналог
slice 8 в разных бинадах: `(-mL) + mR = −(mL − mR) ≤ 0`, знаковый мост
поверх cross-binade subtraction-ядра (slice 12) с sign-flipped
order-swapped контейнерами.

## 1. Что уже есть (измерено, не предполагается)

- Slice 8: same-binade nonpositive addition (мост + 3c3-ядро,
  `mixedAddNonposDown/UpBits`); нулевой кейс явно исключён (`hlow`),
  ноль — домен slice 6.
- Slice 20: cross-binade mixed-sign subtraction negative (мост +
  slice-10 ядро, sign-flipped контейнеры).
- Slice 12: cross-binade subtraction positive (E1/E2/F).

**Не доказано**: reversed-ориентация nonpositive сумм, automatic policy F,
связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64CrossBinadeMixedSignAdditionNonpositive.lean`
(мост slice 20 с разностью вместо суммы, ядро — slice 12):

```text
theorem binary64_cross_binade_mixed_sign_addition_nonpositive_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045,
    left.sign = true, right.sign = false,
    left.exponent = E1, right.exponent = E2,
    mantissas < 2^52,
    0 ≤ scaledMantissa F (mL − mR) ≤ 2^52 − 1
────────────────────────────────────────────────────────────
decodeSigned negCeil ≤ decodeSigned left + decodeSigned right ≤ decodeSigned negUp
```

Доказательство: stripped-копии, вызов
`binary64_cross_binade_subtraction_positive_outward E1 E2 F` на
НЕпереставленной паре `(leftPos, rightPos)`, контейнеры —
sign-flipped order-swapped (`{roundUp… with sign := true}` в down),
финал `neg_le_neg` через `(-mL) + mR = −(mL − mR)` (`ring`).
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Нулевой кейс (честная граница внутри slice)

Равенство магнитуд `mL = mR` при `E1 ≠ E2` невозможно: отношение
significand'ов лежит строго в `(1/2, 2)`, а единственная степень двойки
там — `1`, откуда `E1 = E2` и равные мантиссы. Там
`scaledMantissa F 0 = −2^52`, что нарушает `scaled_nonneg`. Точный ноль —
домен slice 6 (same-binade) и исключён здесь checked-диапазоном — ровно
как slice 8 исключает его через `hlow`. Фактически покрыт строго
отрицательный результат; `≤` в названии/фактах — как в slice 8.

### Python

- `BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_NONPOSITIVE_CLAIM =
  'kernel.binary64_cross_binade_mixed_sign_addition_nonpositive.v1'`.
- Spec: 22 checked facts (зеркало slice 20: `sum_*` вместо
  `difference_*`, `sum_nonpositive_holds` — нестрогим `≤ 0`,
  `outward_addition_holds`, `magnitude_difference`).
- Facts: левый — negative shape, правый — позитивный; контейнеры —
  negative shape (sign-flipped); scaled от разности магнитуд;
  `down_signed = −ceil`, `up_signed = −floor`.
- Checker: negative шейпы для left/containers + mapping на signed-декоды;
  trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 134
  (`excluded_claims` = 39, канонический набор; в `formal_statement`
  явно зафиксированы slice-6-домен нуля и исключения).
- `proofs/toolchain.json`: +1 allowed claim, 128 → 129.
- `proofs/lakefile.toml`: root
  `kernel.Binary64CrossBinadeMixedSignAdditionNonpositive`.
- manifest (127 proof files, 134 теоремы) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_cross_binade_mixed_sign_addition_nonpositive_core.py`
(20 тестов): сгенерирован из теста slice 20 скриптом; поправлены две
ошибки генерации (пропущенные `magnitude_sum → magnitude_difference`
внутри `components` — поймано 18 ошибками сборки свидетелей; блок
мутаций не заменился — поймано 1 падением на валидном `bits(521,0,sign=True)`
как «wrong exponent» при E1=521). CASES зеркальные `(521,520)/(601,600)/
(1000,999)/(521,521)` (левая магнитуда не меньше). Добавлен
`test_zero_sum_is_rejected`: равные магнитуды (E1=E2) дают
`sum_nonpositive_holds is True`, но `scaled_nonneg is False` → reject —
граница slice 6 зафиксирована механически. Подмены `Fraction(−1, 2)`
genuine (истинная сумма `−2^-503`). 20/20 после фиксов.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: reversed
  nonpositive суммы, automatic policy F, связь с реальным `double`
  (WP-5, C5 strict `OPEN`).
- НЕ покрывает точный ноль (домен slice 6) — исключён checked-диапазоном.
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–26, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Кандидаты: reversed nonpositive суммы, automatic policy F, либо фиксация
остатка C4 strict. Level 3/4 не объявляется без отдельного решения
владельца.
