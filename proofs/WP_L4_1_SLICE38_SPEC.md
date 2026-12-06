# WP-L4-1 slice 38 — sin outward rounding (spec)

Дата: 2026-12-06.
Baseline: `dbc758f` (slice 37, cos outward rounding; CI run 47595692599 —
3-OS green без rerun).
Продолжение строгого пути Level 3 (WP-4, элементарные функции).

## 1. Что уже есть (измерено, не предполагается)

`sin_rational_witness_enclosure` доказывает `lo ≤ Real.sin x ≤ hi` на
`|argument| ≤ 1` через `Real.sin_eq_tsum`,
`alternating_series_error_bound` и `Real.sin_neg`. Bracket
знак-ориентирован:
- `x ≥ 0`: `[S_n − R_n, S_n + R_n]`;
- `x < 0`: `[−(S_n + R_n), −(S_n − R_n)]`,
где `m = |x|`, `S_n = Σ_{i<n} (−1)^i m^(2i+1)/(2i+1)!`,
`R_n = m^(2n+1)/(2n+1)!`.

**Не доказано**: directed (outward) rounding `roundDown(format, lo) ≤
Real.sin x ≤ roundUp(format, hi)` поверх рационального bracket.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/SinOutwardRounding.lean`, теорема
`sin_outward_rounding`:

```text
format : RoundingFormat, argument : ℚ, order : ℕ,
|argument| ≤ 1, 0 < order, lo hi : ℚ,
inRange format lo, inRange format hi,
те же sign-oriented witness-неравенства, что у sin_rational_witness_enclosure
────────────────────────────────────────────────────────────
roundDown format lo ≤ Real.sin argument ≤ roundUp format hi
```

Доказательство **композирует** принятую `sin_rational_witness_enclosure`
с `roundDown_le`/`le_roundUp` из `OutwardRounding.lean`. Никаких
`sorry`/`admit`/`unsafe`/`axiom`; доверенные аксиомы — только
`Classical.choice`, `propext`, `Quot.sound`.

### Python

- `SIN_OUTWARD_ROUNDING_CLAIM = 'kernel.sin_outward_rounding.v1'`.
- `_SIN_OUTWARD_ROUNDING_SPEC` (`external_hypotheses = ()`, 16 checked facts).
- `sin_outward_rounding_facts`: точный `Fraction`-пересчёт magnitude,
  sign-branch bracket, witness-неравенств, `inRange`, `roundDown`/`roundUp`
  и directed-неравенств. Обе ветви (положительная и отрицательная)
  покрыты тестами.
- `check_sin_outward_rounding_proof`: recompute всех declared facts,
  контракт-поля, exact built-in wire.
- Регистрация в `_TRUSTED_BASE_CHECKERS`; экспорт из
  `intvalpy.kernel.__init__`.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема (`kernel.sin_outward_rounding.v1`),
  всего 93.
- `proofs/toolchain.json`: +1 allowed claim, 87 → 88.
- `proofs/lakefile.toml`: root `kernel.SinOutwardRounding`.
- manifest и `doc/src/proof_specs.rst` регенерированы.

### Тесты

`test/test_sin_outward_rounding_core.py` (23 теста): экспорт, spec,
trusted-base, положительный и отрицательный сертификаты, отрицательные
(witness, sign-branch flip, bracket, order/unit/steps, in-range, directed,
wire hardening, envelope, hash), документационный контракт и CI matrix.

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

1. `sqrt` outward rounding (последняя из четырёх элементарных функций).
2. После всех четырёх — снять общие non-claims (`machine_checked_*`,
   `transcendental_operations`, `global_argument_reduction`) и
   `_RATIONAL_WITNESS_BROAD_HYPOTHESIS` отдельными slices, с обновлением
   role-checker.
3. WP-5 compiled conformance, затем F-04/C6, F-05, C10/D6.
