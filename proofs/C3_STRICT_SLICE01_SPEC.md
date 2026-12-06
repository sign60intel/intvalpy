# C3-strict slice 1 — sin/cos period reduction (spec)

Дата: 2026-12-06.
Baseline: `7fce70a` (C3-strict spike D3; CI green).
Первый proof slice строгого пути C3 (WP-4-расширение, элементарные функции
вне unit-ball).

## 1. Что уже есть (измерено, не предполагается)

Mathlib покрывает reduction (проверено grep по pinned rev в spike):
`sin_sub_int_mul_two_pi` / `cos_sub_int_mul_two_pi` (`(x, n : ℤ)`),
`pi_gt_d20` / `pi_lt_d20`, `sin_pi_sub` / `cos_pi_sub`,
`strictMonoOn_sin` на `[-π/2, π/2]`, `abs_sin_le_one` и др.

**Не доказано**: machine-checked stripping целых периодов `2π` с
рациональным reduction-свидетелем (выбор `n`, `r = x - n·q`,
`|r| ≤ q/2`), residual-оценкой и reduced-range-рамкой.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/SinCosPeriodReduction.lean`:
- литералы `twoPiLo`/`twoPiHi` (`628318530717958647692/10^20`,
  `...694/10^20`), леммы `twoPiLo_le_two_pi` / `twoPiHi_ge_two_pi`
  из `pi_gt_d20` / `pi_lt_d20` (модуль `Real.Pi.Bounds` добавлен в
  `KernelMathlib` по его же правилу);
- теорема `sin_cos_period_reduction`:

```text
x q r : ℚ, n : ℤ,
twoPiLo ≤ q ≤ twoPiHi, r = x - n*q, |r| ≤ q/2
────────────────────────────────────────────────────────────
sin x = sin(x - n·(2π)) ∧ cos x = cos(x - n·(2π)) ∧
|(x - n·(2π)) - r| ≤ |n|·(Hi - Lo) ∧
|x - n·(2π)| ≤ q/2 + |n|·(Hi - Lo)
```

Доказательство — Mathlib-периодичность + рациональная арифметика
(`ring`, `linarith`, `exact_mod_cast`); без `sorry`/`admit`/`unsafe`/`axiom`.

### Python

- `SIN_COS_PERIOD_REDUCTION_CLAIM = 'kernel.sin_cos_period_reduction.v1'`.
- `_PERIOD_REDUCTION_SPEC` (`external_hypotheses = ()`, 6 checked facts).
- `sin_cos_period_reduction_facts`: точный `Fraction`-пересчёт
  period-bounds (фиксированные d20-литералы), `r = x - n*q`, quality
  `|r| ≤ q/2`; `_period_reduction_integer` принимает любой знак
  (`type(x) is int`, без подклассов).
- `check_sin_cos_period_reduction_proof` + запись в `_TRUSTED_BASE_CHECKERS`.

### Реестр и тулинг

- `theorem_registry.json`: +1 теорема, всего 95.
- `toolchain.json`: +1 allowed claim, 89 → 90.
- `lakefile.toml`: root `kernel.SinCosPeriodReduction`.
- manifest и `doc/src/proof_specs.rst` регенерированы.

### Тесты

`test/test_sin_cos_period_reduction_core.py` (20 тестов): экспорт, spec,
trusted-base, положительный/отрицательный/нулевой сертификаты,
отрицательные (period-bounds, reduced, quality, count-тип, wire hardening,
envelope, hash), документационный контракт и CI matrix.

## 3. Что slice НЕ делает

- НЕ снимает non-claims (все 7 сохранены, включая `global_argument_reduction`
  и `machine_checked_series_remainders` — ряд не используется).
- НЕ трогает `_TRUSTED_BASE_BOUNDARY`, stage/status manifest, freeze-tag,
  `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет enclosure на приведённом аргументе (следующие slices:
  симметрия → монотонный кусок → outward enclosure) и НЕ является
  global reduction.

## 4. Дальнейший шаг (после зелёного CI)

Slice 2: симметрия `sin(π - x)`/`cos(π - x)` + сведение к `[-π/2, π/2]`.
Затем monotone-piece enclosure и композиция с outward-моделью.
