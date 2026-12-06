# WP-L4-1 slice 39 — sqrt outward rounding (spec)

Дата: 2026-12-06.
Baseline: `c936b76` (slice 38, sin outward rounding; CI run 47598295341 —
3-OS green без rerun).
Завершение четвёрки directed-rounding теорем WP-4 (exp, log, cos, sin, sqrt).

## 1. Что уже есть (измерено, не предполагается)

`sqrt_rational_witness_enclosure` доказывает `lo ≤ Real.sqrt x ≤ hi` для
неотрицательного рационального `x` и рациональных `lo, hi` при
`0 ≤ lo`, `0 ≤ hi`, `lo² ≤ x`, `x ≤ hi²`, используя `Real.sq_sqrt` и
`Real.sqrt_le_left`.

**Не доказано**: directed (outward) rounding `roundDown(format, lo) ≤
Real.sqrt x ≤ roundUp(format, hi)` поверх рационального bracket.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/SqrtOutwardRounding.lean`, теорема
`sqrt_outward_rounding`:

```text
format : RoundingFormat, argument : ℚ, 0 ≤ argument,
lo hi : ℚ, 0 ≤ lo, 0 ≤ hi,
inRange format lo, inRange format hi,
lo² ≤ argument, argument ≤ hi²
────────────────────────────────────────────────────────────
roundDown format lo ≤ Real.sqrt argument ≤ roundUp format hi
```

Доказательство **композирует** принятую `sqrt_rational_witness_enclosure`
с `roundDown_le`/`le_roundUp` из `OutwardRounding.lean`. Никаких
`sorry`/`admit`/`unsafe`/`axiom`; доверенные аксиомы — только
`Classical.choice`, `propext`, `Quot.sound`.

### Python

- `SQRT_OUTWARD_ROUNDING_CLAIM = 'kernel.sqrt_outward_rounding.v1'`.
- `_SQRT_OUTWARD_ROUNDING_SPEC` (`external_hypotheses = ()`, 15 checked facts).
- `sqrt_outward_rounding_facts`: точный `Fraction`-пересчёт квадратного
  bracket, неотрицательности/порядка концов, `inRange`, `roundDown`/`roundUp`
  и directed-неравенств.
- `check_sqrt_outward_rounding_proof`: recompute всех declared facts,
  контракт-поля, exact built-in wire.
- Регистрация в `_TRUSTED_BASE_CHECKERS`; экспорт из
  `intvalpy.kernel.__init__`.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема (`kernel.sqrt_outward_rounding.v1`),
  всего 94.
- `proofs/toolchain.json`: +1 allowed claim, 88 → 89.
- `proofs/lakefile.toml`: root `kernel.SqrtOutwardRounding`.
- manifest и `doc/src/proof_specs.rst` регенерированы.

### Тесты

`test/test_sqrt_outward_rounding_core.py` (20 тестов): экспорт, spec,
trusted-base, положительный сертификат, отрицательные (square bracket,
nonnegative, endpoint order, unit/steps, in-range, directed, wire hardening,
envelope, hash), документационный контракт и CI matrix.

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

1. Отдельный slice: снять общие non-claims (`machine_checked_*`,
   `transcendental_operations`, `global_argument_reduction`) с пяти
   directed-rounding теорем и `_RATIONAL_WITNESS_BROAD_HYPOTHESIS`, с
   обновлением role-checker.
2. WP-5 compiled conformance.
3. F-04/C6, F-05, C10/D6.
