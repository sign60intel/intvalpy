# C3-strict slice 7 — exp full-range outward enclosure (spec)

Дата: 2026-12-07.
Baseline: `89d0673` (slice 6 зелёный на 3 ОС; `LEAN_VERDICT_GREEN`).
Седьмой proof slice: перенос full-range композиции на `Real.exp` через
точное удвоение аргумента.

## 1. Что уже есть (измерено, не предполагается)

- `exp_rational_witness_enclosure` — Taylor/remainder bracket на unit ball
  `|argument| ≤ 1` (Mathlib `Real.exp_bound`).
- `exp_outward_rounding` — композиция с bounded rounding, но только на
  unit ball.
- Mathlib: `Real.exp_natCast_mul` (`exp (n * x) = exp x ^ n`),
  `pow_le_pow_left₀` (монотонность степени на неотрицательных основаниях),
  `Real.exp_pos`.

**Не доказано**: enclosure `Real.exp` для произвольного рационального
аргумента (вне unit ball).

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/ExpFullOutwardEnclosure.lean`:

```text
theorem exp_doubling_reduction
    (x y : ℚ) (k : ℕ) (split : x = y * 2^k) :
    Real.exp x = (Real.exp y) ^ (2^k)
```

```text
theorem exp_full_outward_enclosure
    (format : RoundingFormat) (x y : ℚ) (k order : ℕ), 0 < order,
    x = y * 2^k, |y| ≤ 1,
    lo_y hi_y : ℚ, 0 ≤ lo_y,
    lo_y ≤ Taylor(y) − Rem(y), Taylor(y) + Rem(y) ≤ hi_y,
    lo hi : ℚ, inRange format lo hi,
    lo ≤ lo_y^(2^k), hi_y^(2^k) ≤ hi
────────────────────────────────────────────────────────────
roundDown lo ≤ Real.exp x ≤ roundUp hi
```

где `Taylor(y) = Σ_{m<order} y^m/m!`, `Rem(y) = |y|^order·(order+1)/(order!·order)`.
Доказательство: `exp_doubling_reduction` даёт `exp x = exp y^(2^k)`;
unit-ball witness даёт `lo_y ≤ exp y ≤ hi_y`; `pow_le_pow_left₀` переносит
bracket на степень (нужно `0 ≤ lo_y` для нижней границы и `0 < exp y` для
верхней); затем `lo ≤ lo_y^(2^k) ≤ exp x ≤ hi_y^(2^k) ≤ hi`; финал —
`roundDown_le`/`le_roundUp`. Без `sorry`/`admit`/`axiom`/`unsafe`.

### Python

- `EXP_FULL_OUTWARD_ENCLOSURE_CLAIM =
  'kernel.exp_full_outward_enclosure.v1'`.
- `_EXP_FULL_SPEC` (`external_hypotheses = ()`, 17 checked facts).
- `exp_full_outward_enclosure_facts`: точный `Fraction`-пересчёт split
  `x = y·2^k`, unit-ball Taylor/remainder, power-bracket `[lo_y^(2^k),
  hi_y^(2^k)]`, двух концов и `inRange`.
- `check_exp_full_outward_enclosure_proof` + запись в
  `_TRUSTED_BASE_CHECKERS`.
- `doubling_shift_bounded` (`k ≤ 8`) — checker-only resource bound для
  точной степени (Lean-теорема общая по `k`; прецедент `endpoint_order`).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 101.
- `proofs/toolchain.json`: +1 allowed claim, 95 → 96.
- `proofs/lakefile.toml`: root `kernel.ExpFullOutwardEnclosure`.
- manifest (94 proof file, 101 теорема) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_exp_full_outward_enclosure_core.py` (19 тестов): экспорт, spec,
trusted-base, 5 ветвей (in_ball/positive/negative/larger/zero),
отрицательные (split, power, unit ball, nonnegative lo_y, shift bound,
doubling/order wire, hardening, envelope, hash), документационный
контракт и CI matrix.

## 3. Что slice НЕ делает

- НЕ снимает non-claims (все 7 сохранены; `global_argument_reduction`
  остаётся excluded — речь о точном рациональном удвоении, не о
  libm-style global reduction).
- НЕ трогает `exp_outward_rounding` (unit-ball claim остаётся).
- НЕ трогает `_TRUSTED_BASE_BOUNDARY`, stage/status manifest,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Slice 8 (кандидат): аналогичный full-range перенос для `Real.log`
(`log x = log y + k·log 2` с witness для `log 2`). Level 3/4 не
объявляется без отдельного решения владельца.
