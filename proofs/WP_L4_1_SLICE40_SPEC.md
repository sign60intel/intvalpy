# WP-L4-1 slice 40 — removal of the `machine_checked_series_remainders` non-claim (spec)

Дата: 2026-12-06.
Baseline: `018e14c` (slice 39, sqrt outward rounding; CI run 47601218721 —
3-OS green без rerun).

## 1. Что меняет slice

После принятия directed-rounding теорем для `exp`, `log` (artanh tail), `cos`
и `sin`, их рациональные witness'ы и outward-rounding теоремы опираются на
Mathlib `Real.exp_eq_tsum`/`alternating_series_error_bound`/
`Real.cos_eq_tsum`/`Real.sin_eq_tsum` и `Real.sin_neg` — машинно-проверенные
оценки остатка ряда. Поэтому токен `machine_checked_series_remainders`
перестаёт быть non-claim **там, где есть proof** (WP-4 exit).

### Что снято

- `'machine_checked_series_remainders'` убран из `excluded_claims` 8 теорем:
  - `kernel.exp_rational_witness_enclosure.v1`
  - `kernel.exp_outward_rounding.v1`
  - `kernel.log_artanh_tail_rational_witness_enclosure.v1`
  - `kernel.log_outward_rounding.v1`
  - `kernel.cos_rational_witness_enclosure.v1`
  - `kernel.cos_outward_rounding.v1`
  - `kernel.sin_rational_witness_enclosure.v1`
  - `kernel.sin_outward_rounding.v1`
- Соответствующие `_NON_CLAIMS`-кортежи в `intvalpy/kernel/proof_carrying.py`
  (exp/log/cos/sin) обновлены; outward-rounding спеки наследуют их.
- `proofs/theorem_registry.json`, `proofs/theorem_manifest.json`,
  `doc/src/proof_specs.rst` регенерированы.
- Тестовые `EXCLUDED_CLAIMS` в 8 core-модулях синхронизированы.

### Что НЕ снято (остаётся non-claim)

- `transcendental_operations` — теоремы ограничены unit-ball / nonnegative
  областью и не являются общими transcendental-операциями.
- `global_argument_reduction` — не реализовано.
- `machine_checked_series_remainders` остаётся non-claim для `sqrt`
  (не использует ряд) и на системном уровне
  (`_TRUSTED_BASE_BOUNDARY`, `_RATIONAL_WITNESS_BOUNDARY_EXCLUSIONS`).
- `machine_checked_transcendental_theorems` (системный уровень) — не снят.

Role-checker (`rational_witness_role`) не трогается.

## 2. Что slice НЕ делает

- НЕ меняет stage/status manifest (`stage6` / `scoped_only`).
- НЕ добавляет `verified`-ID.
- НЕ трогает freeze-tag, Level 3/4 closure-документы.
- НЕ расширяет non-claims скрыто: снятие явно ограничено 8 теоремами и
  одним токеном.
