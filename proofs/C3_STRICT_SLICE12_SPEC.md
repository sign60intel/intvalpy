# C3-strict slice 12 — q-independent monotone ring (spec)

Дата: 2026-12-08.
Baseline: `62c20fd` (C3-strict slice 11 зелёный на 3 ОС).
Двенадцатый proof slice строгого пути C3: q-независимая версия
tight-монотонного кольца slice 5 (задокументированный кандидат
из slice 6).

## 1. Что уже есть (измерено, не предполагается)

- `sin_cos_monotone_ring_enclosure` (slice 5) — tight-бракет на
  `1 ≤ |s| ≤ piHalfLo` с захардкоженным `piHalfLo = twoPiLo / 4`
  (Lean-определение).
- Mathlib: монотонность sin/cos, `piHalfLo_le_pi_div_two`,
  alternating-tail свидетели при `1`.
- `_RING_PI_HALF_LO = _PERIOD_TWO_PI_LO / 4` в Python — тот же литерал,
  что `twoPiLo` в Lean (`628318530717958647692 / 10^20`).

**Не доказано**: версия кольца с проверяемой, а не захардкоженной
границей; всё остальное — переиспользование slice 5.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/SinCosMonotoneRingQ.lean`:

```text
theorem sin_cos_monotone_ring_q_enclosure
    (s : ℚ) (order : ℕ) (0 < order),
    (p : ℚ) (p ≤ piHalfLo),
    sin1_lo/hi cos1_lo/hi : ℚ, (те же 4 witness-гипотезы, что slice 5),
    1 ≤ |s|, |s| ≤ p
────────────────────────────────────────────────────────────
(if 0 ≤ s then sin1_lo else -1) ≤ sin s
  ∧ sin s ≤ (if 0 ≤ s then 1 else -sin1_lo)
  ∧ 0 ≤ cos s ∧ cos s ≤ cos1_hi
```

Доказательство: `|s| ≤ piHalfLo` транзитивностью (`le_trans s_hi p_le`),
прямой вызов принятого slice 5. Без `sorry`/`admit`/`axiom`/`unsafe`.
По ходу: дословное копирование гигантских witness-гипотез slice 5 —
один лишний парен в остатке cos (`: ℚ))` вместо `: ℚ)`) найден диффом
против оригинала и исправлен.

### Python

- `SIN_COS_MONOTONE_RING_Q_CLAIM =
  'kernel.sin_cos_monotone_ring_q.v1'`.
- `_RING_Q_SPEC` (`external_hypotheses = ()`, 11 checked facts: зеркало
  slice 5 с `bound_within_ring` (`p ≤ twoPiLo/4`, пересчёт против
  литерала) вместо неявного литерала, и `ring_range_recomputed` как
  `1 ≤ |s| ≤ p` против входного `p`).
- Facts: новый вход `bound`; series/endpoint-пересчёты те же, что slice 5.
- Checker с plain-builtin envelope/wire; trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 121
  (`excluded_claims` = 7, те же что slice 5).
- `proofs/toolchain.json`: +1 allowed claim, 115 → 116.
- `proofs/lakefile.toml`: root `kernel.SinCosMonotoneRingQ`.
- manifest (114 proof files, 121 теорема) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_sin_cos_monotone_ring_q_core.py`
(18 тестов): экспорт, spec, trusted-base, 5 ветвей
(positive/negative/boundary/upper/tight — последняя со строго меньшим
`bound = 6/5`), отрицательные (bound выше `twoPiLo/4`, аргумент выше
`bound`, bracket, order, wire hardening, envelope, hash),
документационный контракт и CI matrix.

## 3. Что slice НЕ делает (честная граница C3 strict)

- НЕ снимает non-claims (все 7 сохранены; `global_argument_reduction`
  остаётся excluded).
- НЕ трогает slice 5 (`sin_cos_monotone_ring_enclosure` остаётся как есть).
- НЕ заявляет автоматический выбор `p` (p поставляется и проверяется,
  политика выбора — вне slice), compiled/IEEE-754/libm/fenv поведение.
- НЕ трогает `_TRUSTED_BASE_BOUNDARY`, stage/status manifest,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.

## 4. Дальнейший шаг (после зелёного CI)

Кандидаты: аналогичные q-независимые версии для других slices с
захардкоженными константами, exp/log tight (семантика неясна — сначала
spike), либо начало scoped сборки Level 3 (только по отдельному решению
владельца). Level 3/4 не объявляется без отдельного решения владельца.
