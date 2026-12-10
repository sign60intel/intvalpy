# C3-strict slice 14 — exp tight full-range enclosure (spec)

Дата: 2026-12-10.
Baseline: `de88faa` (C3-strict slice 13, CI 3/3).
Четырнадцатый proof slice строгого пути C3 (WP-4, элементарные функции):
первый из остатка «exp/log tight», названного в SPEC slice 13.

## 1. Проектное решение: что значит «tight» для exp

Slices 7/35 принимают **произвольные** рациональные witness-концы
`lo_y/hi_y` на приведённом unit ball. «Tight» здесь — по аналогии с
sqrt tight (slices 10–11): **фиксированный рациональный branch-бракет**
на `[-1, 1]`, не зависящий от пользовательских witness-входов:

```text
[-1, -1/2] : [1/3, 2/3]
[-1/2, 0]  : [1/2, 1]
[0, 1/2]   : [1, 2]
[1/2, 1]   : [3/2, 3]
```

Константы доказываются из Mathlib:
- `Real.exp_one_gt_d9`, `Real.exp_one_lt_three` — оценки `e`;
- `exp (1/2)^2 = exp 1` (через `Real.exp_add`) — `3/2 < exp(1/2) < 2`;
- `Real.exp_neg` + `one_div_lt_one_div_of_lt` — `1/3 < exp(-1) < 1/2`
  и `1/2 < exp(-1/2) < 2/3`.

Full-range — точное удвоение `x = y·2^k` (принятая
`exp_doubling_reduction` из slice 7) и монотонность степени. В отличие
от slice 7, **концы не передаются сертификатом**: теорема сама
вычисляет `low(y)^(2^k)`, `high(y)^(2^k)` и округляет их
`roundDown`/`roundUp`. Сертификат лишь подтверждает split, branch и
вычисленные концы.

## 2. Lean

Новый файл `proofs/kernel/ExpTightFullOutwardEnclosure.lean`:

```text
def expTightLow (y : ℚ) : ℚ := ... (4 branches)
def expTightHigh (y : ℚ) : ℚ := ... (4 branches)

theorem exp_tight_bracket (y : ℚ) (|y| ≤ 1) :
    (expTightLow y : ℝ) ≤ Real.exp y ≤ (expTightHigh y : ℝ)

theorem exp_tight_full_outward_enclosure
    (format : RoundingFormat) (x y : ℚ) (k : ℕ),
    x = y·2^k, |y| ≤ 1,
    inRange format (expTightLow y ^ 2^k),
    inRange format (expTightHigh y ^ 2^k)
────────────────────────────────────────────────────────────
roundDown format (expTightLow y ^ 2^k) ≤ Real.exp x
  ∧ Real.exp x ≤ roundUp format (expTightHigh y ^ 2^k)
```

Прямой узкий импорт `Mathlib.Analysis.Complex.ExponentialBounds` (не
umbrella `Mathlib`, tripwire `test_kernel_narrow_imports` проходит) —
единственный способ получить `exp_one_gt_d9`/`exp_one_lt_three` без
изменения `KernelMathlib.lean`. Известная ловушка: `Real.exp (-1/2)`
парсится как `(-1)/2`, поэтому `Real.exp_neg` применяется через явный
`show (-1/2 : ℝ) = -(1/2)`; без этого — whnf-timeout. Без
`sorry`/`admit`/`axiom`/`unsafe`; локальный `lake build` — exit 0
(4613 jobs).

## 3. Python

- `EXP_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM =
  'kernel.exp_tight_full_outward_enclosure.v1'`.
- `_EXP_TIGHT_SPEC` (`external_hypotheses = ()`, 14 checked facts):
  wire/format/shift/split/unit-ball, `lower_branch_recomputed`,
  `upper_branch_recomputed`, `lower_power_matches`,
  `upper_power_matches`, `lower_power_nonnegative`, `lower_in_range`,
  `upper_in_range`, holds.
- Facts пересчитывают branch `_exp_tight_branch(reduced)` и оба конца
  `low^(2^k)`, `high^(2^k)` точной `Fraction`-арифметикой; shift ≤ 8
  (checker-only resource bound, Lean общий по `k`).
- Checker с plain-builtin envelope/wire; trusted-base, экспорт.

## 4. Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 171.
- `proofs/toolchain.json`: +1 allowed claim, 165 → 166.
- `proofs/lakefile.toml`: root `kernel.ExpTightFullOutwardEnclosure`.
- manifest (164 proof files, 171 теорема) и `doc/src/proof_specs.rst`
  регенерированы.

## 5. Тесты

`test/test_exp_tight_full_outward_enclosure_core.py` (23 теста):
обе ветки/границы branch, shifts 0–3, split/power tamper,
unit-ball, nonnegative lower, shift bound, in-range, wire hardening,
envelope, hash, direct/trusted parity, документационный контракт и
CI matrix. 23/23 после одной правки теста (выбор неверного
`lower_power` совпадал с корректным значением).

## 6. Что slice НЕ делает (честная граница)

- НЕ снимает non-claims (7 токенов, те же что у slice 7:
  `verified_compiled_kernel`, `IEEE_754_rounding`,
  `Cython_extension_conformance`, `transcendental_operations`,
  `machine_checked_series_remainders`, `verified_libm_conformance`,
  `global_argument_reduction`).
- НЕ закрывает exp/log tight целиком: log tight — отдельный slice 15.
- НЕ трогает slices 7/35, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение, overflow/underflow,
  subnormal, NaN/Infinity, libm-style global reduction.

## 7. Дальнейший шаг

Log tight (slice 15): фиксированный branch-бракет на `[1, 2]`
(`[1, 3/2] → [0, 1/2]`, `[3/2, 2] → [3/10, 7/10]`; нижняя граница
`log(3/2) = log 3 − log 2 ≥ 1 − log 2 > 3/10` из
`exp 1 < 3` и `log 2 < 7/10`), затем dyadic-редукция slice 8 и
`roundDown`/`roundUp` вычисленных концов. Level 3/4 не объявляется.
