# C4-strict slice 61 — automatic-binade negative subtraction (spec)

Дата: 2026-12-09.
Baseline: `3d9ec7d` (slice 60, CI 3/3 — без отклонений).
Шестой slice G-кластера (закрытие C4-остатка по `proofs/C4_COVERAGE_MAP.md`):
auto pos-pos sub neg-результат — ячейка **G6**, зеркало сл. 37
(схема derived-F, как сл. 41–50).

## 1. Что уже есть (измерено, не предполагается)

- Slice 37: witnessed cross-binade neg sub (positive operands,
  negative result, sign-flipped order-swapped контейнеры).
- Slice 41: схема derived-F (F выводится из `down_bits[0]`,
  `output_exponent_consistent`); Python-чекер читает F из контейнеров.
- Slices 41–50, 51–55: auto-семейства closed (mixed-sign 10/10,
  neg/neg 5/5).

**Не доказано**: G7a/G7b (zero-семейство), automatic policy F, связь с
реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64AutomaticBinadeNegativeSubtraction.lean`,
теорема `binary64_automatic_binade_negative_subtraction_outward` —
рестейтмент сл. 37 (F-параметр, те же scaled-гипотезы; distinction —
в чекере):

```text
theorem binary64_automatic_binade_negative_subtraction_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = false, right.sign = false,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (mR − mL) ≤ 2^52 − 1
────────────────────────────────────────────
downNeg ≤ decodeSigned left − decodeSigned right ≤ upNeg
  (sign-flipped order-swapped: down = negated ceil, up = negated floor)
```

Финал — как в сл. 37 (`rw` + `neg_le_neg`-мосты + `linarith`).
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4609 jobs).

### Python

- `BINARY64_AUTOMATIC_BINADE_NEGATIVE_SUBTRACTION_CLAIM =
  'kernel.binary64_automatic_binade_negative_subtraction.v1'`.
- Spec: 22 checked facts (21 сл.-37 + `output_exponent_consistent`);
  F выводится из `down_bits[0]` (negative-контейнер); остальные факты
  и sign-flipped мосты — как в сл. 37.
- Non-claims: **канон-39** (тело сл. 37 уже канон — побайтовое равенство
  телу сл. 55 проверено в генераторе, только rename).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 168 (после
  `cross_binade_negative_subtraction` — witnessed-смежность).
- `proofs/toolchain.json`: +1 allowed claim, 162 → 163.
- `proofs/lakefile.toml`: root
  `kernel.Binary64AutomaticBinadeNegativeSubtraction` (после сл.-37).
- manifest (161 proof files, 168 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_automatic_binade_negative_subtraction_core.py`
(20 тестов): сгенерирован из теста сл. 37 скриптом (witnessed →
derived-F, схема сл. 54): `components()` с F-loop по модулю разности
(derived-F 1/5/100/2043 — совпадают с witnessed-F CASES сл. 37,
перекрёстная проверка); `witness_payload` 4-ки, знаковая ловушка
(positive-контейнер) сохранена; invalid-output-exponent —
derived-версия + `test_output_exponent_must_be_consistent`;
`output_exponent`-float-mutation заменена на down_bits-mutation (как в
сл. 54); non-dict — two-line automatic-wrapping.
20/20 с первого прогона (генератор падал 6 раз на якорях до записи
файла — файл правился только скриптом, ручных правок нет).

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: G7a/G7b,
  automatic policy выбора F, связь с реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39, канонический набор).
- НЕ трогает slices 1–60, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.
- НЕ меняет семантику сл. 37.

## 4. Дальнейший шаг (после зелёного CI)

Остаток по карте: **G7a** (same pos-pos zero-difference, зеркало сл. 6)
и **G7b** (mixed zero-sums — нужна проектная точка: форма сертификата
не выбрана, возможно осознанное исключение) — по решению владельца.
Level 3/4 не объявляется без отдельного решения владельца.
