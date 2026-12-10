# C3-strict slice 15 — log tight full-range enclosure (spec)

Дата: 2026-12-10.
Baseline: `6d4a7d4` (C3-strict slice 14, CI 3/3).
Пятнадцатый proof slice строгого пути C3 (WP-4, элементарные функции):
второй из остатка «exp/log tight», названного в SPEC slice 13.

## 1. Проектное решение

По аналогии с exp tight (slice 14): фиксированный branch-бракет на
приведённом интервале `[1, 2]`:

```text
[1, 3/2] : [0, 1/2]
[3/2, 2] : [3/10, 7/10]
```

Верхняя граница `log (3/2) ≤ 1/2` — из `Real.log_le_sub_one_of_pos`
(строго `Real.log_lt_sub_one_of_pos`, поскольку `3/2 ≠ 1`).
Нижняя `log (3/2) ≥ 3/10`: `log 3 ≥ 1` из `Real.exp_one_lt_three` и
`Real.le_log_iff_exp_le`; `log 3 = log 2 + log (3/2)`; `log 2 < 7/10`
(`Real.log_two_lt_d9`), откуда `log (3/2) > 1 - 7/10 = 3/10`.
`log 2` фиксируется как `[693/1000, 7/10]` (`Real.log_two_gt_d9`,
`Real.log_two_lt_d9`).

Full-range — точная dyadic-редукция slice 8 `x = y·2^k`,
`1 ≤ y ≤ 2`; знак `k` выбирает конец для `log 2`. Концы
`low(y) + k·lo2` / `high(y) + k·hi2` (с перестановкой для `k < 0`)
вычисляются теоремой и округляются `roundDown`/`roundUp`. Сертификат
лишь подтверждает split, branch и вычисленные концы.

## 2. Lean

Новый файл `proofs/kernel/LogTightFullOutwardEnclosure.lean`:

```text
def logTightLow (y : ℚ) : ℚ := if y ≤ 3/2 then 0 else 3/10
def logTightHigh (y : ℚ) : ℚ := if y ≤ 3/2 then 1/2 else 7/10
def logTightLow2 : ℚ := 693/1000
def logTightHigh2 : ℚ := 7/10

theorem log_two_tight_bounds :
    (693/1000 : ℝ) < Real.log 2 ∧ Real.log 2 < 7/10

theorem log_three_halves_bounds :
    (3/10 : ℝ) < Real.log (3/2) ∧ Real.log (3/2) < 1/2

theorem log_tight_bracket (y : ℚ) (1 ≤ y ≤ 2) :
    (logTightLow y : ℝ) ≤ Real.log y ≤ (logTightHigh y : ℝ)

theorem log_tight_full_outward_enclosure
    (format : RoundingFormat) (x y : ℚ) (k : ℤ),
    x = y·2^k, 0 < x, 1 ≤ y ≤ 2,
    inRange format (logTightLowCombined y k),
    inRange format (logTightHighCombined y k)
────────────────────────────────────────────────────────────
roundDown format (logTightLowCombined y k) ≤ Real.log x
  ∧ Real.log x ≤ roundUp format (logTightHighCombined y k)
```

`logTightLowCombined`/`logTightHighCombined` — sign-selected
комбинации (`if 0 ≤ k then lo2 else hi2` и наоборот). Импорт
`Mathlib.Analysis.Complex.ExponentialBounds` (для `log_two_gt_d9`,
`log_two_lt_d9`, `exp_one_lt_three`). Известная ловушка (slice 14):
`Real.log (2 * 3/2)`-переписывание и strict-границы; решено через
`conv_lhs` и `log_lt_sub_one_of_pos`. Без
`sorry`/`admit`/`axiom`/`unsafe`; локальный `lake build` — exit 0
(4613 jobs).

## 3. Python

- `LOG_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM =
  'kernel.log_tight_full_outward_enclosure.v1'`.
- `_LOG_TIGHT_FULL_SPEC` (`external_hypotheses = ()`, 14 checked facts):
  wire/format/shift/split/positivity/bracket, `lower_branch_recomputed`,
  `upper_branch_recomputed`, `lower_combined_matches`,
  `upper_combined_matches`, `lower_in_range`, `upper_in_range`, holds.
- Facts: branch `_log_tight_branch(reduced)` и sign-selected combined
  концы `low + k·693/1000` / `high + k·7/10` ( swapped для `k < 0`)
  пересчитываются точной `Fraction`-арифметикой; shift `|k| ≤ 32`
  (checker-only resource bound, Lean общий по `k`).
- Checker с plain-builtin envelope/wire; trusted-base, экспорт.

## 4. Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 172.
- `proofs/toolchain.json`: +1 allowed claim, 166 → 167.
- `proofs/lakefile.toml`: root `kernel.LogTightFullOutwardEnclosure`.
- manifest (165 proof files, 172 теорема) и `doc/src/proof_specs.rst`
  регенерированы.

## 5. Тесты

`test/test_log_tight_full_outward_enclosure_core.py` (24 теста):
branch-границы, shifts `−2..2`, split/endpoint tamper, positivity,
in-range, wire hardening, envelope, hash, direct/trusted parity,
документационный контракт и CI matrix. 24/24 с первого прогона.

## 6. Что slice НЕ делает

- НЕ снимает non-claims (7 токенов, те же что у slice 8:
  `verified_compiled_kernel`, `IEEE_754_rounding`,
  `Cython_extension_conformance`, `transcendental_operations`,
  `machine_checked_series_remainders`, `verified_libm_conformance`,
  `global_argument_reduction`).
- НЕ закрывает `machine_checked_transcendental_theorems` (системный
  уровень) — остаётся non-claim.
- НЕ трогает slices 8/36, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение, overflow/underflow,
  subnormal, NaN/Infinity, libm-style global reduction.

## 7. Дальнейший шаг

WP-4 elementary completeness: C3 strict теперь имеет tight/full
enclosure для sin/cos (slices 4, 6, 11–13), exp (7, 14) и log (8, 15),
sqrt (9–11). Остаётся governance-решение по
`machine_checked_transcendental_theorems` (системный non-claim) и
фиксация elementary completeness в coverage-документе; Level 3/4 не
объявляется без отдельного решения владельца.
