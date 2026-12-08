# C4-strict slice 36 — cross-binade neg/neg addition (spec)

Дата: 2026-12-08.
Baseline: `8796427` (C4-strict slice 35 зелёный на 3 ОС с первой попытки).
Тридцать шестой slice строгого пути C4 — первый slice cross-binade neg/neg
подсемейства: outward для точной суммы двух negative normals в разных
бинах — оба `sign = true`, входные экспоненты `E1`, `E2`, с проверенным
выходным бинадом F. Формула: `(−mL) + (−mR) = −(mL + mR) < 0`; мост поверх
accepted positive-normal outward-rounding ядра, применённого к сумме
магнитуд, с sign-flipped order-swapped negative контейнерами (down =
neg(ceil), up = neg(floor)).

## 1. Что уже есть (измерено, не предполагается)

- Slice 10: cross-binade addition (оба positive, 19 фактов, прямое
  применение rounding-ядра) — шаблон Python/теста.
- Slice 2/34/35: negation symmetry с переставленными negative
  контейнерами — отработанная идиома.
- Slices 11/19–28: cross-binade mixed-sign семейство с canon-39.

**Не доказано**: cross-binade neg/neg subtraction (и другие ориентации),
automatic policy F, связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64CrossBinadeNegativeAddition.lean`
(структура slice 10 + negative контейнеры в духе slice 8):

```text
theorem binary64_cross_binade_negative_addition_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = true, right.sign = true,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (magL + magR) ≤ 2^52 − 1
────────────────────────────────────────────────────────────
decodeSigned negUp ≤ decodeSigned left + decodeSigned right ≤ decodeSigned negDown
```

Ядро `binary64_positive_normal_outward_rounding` применяется напрямую к
сумме магнитуд (как в slice 10); финал — `neg_le_neg` + `linarith`, как в
slice 8. Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки
(4609 jobs).

### Python

- `BINARY64_CROSS_BINADE_NEGATIVE_ADDITION_CLAIM =
  'kernel.binary64_cross_binade_negative_addition.v1'`.
- Spec: 21 checked fact (словарь slice 10 + `left_sign_negative` /
  `right_sign_negative`; `scaled_nonneg`/`scaled_le` на сумме магнитуд;
  negative контейнеры с ceil/floor-перестановкой).
- Checker: negative шейпы всех четырёх бит-паттернов; mapping на
  signed/magnitude декоды с негацией; trusted-base, экспорт.
- Non-claims: канон-39 побайтово (прецедент x-binade slice'ов 19–28 в
  силе; побайтовое равенство телу slice 33 проверено программно).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 143 (после
  `cross_binade_addition`).
- `proofs/toolchain.json`: +1 allowed claim, 137 → 138.
- `proofs/lakefile.toml`: root
  `kernel.Binary64CrossBinadeNegativeAddition` (рядом с
  `Binary64CrossBinadeAddition`).
- manifest (136 proof files, 143 теоремы) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_cross_binade_negative_addition_core.py` (19 тестов):
сгенерирован из теста slice 10 скриптом; CASES те же 4 (суммы отрицательны,
scaled в диапазоне). Замены: знаки/шейпы, магнитудная scaled-формула,
ceil/floor-перестановка, mapping декодов; genuine `Fraction(1, 2)`;
добавлен `test_positive_container_sign_is_rejected` (изолирован знак через
dict-flip). По ходу: в facts() пропущены присваивания sign-фактов (в
шаблоне slice 10 их не было — поймано NameError), в checker'е остался
positive шейп-цикл (поймано 4 падениями); оба исправлены. 19/19 после
фиксов.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: cross-binade
  neg/neg subtraction и другие ориентации, automatic policy F, связь с
  реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–35, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Кандидат slice 37: cross-binade negative subtraction (зеркало slice 12,
`binary64_cross_binade_subtraction_positive`). Level 3/4 не объявляется без
отдельного решения владельца.
