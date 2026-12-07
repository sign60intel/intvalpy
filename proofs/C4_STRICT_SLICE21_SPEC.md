# C4-strict slice 21 — cross-binade mixed-sign multiplication negative (spec)

Дата: 2026-12-08.
Baseline: `1848d22` (C4-strict slice 20 зелёный на 3 ОС после двух
инфра-перезапусков macOS-джобы).
Двадцать первый slice строгого пути C4: outward для точного отрицательного
произведения знаковых операндов — левый negative (`sign = true`, бинад
`E1`), правый positive (`sign = false`, бинад `E2`, возможно `E2 ≠ E1`) —
с проверенным выходным бинадом F. Симметрия slice 20: знаковый мост
(паттерн доказательства slice 11) поверх cross-binade multiplication-ядра
(slice 13).

## 1. Что уже есть (измерено, не предполагается)

- Slice 20: mixed-sign subtraction negative в разных бинадах (мост +
  slice-10 ядро, sign-flipped order-swapped контейнеры).
- Slice 13: cross-binade multiplication (E1/E2/F, positive*positive,
  scaled-диапазон, прямой вызов 3b).
- Slice 19: первый знаковый slice в разных бинадах (addition positive).

**Не доказано**: mixed-sign тот же бинад для умножения отдельно не нужен
(знаковый мост не зависит от совпадения бинадов — slice 21 строится сразу
на cross-binade ядре), nonpositive/positive-result mixed-sign произведения
другой ориентации (left positive, right negative), cross-binade
mixed-sign division, automatic policy F, связь с реальным `double`,
IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64CrossBinadeMixedSignMultiplicationNegative.lean`
(знаковый мост по образцу доказательства slice 20, ядро — slice 13):

```text
theorem binary64_cross_binade_mixed_sign_multiplication_negative_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045,
    left.sign = true, right.sign = false,
    left.exponent = E1, right.exponent = E2,
    mantissas < 2^52,
    0 ≤ scaledMantissa F (mL * mR) ≤ 2^52 − 1
────────────────────────────────────────────────────────────
decodeSigned negCeil ≤ decodeSigned left * decodeSigned right ≤ decodeSigned negFloor
```

где `negCeil`/`negFloor` — `{roundUp/DownPositiveNormal F (mL*mR) … with sign := true}`.
Доказательство: stripped-копии, `decodeSigned`-леммы, вызов
`binary64_cross_binade_multiplication_outward E1 E2 F` на паре
`(leftPos, rightPos)`, финал — `neg_le_neg` по образцу slice 20
(`(-mL) * mR = -(mL*mR)` через `ring`).
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs)
— мост slice-19/20 (`exact henc` через proof irrelevance, без `rw` по
магнитудам) сработал и здесь.

### Python

- `BINARY64_CROSS_BINADE_MIXED_SIGN_MULTIPLICATION_NEGATIVE_CLAIM =
  'kernel.binary64_cross_binade_mixed_sign_multiplication_negative.v1'`.
- Spec: 22 checked facts (зеркало slice 20: те же знаковые факты,
  `product_*` вместо `difference_*`, `product_negative_holds` — строгим
  рациональным `< 0`, `outward_multiplication_holds`).
- Facts: левый — negative shape, правый — позитивный; контейнеры —
  negative shape (sign-flipped); `magnitude_product = mL * mR` для scaled;
  `product = left_signed * right_signed`; `down_signed = −ceil`,
  `up_signed = −floor`; `product_negative_holds` — строгим `< 0`.
- Checker: negative шейпы для контейнеров + mapping на signed-декоды;
  trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 128
  (`excluded_claims` = 39, канонический набор).
- `proofs/toolchain.json`: +1 allowed claim, 122 → 123.
- `proofs/lakefile.toml`: root
  `kernel.Binary64CrossBinadeMixedSignMultiplicationNegative`.
- manifest (121 proof file, 128 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_cross_binade_mixed_sign_multiplication_negative_core.py`
(19 тестов): структура slice 20 — CASES `(520,521)`, `(600,601)`,
`(999,1000)`, `(520,520)` с F, выведенным сканированием
magnitude-произведений (для `(520,521,0,0)` F=17: произведение `2^-1006`);
знаковые мутации (флипы знаков left/right/containers обязаны
reject'иться шейпами); отдельный тест позитивного знака контейнеров;
отрицательность структурна (`−(mL*mR) < 0` при любых валидных входах),
поэтому nonpositive-тест не нужен — как в slice 20.
Порог покрываемости произведений (`≥ 2^-1021`, задокументирован в slice 17)
здесь не достигается входными бинадами `≥ 520` ни в одном кейсе.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: cross-binade
  mixed-sign division, mixed-sign произведения обратной ориентации
  (left positive, right negative), automatic policy F, связь с реальным
  `double` (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–20, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Кандидат slice 22: cross-binade mixed-sign division (отрицательный результат)
либо фиксация остатка C4 strict. Level 3/4 не объявляется без отдельного
решения владельца.
