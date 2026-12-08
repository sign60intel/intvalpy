# C4-strict slice 38 — cross-binade neg-neg subtraction (spec)

Дата: 2026-12-08.
Baseline: `b49c9a8` (C4-strict slice 37 зелёный на 3 ОС с первой попытки).
Тридцать восьмой slice строгого пути C4 — cross-binade вычитание двух
negative normals: оба `sign = true`, входные экспоненты `E1`, `E2`, с
проверенным выходным бинадом F. Формула:
`(−mL) − (−mR) = −(mL − mR) < 0` (при `mL ≥ mR` по магнитуде); мост поверх
accepted positive-normal outward-rounding ядра, применённого к магнитудной
разности, с sign-flipped order-swapped negative контейнерами (down =
neg(ceil), up = neg(floor)).

## 1. Что уже есть (измерено, не предполагается)

- Slice 37: cross-binade negative subtraction (positive operands,
  negative result) — прямой шаблон (Lean/Python/тест).
- Slice 36: cross-binade neg/neg addition.
- Slice 2: same-binade negative-normal subtraction (словарь знаков).

**Не доказано**: cross-binade mixed-sign отрицательные ориентации вне
покрытых, cross-binade neg/neg multiplication/division, automatic policy
F, связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64CrossBinadeNegativeNormalSubtraction.lean`
(структура slice 37 с `(magL − magR)` вместо `(magR − magL)`, знаки через
`decodeSigned_of_sign_true`):

```text
theorem binary64_cross_binade_negative_normal_subtraction_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = true, right.sign = true,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (magL − magR) ≤ 2^52 − 1
────────────────────────────────────────────────────────────
decodeSigned negUp ≤ decodeSigned left − decodeSigned right ≤ decodeSigned negDown
```

Ядро применяется напрямую к магнитудной разности; финал — `neg_le_neg` +
`linarith`, как в slice 36/37. Без `sorry`/`admit`/`axiom`/`unsafe`;
сборка с первой попытки (4609 jobs).

### Python

- `BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_SUBTRACTION_CLAIM =
  'kernel.binary64_cross_binade_negative_normal_subtraction.v1'`.
- Spec: 21 checked fact (словарь slice 37 со знаками
  `left_sign_negative` / `right_sign_negative`; `scaled_nonneg`/`scaled_le`
  на магнитудной разности; negative контейнеры с ceil/floor-перестановкой).
- Checker: negative шейпы всех четырёх бит-паттернов (единый цикл);
  mapping на signed/magnitude декоды с негацией; trusted-base, экспорт.
- Non-claims: канон-39 побайтово (побайтовое равенство телу slice 33
  проверено программно; напоминание: compiled_* токены живут в
  `_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS`, suffix — 28 строк).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 145 (после
  `cross_binade_negative_subtraction`).
- `proofs/toolchain.json`: +1 allowed claim, 139 → 140.
- `proofs/lakefile.toml`: root
  `kernel.Binary64CrossBinadeNegativeNormalSubtraction` (рядом с
  `Binary64CrossBinadeNegativeSubtraction`).
- manifest (138 proof files, 145 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_cross_binade_negative_normal_subtraction_core.py`
(19 тестов): сгенерирован из теста slice 37 скриптом; CASES — зеркало
slice 12 по знакам (`(2,1,1,0,0)` даёт разность `−2^-1022`, F=1,
scaled=0 — точная). Замены: знаки/шейпы операндов, магнитудная
scaled-формула; genuine `Fraction(1, 2)`; добавлен
`test_positive_container_sign_is_rejected` (изолирован знак через
dict-flip). По ходу: устаревшая копия `proof_carrying.py` в dev-venv
(поймано ImportError) — пересинхронизировано; 19/19 после фикса.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты:
  cross-binade mixed-sign отрицательные ориентации вне покрытых,
  neg/neg multiplication/division, automatic policy F, связь с реальным
  `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–37, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Cross-binade вычитание тем самым закрыто в трёх ориентациях (positive —
slice 12, negative-result — slice 37, neg-neg — slice 38). Кандидаты:
cross-binade neg/neg multiplication/division или mixed-sign остатки — на
решение владельца. Level 3/4 не объявляется без отдельного решения
владельца.
