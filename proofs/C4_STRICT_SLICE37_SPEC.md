# C4-strict slice 37 — cross-binade negative subtraction (spec)

Дата: 2026-12-08.
Baseline: `0c96538` (C4-strict slice 36 зелёный на 3 ОС с первой попытки).
Тридцать седьмой slice строгого пути C4 — зеркало slice 12 по знаку
результата: outward для отрицательной разности двух positive normals в
разных бинах — оба `sign = false`, входные экспоненты `E1`, `E2`, с
проверенным выходным бинадом F. Формула: `mL − mR = −(mR − mL) < 0`;
мост поверх accepted positive-normal outward-rounding ядра, применённого
к магнитудной разности, с sign-flipped order-swapped negative
контейнерами (down = neg(ceil), up = neg(floor)).

## 1. Что уже есть (измерено, не предполагается)

- Slice 12: cross-binade subtraction positive (`mL − mR > 0`, 19 фактов,
  прямое применение rounding-ядра) — шаблон Python/теста.
- Slice 36: cross-binade neg/neg addition — та же негационная надстройка
  над rounding-ядром.
- Slice 35: same-binade positive subtraction negative result.

**Не доказано**: negative-operand ориентации cross-binade вычитания
(neg − neg, mixed-sign с отрицательным результатом вне покрытых),
automatic policy F, связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64CrossBinadeNegativeSubtraction.lean`
(структура slice 36 с `(magR − magL)` вместо `(magL + magR)`):

```text
theorem binary64_cross_binade_negative_subtraction_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = false, right.sign = false,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (magR − magL) ≤ 2^52 − 1
────────────────────────────────────────────────────────────
decodeSigned negUp ≤ decodeSigned left − decodeSigned right ≤ decodeSigned negDown
```

Ядро применяется напрямую к магнитудной разности (как в slice 12, пара
не переставляется — магнитуды симметричны); финал — `neg_le_neg` +
`linarith`, как в slice 36. Без `sorry`/`admit`/`axiom`/`unsafe`; сборка
с первой попытки (4609 jobs).

### Python

- `BINARY64_CROSS_BINADE_NEGATIVE_SUBTRACTION_CLAIM =
  'kernel.binary64_cross_binade_negative_subtraction.v1'`.
- Spec: 21 checked fact (словарь slice 12 + `left_sign_positive` /
  `right_sign_positive`; `scaled_nonneg`/`scaled_le` на магнитудной
  разности; negative контейнеры с ceil/floor-перестановкой).
- Checker: positive шейпы операндов, negative шейпы контейнеров; mapping
  на signed/magnitude декоды с негацией; trusted-base, экспорт.
- Non-claims: канон-39 побайтово (прецедент x-binade slice'ов в силе;
  побайтовое равенство телу slice 33 проверено программно).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 144 (после
  `cross_binade_subtraction_positive`).
- `proofs/toolchain.json`: +1 allowed claim, 138 → 139.
- `proofs/lakefile.toml`: root
  `kernel.Binary64CrossBinadeNegativeSubtraction` (рядом с
  `Binary64CrossBinadeSubtractionPositive`).
- manifest (137 proof files, 144 теоремы) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_cross_binade_negative_subtraction_core.py` (19
тестов): сгенерирован из теста slice 12 скриптом; CASES зеркальные —
экспоненты и мантиссы переставлены (`(1,2,1,0,0)` даёт разность
`−2^-1022`, F=1, scaled=0 — точная; проверено вычислением, а не
симметрией). Замены: знаки/шейпы, магнитудная scaled-формула,
ceil/floor-перестановка, mapping декодов; genuine `Fraction(1, 2)`;
добавлен `test_positive_container_sign_is_rejected` (изолирован знак
через dict-flip). По ходу: два прохода правок строк с литералами
(`cross-binade` с лидирующим апострофом; docstring с `(positive result)`)
— пойманы ассёртами генератора до записи. 19/19 с первого прогона.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты:
  negative-operand ориентации cross-binade вычитания, automatic policy F,
  связь с реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–36, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Cross-binade вычитание позитивов тем самым закрыто по знаку результата
(2/2: slices 12, 37). Кандидаты: cross-binade neg−neg / mixed-sign
отрицательные ориентации — на решение владельца. Level 3/4 не объявляется
без отдельного решения владельца.
