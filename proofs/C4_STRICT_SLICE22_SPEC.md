# C4-strict slice 22 — cross-binade mixed-sign division negative (spec)

Дата: 2026-12-08.
Baseline: `b2b01b4` (C4-strict slice 21 зелёный на 3 ОС с первой попытки).
Двадцать второй slice строгого пути C4: outward для точного отрицательного
частного знаковых операндов — левый negative (`sign = true`, бинад
`E1`), правый positive (`sign = false`, бинад `E2`, возможно `E2 ≠ E1`) —
с проверенным выходным бинадом F. Симметрия slice 21: знаковый мост
(паттерн доказательства slice 11) поверх cross-binade division-ядра
(slice 14). Этим завершается cross-binade mixed-sign семейство для всех
четырёх операций: сложение positive (19), вычитание negative (20),
умножение negative (21), деление negative (22).

## 1. Что уже есть (измерено, не предполагается)

- Slice 21: mixed-sign multiplication negative в разных бинадах (мост +
  slice-13 ядро, sign-flipped order-swapped контейнеры).
- Slice 14: cross-binade division (E1/E2/F, positive/positive,
  scaled-диапазон, прямой вызов 3b).
- Slices 19/20: знаковые мосты сложения/вычитания в разных бинадах.

**Не доказано**: mixed-sign произведения/частные обратной ориентации
(left positive, right negative), nonpositive cross-binade mixed-sign
суммы, automatic policy F, связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64CrossBinadeMixedSignDivisionNegative.lean`
(знаковый мост по образцу доказательства slice 21, ядро — slice 14):

```text
theorem binary64_cross_binade_mixed_sign_division_negative_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045,
    left.sign = true, right.sign = false,
    left.exponent = E1, right.exponent = E2,
    mantissas < 2^52,
    0 ≤ scaledMantissa F (mL / mR) ≤ 2^52 − 1
────────────────────────────────────────────────────────────
decodeSigned negCeil ≤ decodeSigned left / decodeSigned right ≤ decodeSigned negFloor
```

где `negCeil`/`negFloor` — `{roundUp/DownPositiveNormal F (mL/mR) … with sign := true}`.
Правая магнитуда — positive normal decode, значит ненулевая; отдельного
гипотезы о делителе не нужно (как в slice 14).
Доказательство: stripped-копии, `decodeSigned`-леммы, вызов
`binary64_cross_binade_division_outward E1 E2 F` на паре
`(leftPos, rightPos)`, финал — `neg_le_neg` по образцу slice 21
(`(-mL) / mR = -(mL/mR)` через `ring` — `ring` закрывает деление на атом).
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_CROSS_BINADE_MIXED_SIGN_DIVISION_NEGATIVE_CLAIM =
  'kernel.binary64_cross_binade_mixed_sign_division_negative.v1'`.
- Spec: 22 checked facts (зеркало slice 21: те же знаковые факты,
  `quotient_*` вместо `product_*`, `quotient_negative_holds` — строгим
  рациональным `< 0`, `outward_division_holds`).
- Facts: левый — negative shape, правый — позитивный; контейнеры —
  negative shape (sign-flipped); `magnitude_quotient = mL / mR` для scaled;
  `quotient = left_signed / right_signed`; `down_signed = −ceil`,
  `up_signed = −floor`; `quotient_negative_holds` — строгим `< 0`.
- Checker: negative шейпы для контейнеров + mapping на signed-декоды;
  trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 129
  (`excluded_claims` = 39, канонический набор).
- `proofs/toolchain.json`: +1 allowed claim, 123 → 124.
- `proofs/lakefile.toml`: root
  `kernel.Binary64CrossBinadeMixedSignDivisionNegative`.
- manifest (122 proof files, 129 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_cross_binade_mixed_sign_division_negative_core.py`
(19 тестов): структура slice 21 — CASES `(520,521)`, `(600,601)`,
`(999,1000)`, `(520,520)` с F, выведенным сканированием
magnitude-частных (для `(520,521,0,0)` F=1022: частное `2^-1`);
знаковые мутации (флипы знаков left/right/containers обязаны
reject'иться шейпами); отдельный тест позитивного знака контейнеров;
отрицательность структурна (`−(mL/mR) < 0` при любых валидных входах),
поэтому nonpositive-тест не нужен — как в slices 20/21.
Найдено по ходу: базовый кейс даёт частное ровно `-1/2`, поэтому подмена
`-1/2` в endpoint/quotient-тестах была no-op (3 падения `True is not
false`); исправлено подменой на `-1/3` с комментарием. После фикса —
19/19.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: mixed-sign
  произведения/частные обратной ориентации, nonpositive cross-binade
  mixed-sign суммы, automatic policy F, связь с реальным `double`
  (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–21, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Cross-binade mixed-sign семейство для четырёх операций завершено.
Кандидаты: обратная ориентация (left positive, right negative) для
mul/div, nonpositive cross-binade mixed-sign суммы, либо фиксация
остатка C4 strict. Level 3/4 не объявляется без отдельного решения
владельца.
