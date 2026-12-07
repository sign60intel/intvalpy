# C3-strict slice 8 — log full-range outward enclosure (spec)

Дата: 2026-12-07.
Baseline: `493d123` (slice 7 зелёный на 3 ОС; `LEAN_VERDICT_GREEN`).
Восьмой proof slice: перенос full-range композиции на `Real.log` через
точную dyadic-редукцию.

## 1. Что уже есть (измерено, не предполагается)

- `log_artanh_tail_rational_witness_enclosure` — artanh-tail bracket на
  `[1, 2]` (Mathlib `Real.log_eq_two_mul_artanh`, готовые tail bounds).
- `log_outward_rounding` — композиция с bounded rounding, но только на
  `[1, 2]`.
- Mathlib: `Real.log_mul` (`log (x*y) = log x + log y`),
  `Real.log_zpow` (`log (x^n) = n * log x`), `Rat.cast_zpow`.

**Не доказано**: enclosure `Real.log` для произвольного положительного
рационального аргумента (вне `[1, 2]`).

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/LogFullOutwardEnclosure.lean`:

```text
theorem log_dyadic_reduction
    (x y : ℚ) (k : ℤ) (0 < x) (0 < y) (split : x = y * 2^k) :
    Real.log x = Real.log y + k * Real.log 2
```

```text
theorem log_full_outward_enclosure
    (format : RoundingFormat) (x y : ℚ) (k : ℤ) (order : ℕ), 0 < order,
    x = y * 2^k, 0 < x, 1 ≤ y ≤ 2,
    lo_y hi_y lo2 hi2 : ℚ,
    lo_y ≤ ArtanhTail(y), ArtanhTail(y) ≤ hi_y,
    lo2 ≤ ArtanhTail(2), ArtanhTail(2) ≤ hi2,
    lo hi : ℚ, inRange format lo hi,
    lo ≤ lo_y + k*(if 0 ≤ k then lo2 else hi2),
    hi_y + k*(if 0 ≤ k then hi2 else lo2) ≤ hi
────────────────────────────────────────────────────────────
roundDown lo ≤ Real.log x ≤ roundUp hi
```

где `ArtanhTail(a)` — дословно artanh-tail bracket свидетеля
(`2·Σ z^(2i+1)/(2i+1)`, `z = (a−1)/(a+1)`, плюс остаток
`2·z^(2·order+1)/(1−z²)`).
Доказательство: `log_dyadic_reduction` даёт
`log x = log y + k·log 2` (cast `Rat.cast_mul`/`Rat.cast_zpow`,
`Real.log_mul` с `y ≠ 0`, `2^k ≠ 0` через `zpow_ne_zero`,
`Real.log_zpow`); свидетели дают `lo_y ≤ log y ≤ hi_y`,
`lo2 ≤ log 2 ≤ hi2`; знак `k` выбирает корректный конец
(`mul_le_mul_of_nonneg_left` при `0 ≤ k`,
`mul_le_mul_of_nonpos_left` при `k < 0`); затем linarith;
финал — `roundDown_le`/`le_roundUp`. Без `sorry`/`admit`/`axiom`/
`unsafe`; `if_pos`/`if_neg` заменены на `ite_eq_left`/`ite_eq_right`.

### Python

- `LOG_FULL_OUTWARD_ENCLOSURE_CLAIM =
  'kernel.log_full_outward_enclosure.v1'`.
- `_LOG_FULL_SPEC` (`external_hypotheses = ()`, 19 checked facts).
- `log_full_outward_enclosure_facts`: точный `Fraction`-пересчёт split
  `x = y·2^k` (отрицательные `k` дают точные степени двойки в
  знаменателе), artanh-tail brackets при `y` и при `2`, sign-selected
  комбинации, двух концов и `inRange`.
- `check_log_full_outward_enclosure_proof` + запись в
  `_TRUSTED_BASE_CHECKERS`.
- `dyadic_shift_bounded` (`|k| ≤ 32`) — checker-only resource bound для
  точной степени (Lean-теорема общая по `k`; прецедент `endpoint_order`).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 102.
- `proofs/toolchain.json`: +1 allowed claim, 96 → 97.
- `proofs/lakefile.toml`: root `kernel.LogFullOutwardEnclosure`.
- manifest (95 proof file, 102 теоремы) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_log_full_outward_enclosure_core.py` (20 тестов): экспорт, spec,
trusted-base, 6 ветвей (base/up/down/one/two/small), отрицательные
(split, combination, flipped endpoint при `k < 0`, bracket, positivity,
shift bound, dyadic/order wire, hardening, envelope, hash),
документационный контракт и CI matrix.

## 3. Что slice НЕ делает

- НЕ снимает non-claims (все 7 сохранены; `global_argument_reduction`
  остаётся excluded — речь о точной dyadic-редукции, не о libm-style
  global reduction).
- НЕ трогает `log_outward_rounding` (`[1, 2]` claim остаётся).
- НЕ трогает `_TRUSTED_BASE_BOUNDARY`, stage/status manifest,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Кандидаты: q-независимая tight-версия sin/cos, либо начало scoped
Level 3 сборки (только по отдельному решению владельца). Level 3/4 не
объявляется без отдельного решения владельца.
