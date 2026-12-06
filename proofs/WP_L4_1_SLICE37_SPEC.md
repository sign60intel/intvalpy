# WP-L4-1 slice 37 — cos outward rounding (spec)

Дата: 2026-12-06.
Baseline: `a8a5554` (slice 36, log outward rounding; CI run 47592325934 —
3-OS green после rerun macOS).
Продолжение строгого пути Level 3 (WP-4, элементарные функции).

## 1. Что уже есть (измерено, не предполагается)

`cos_rational_witness_enclosure` доказывает `lo ≤ Real.cos x ≤ hi` на
`[0, 1]` через `Real.cos_eq_tsum` и `alternating_series_error_bound`:
симметричный остаток `R_n = x^(2n)/(2n)!`, bracket
`[S_n - R_n, S_n + R_n]`.

**Не доказано**: directed (outward) rounding `roundDown(format, lo) ≤
Real.cos x ≤ roundUp(format, hi)` поверх рационального bracket.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/CosOutwardRounding.lean`, теорема
`cos_outward_rounding`:

```text
format : RoundingFormat, argument : ℚ, order : ℕ,
0 ≤ argument ≤ 1, 0 < order, lo hi : ℚ,
inRange format lo, inRange format hi,
lo ≤ S_n - R_n,  S_n + R_n ≤ hi,
  S_n = Σ_{m<n} (-1)^m x^(2m)/(2m)!,  R_n = x^(2n)/(2n)!
────────────────────────────────────────────────────────────
roundDown format lo ≤ Real.cos argument ≤ roundUp format hi
```

Доказательство **композирует** принятую `cos_rational_witness_enclosure`
с `roundDown_le`/`le_roundUp` из `OutwardRounding.lean`. Никаких
`sorry`/`admit`/`unsafe`/`axiom`; доверенные аксиомы — только
`Classical.choice`, `propext`, `Quot.sound`.

### Python

- `COS_OUTWARD_ROUNDING_CLAIM = 'kernel.cos_outward_rounding.v1'`.
- `_COS_OUTWARD_ROUNDING_SPEC` (`external_hypotheses = ()`, 16 checked facts).
- `cos_outward_rounding_facts`: точный `Fraction`-пересчёт альтернирующей
  суммы, остатка, witness-неравенств, `inRange`, `roundDown`/`roundUp` и
  directed-неравенств.
- `check_cos_outward_rounding_proof`: recompute всех declared facts,
  контракт-поля, exact built-in wire.
- Регистрация в `_TRUSTED_BASE_CHECKERS`; экспорт из
  `intvalpy.kernel.__init__`.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема (`kernel.cos_outward_rounding.v1`),
  всего 92.
- `proofs/toolchain.json`: +1 allowed claim, 86 → 87.
- `proofs/lakefile.toml`: root `kernel.CosOutwardRounding`.
- manifest и `doc/src/proof_specs.rst` регенерированы.

### Тесты

`test/test_cos_outward_rounding_core.py` (20 тестов): экспорт, spec,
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

1. `sin` outward rounding (sign-oriented unit-ball bracket + directed bounds).
2. `sqrt` outward rounding.
3. После всех четырёх функций — снять общие non-claims
   (`machine_checked_*`, `transcendental_operations`,
   `global_argument_reduction`) и `_RATIONAL_WITNESS_BROAD_HYPOTHESIS`
   отдельными slices, с обновлением role-checker.
4. WP-5 compiled conformance, затем F-04/C6, F-05, C10/D6.
