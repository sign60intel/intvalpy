# WP-L4-1 slice 36 — log outward rounding (spec)

Дата: 2026-12-06.
Baseline: `f7f2d24` (slice 35, exp outward rounding, 3-OS CI green).
Продолжение строгого пути Level 3 (WP-4, элементарные функции).

## 1. Что уже есть (измерено, не предполагается)

Slice 35 добавил `exp_outward_rounding` — композицию rational-witness
enclosure с directed rounding. Существующий `log_artanh_tail_rational_witness_enclosure`
доказывает `lo ≤ Real.log x ≤ hi` на `[1, 2]` через
`Real.log_eq_two_mul_artanh` и готовые artanh-tail оценки Mathlib.

**Не доказано**: directed (outward) rounding `roundDown(format, lo) ≤
Real.log x ≤ roundUp(format, hi)` поверх рационального bracket.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/LogOutwardRounding.lean`, теорема
`log_outward_rounding`:

```text
format : RoundingFormat, argument : ℚ, order : ℕ,
1 ≤ argument ≤ 2, 0 < order, lo hi : ℚ,
inRange format lo, inRange format hi,
lo ≤ 2·S_n(z),  2·S_n(z) + 2·R_n(z) ≤ hi,
  z = (argument-1)/(argument+1)
────────────────────────────────────────────────────────────
roundDown format lo ≤ Real.log argument ≤ roundUp format hi
```

Доказательство **композирует** принятую
`log_artanh_tail_rational_witness_enclosure` с `roundDown_le`/`le_roundUp`
из `OutwardRounding.lean`. Никаких `sorry`/`admit`/`unsafe`/`axiom`;
доверенные аксиомы — только `Classical.choice`, `propext`, `Quot.sound`.

### Python

- `LOG_OUTWARD_ROUNDING_CLAIM = 'kernel.log_outward_rounding.v1'`.
- `_LOG_OUTWARD_ROUNDING_SPEC` (`external_hypotheses = ()`, 16 checked facts).
- `log_outward_rounding_facts`: точный `Fraction`-пересчёт artanh-суммы,
  остатка, witness-неравенств, `inRange`, `roundDown`/`roundUp` и
  directed-неравенств.
- `check_log_outward_rounding_proof`: recompute всех declared facts,
  контракт-поля, exact built-in wire.
- Регистрация в `_TRUSTED_BASE_CHECKERS`; экспорт из
  `intvalpy.kernel.__init__`.
- Рефакторинг: общие helper'ы exp-slice переименованы
  `_exp_outward_limit/clamp/round_down/round_up` →
  `_format_limit/clamp/round_down/round_up` (обе теоремы используют один
  bounded directed-rounding формат). Поведение не меняется; exp-тесты
  остаются зелёными.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема (`kernel.log_outward_rounding.v1`),
  всего 91.
- `proofs/toolchain.json`: +1 allowed claim, 85 → 86.
- `proofs/lakefile.toml`: root `kernel.LogOutwardRounding`.
- manifest и `doc/src/proof_specs.rst` регенерированы.

### Тесты

`test/test_log_outward_rounding_core.py` (20 тестов): экспорт, spec,
trusted-base, положительный сертификат, отрицательные (witness, bracket,
order/unit/steps, in-range, directed, wire hardening, envelope, hash),
документационный контракт и CI matrix.

## 3. Что slice НЕ делает

- НЕ снимает non-claims (`verified_compiled_kernel`, `IEEE_754_rounding`,
  `Cython_extension_conformance`, `transcendental_operations`,
  `machine_checked_series_remainders`, `verified_libm_conformance`,
  `global_argument_reduction`) — они остаются в `excluded_claims`.
- НЕ трогает `_TRUSTED_BASE_BOUNDARY` и `_RATIONAL_WITNESS_*` глобально.
- НЕ трогает Level 3/4 closure-документы, stage/status manifest,
  freeze-tag, `verified`-ID.
- НЕ добавляет `verified` ID и не объявляет Level 3/4.

## 4. Дальнейший шаг (после зелёного CI)

1. `cos` outward rounding (alternating remainder + directed bounds).
2. `sin` outward rounding.
3. `sqrt` outward rounding.
4. После всех четырёх — снять общие non-claims (`machine_checked_*`,
   `transcendental_operations`, `global_argument_reduction`) и
   `_RATIONAL_WITNESS_BROAD_HYPOTHESIS` отдельными slices, с обновлением
   role-checker.
5. WP-5 compiled conformance, затем F-04/C6, F-05, C10/D6.
