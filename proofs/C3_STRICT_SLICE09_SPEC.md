# C3-strict slice 9 — sqrt full-range outward enclosure (spec)

Дата: 2026-12-08.
Baseline: `142a67d` (WP-3 + WP-4 scoped re-confirmation, ACCEPTED).
Девятый proof slice: full-range композиция для `Real.sqrt` через точное
масштабирование степени четвёрки.

## 1. Что уже есть (измерено, не предполагается)

- `sqrt_rational_witness_enclosure` — square bracket `lo² ≤ x ≤ hi²`
  для любого неотрицательного `x` (Mathlib `Real.sq_sqrt`,
  `Real.sqrt_le_left`).
- `sqrt_outward_rounding` — композиция с bounded rounding, уже full-range
  по `x`, но для больших `x` tight-концы сами большие.
- Mathlib: `Real.sqrt_mul`, `Real.sqrt_sq_eq_abs`, `pow_mul`.

**Не доказано**: full-range enclosure с малыми концами свидетеля через
точное масштабирование (аналог exp/log slices 7–8).

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/SqrtFullOutwardEnclosure.lean`:

```text
theorem sqrt_scaling_reduction
    (x y : ℚ) (k : ℕ) (0 ≤ y) (split : x = y * 4^k) :
    Real.sqrt x = 2^k * Real.sqrt y
```

```text
theorem sqrt_full_outward_enclosure
    (format : RoundingFormat) (x y : ℚ) (k : ℕ),
    x = y * 4^k, 0 ≤ y,
    lo_y hi_y : ℚ, 0 ≤ lo_y, 0 ≤ hi_y,
    lo_y² ≤ y, y ≤ hi_y²,
    lo hi : ℚ, inRange format lo hi,
    lo ≤ 2^k * lo_y, 2^k * hi_y ≤ hi
────────────────────────────────────────────────────────────
roundDown lo ≤ Real.sqrt x ≤ roundUp hi
```

Доказательство: `sqrt_scaling_reduction` даёт `sqrt x = 2^k·sqrt y`
(cast `Rat.cast_mul`/`Rat.cast_pow`, `Real.sqrt_mul`, `4^k = (2^k)²`
через `pow_mul`, `Real.sqrt_sq_eq_abs`); witness даёт
`lo_y ≤ sqrt y ≤ hi_y`; `mul_le_mul_of_nonneg_left` с `2^k ≥ 0`
переносит bracket; финал — `roundDown_le`/`le_roundUp`.
Без `sorry`/`admit`/`axiom`/`unsafe`.
Lean-теорема общая по `y ≥ 0` (без верхней границы); сужение
`1 ≤ x`, `1 ≤ y ≤ 4` живёт только в Python-контракте (прецедент
`endpoint_order` / shift bounds).

### Python

- `SQRT_FULL_OUTWARD_ENCLOSURE_CLAIM =
  'kernel.sqrt_full_outward_enclosure.v1'`.
- `_SQRT_FULL_SPEC` (`external_hypotheses = ()`, 17 checked facts).
- `sqrt_full_outward_enclosure_facts`: точный `Fraction`-пересчёт split
  `x = y·4^k`, bracket `1 ≤ y ≤ 4`, `x ≥ 1`, square brackets,
  scaled комбинации `2^k·lo_y` / `2^k·hi_y`, двух концов и `inRange`.
- `check_sqrt_full_outward_enclosure_proof` + запись в
  `_TRUSTED_BASE_CHECKERS`.
- `scaling_shift_bounded` (`k ≤ 16`) — checker-only resource bound
  (Lean-теорема общая по `k`).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 103.
- `proofs/toolchain.json`: +1 allowed claim, 97 → 98.
- `proofs/lakefile.toml`: root `kernel.SqrtFullOutwardEnclosure`.
- manifest (96 proof files, 103 теоремы) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_sqrt_full_outward_enclosure_core.py` (20 тестов): экспорт,
spec, trusted-base, 5 ветвей (one/four/mid/big/higher), отрицательные
(split, combination, bracket, `x ≥ 1`, nonneg, shift bound, scaling wire,
hardening, envelope, hash), документационный контракт и CI matrix.

## 3. Что slice НЕ делает

- НЕ снимает non-claims (все 7 сохранены; `global_argument_reduction`
  остаётся excluded).
- НЕ трогает `sqrt_outward_rounding` (остаётся как есть).
- НЕ трогает `_TRUSTED_BASE_BOUNDARY`, stage/status manifest,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Кандидаты: q-независимая tight-версия sin/cos, либо начало scoped
сборки Level 3 (только по отдельному решению владельца). Level 3/4 не
объявляется без отдельного решения владельца.
