# C4-strict slice 39 — cross-binade neg-neg multiplication (spec)

Дата: 2026-12-08.
Baseline: `ec0cbef` (C4-strict slice 38 зелёный на 3 ОС с первой попытки).
Тридцать девятый slice строгого пути C4 — cross-binade умножение двух
negative normals: оба `sign = true`, входные экспоненты `E1`, `E2`, с
проверенным выходным бинадом F. Формула: `(−mL) × (−mR) = mL × mR > 0`;
мост: `neg_mul_neg` + accepted positive-normal outward-rounding ядро на
произведении магнитуд, контейнеры — positive floor/ceil (без sign flip).

## 1. Что уже есть (измерено, не предполагается)

- Slice 13: cross-binade multiplication (оба positive, 19 фактов, прямое
  применение rounding-ядра) — шаблон Python/теста.
- Slice 36–38: cross-binade neg/neg addition / negative subtraction /
  neg-neg subtraction — семейство в работе.

**Не доказано**: cross-binade neg/neg division, mixed-sign остатки,
automatic policy F, связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64CrossBinadeNegativeNormalMultiplication.lean`
(структура slice 13 + знаки; финал `rw [hleft, hright, neg_mul_neg]`
+ `exact henc` — короче swap-мостов, т.к. магнитуды симметричны):

```text
theorem binary64_cross_binade_negative_normal_multiplication_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = true, right.sign = true,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (magL × magR) ≤ 2^52 − 1
────────────────────────────────────────────────────────────
decodePositiveNormal downPos ≤ decodeSigned left × decodeSigned right ≤ decodePositiveNormal upPos
```

Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4609 jobs).

### Python

- `BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_MULTIPLICATION_CLAIM =
  'kernel.binary64_cross_binade_negative_normal_multiplication.v1'`.
- Spec: 21 checked fact (словарь slice 13 + `left_sign_negative` /
  `right_sign_negative`; scaled на произведении магнитуд; positive
  floor/ceil контейнеры).
- Checker: negative шейпы операндов, positive шейпы контейнеров; mapping
  на signed/magnitude декоды; trusted-base, экспорт.
- Non-claims: канон-39 побайтово (побайтовое равенство телу slice 33
  проверено программно).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 146 (после
  `cross_binade_multiplication`).
- `proofs/toolchain.json`: +1 allowed claim, 140 → 141.
- `proofs/lakefile.toml`: root
  `kernel.Binary64CrossBinadeNegativeNormalMultiplication` (рядом с
  `Binary64CrossBinadeMultiplication`).
- manifest (139 proof files, 146 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_cross_binade_negative_normal_multiplication_core.py`
(19 тестов): сгенерирован из теста slice 13 скриптом; CASES те же 2
(произведение положительно, scaled в диапазоне). Замены: знаки/шейпы
операндов, signed произведение; genuine `Fraction(1, 2)`; добавлен
`test_negative_container_sign_is_rejected` (изолирован знак через
dict-flip). По ходу: в скрипте операнды ошибочно получили `sign=False`
(поймано shape-ошибками: `_binary64_bits_shape`/`_negative_bits_shape`
знако-специфичны); исправлено на дефолтный `sign=True`. 19/19 после фикса.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты:
  cross-binade neg/neg division, mixed-sign остатки, automatic policy F,
  связь с реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–38, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Кандидат slice 40: cross-binade neg/neg division (зеркало slice 14).
Level 3/4 не объявляется без отдельного решения владельца.
