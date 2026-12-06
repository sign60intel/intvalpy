# WP-L4-1 slice 35 — exp outward rounding (spec)

Дата: 2026-12-06.
Baseline: `3d2a15a` (Level 4 scoped declaration).
Триггер: явное решение владельца «сначала WP-4, начнём с exp» — первый
slice строгого пути Level 3.

## 1. Что уже есть (измерено, не предполагается)

WP-4 (scoped) закрыт четырьмя slice'ами (sqrt, exp, log, cos, sin) —
rational witness enclosures. Каждый доказывает `lo ≤ f(x) ≤ hi` для
supplied witnesses на ограниченном домене, используя готовые Mathlib-оценки
(`Real.sqrt` bounds, `Real.exp_bound`, `Real.log_eq_two_mul_artanh`,
alternating series для cos/sin).

**Не доказано**: directed (outward) rounding `roundDown(f(x)) ≤ f(x) ≤
roundUp(f(x))` поверх рационального bracket. Именно это — P1-2/C3 в строгом
смысле.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/ExpOutwardRounding.lean`, теорема
`exp_outward_rounding`:

```text
format : RoundingFormat, argument : ℚ, order : ℕ,
|argument| ≤ 1, 0 < order, lo hi : ℚ,
inRange format lo, inRange format hi,
lo ≤ S_n(argument) - R_n(argument),
S_n(argument) + R_n(argument) ≤ hi
────────────────────────────────────────────────────────────
roundDown format lo ≤ Real.exp argument ≤ roundUp format hi
```

где `S_n` — рациональная частичная сумма Тейлора, `R_n =
|argument|^n·(n+1)/(n!·n)`. Доказательство **композирует**
`exp_rational_witness_enclosure` (уже принята) с `roundDown_le`/`le_roundUp`
из `OutwardRounding.lean`. Никаких `sorry`/`admit`/`unsafe`/`axiom`;
доверенные аксиомы — только `Classical.choice`, `propext`, `Quot.sound`.

### Python

- `EXP_OUTWARD_ROUNDING_CLAIM = 'kernel.exp_outward_rounding.v1'`.
- `_EXP_OUTWARD_ROUNDING_SPEC` (`external_hypotheses = ()`).
- `exp_outward_rounding_facts`: точный пересчёт `Fraction`-арифметикой —
  частичная сумма, остаток, witness-неравенства, положительность
  `format_unit`/`format_steps`, `inRange`, `roundDown`/`roundUp` и
  directed-неравенства.
- `check_exp_outward_rounding_proof`: recompute всех declared facts,
  контракт-поля, exact built-in wire.
- Регистрация в `_TRUSTED_BASE_CHECKERS`; экспорт из
  `intvalpy.kernel.__init__`.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема (`kernel.exp_outward_rounding.v1`),
  всего 90.
- `proofs/toolchain.json`: +1 allowed claim, 84 → 85.
- `proofs/lakefile.toml`: root `kernel.ExpOutwardRounding`.
- manifest и `doc/src/proof_specs.rst` регенерированы.

### Тесты

`test/test_exp_outward_rounding_core.py` (20 тестов): экспорт, spec,
trusted-base, положительный сертификат, отрицательные (witness, unit ball,
order/unit/steps, in-range, directed, wire hardening, envelope, hash),
документационный контракт и CI matrix.

## 3. Что slice НЕ делает

- НЕ снимает non-claims (`machine_checked_transcendental_theorems`,
  `machine_checked_series_remainders`, `transcendental_operations`,
  `global_argument_reduction`, `IEEE_754_rounding`,
  `verified_compiled_kernel`, `verified_libm_conformance`,
  `Cython_extension_conformance`) — они остаются в `excluded_claims`.
- НЕ трогает `_TRUSTED_BASE_BOUNDARY` и `_RATIONAL_WITNESS_*` глобально.
- НЕ трогает Level 3/4 closure-документы, stage/status manifest,
  freeze-tag, `verified`-ID.
- НЕ добавляет `verified` ID и не объявляет Level 3/4.

## 4. Дальнейший шаг (после зелёного CI)

1. `log` outward rounding (та же схема, `log_artanh_tail` + directed bounds).
2. `sin`/`cos` outward rounding (alternating remainder + directed bounds).
3. `sqrt` outward rounding.
4. После всех четырёх — снять общие non-claims (`machine_checked_*`,
   `transcendental_operations`, `global_argument_reduction`) и
   `_RATIONAL_WITNESS_BROAD_HYPOTHESIS` отдельными slices, с обновлением
   role-checker.
5. WP-5 compiled conformance, затем F-04/C6, F-05, C10/D6.
