# C3-strict slice 11 — sqrt tight full-range enclosure (spec)

Дата: 2026-12-08.
Baseline: `cb14f31` (C3-strict slice 10 зелёный на 3 ОС).
Одиннадцатый proof slice строгого пути C3: full-range композиция
tight-бракета slice 10 с точным масштабированием slice 9.

## 1. Что уже есть (измерено, не предполагается)

- `sqrt_full_outward_enclosure` (slice 9) — full-range через точное
  масштабирование `x = y·4^k` с `1 ≤ y ≤ 4`, но с произвольными
  square-bracket свидетелями `lo_y/hi_y`.
- `sqrt_tight_outward_enclosure` (slice 10) — tight-бракет на `[1, 4]`
  с разбиением в `9/4`: `[1, 3/2]` / `[3/2, 2]`.
- Mathlib: `Real.sqrt_mul`, `Real.sqrt_sq_eq_abs`, `Real.sqrt_le_sqrt`.

**Не доказано**: другие tight-разбиения; sqrt overflow/underflow;
композиция с битовой моделью binary64.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/SqrtTightFullOutwardEnclosure.lean`:

```text
theorem sqrt_tight_full_outward_enclosure
    (format : RoundingFormat) (x y : ℚ) (k : ℕ),
    x = y * 4^k, 0 ≤ y, 1 ≤ y ≤ 4,
    lo hi : ℚ,
    lo ≤ 2^k * branch_low(y), 2^k * branch_high(y) ≤ hi
────────────────────────────────────────────────────────────
roundDown lo ≤ Real.sqrt x ≤ roundUp hi
```

где `branch_low/high(y)` — `[1, 3/2]` при `y ≤ 9/4`, `[3/2, 2]` иначе.
Доказательство: `sqrt_scaling_reduction` (slice 9) даёт
`sqrt x = 2^k·sqrt y`; `sqrt_tight_bracket` (slice 10) даёт ветку;
`mul_le_mul_of_nonneg_left` с `2^k ≥ 0` переносит бракет;
финал — `roundDown_le`/`le_roundUp`. Переходы `3/2` через умножение
на 2 + `nlinarith`/`linarith` (прецедент slice 10).
Без `sorry`/`admit`/`axiom`/`unsafe`.

### Python

- `SQRT_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM =
  'kernel.sqrt_tight_full_outward_enclosure.v1'`.
- `_SQRT_TIGHT_FULL_SPEC` (`external_hypotheses = ()`, 13 checked facts:
  зеркало slice 9 с `lower/upper_combined_recomputed` через tight-ветку
  вместо `lo_y/hi_y`).
- Facts: точный `Fraction`-пересчёт split `x = y·4^k` (shift ≤ 16),
  `x ≥ 1`, `1 ≤ y ≤ 4`, tight-комбинации `2^k·low/high`, in-range;
  ветка вычисляется из `y`.
- Checker с plain-builtin envelope/wire; trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 120
  (`excluded_claims` = 7, те же что slices 9–10).
- `proofs/toolchain.json`: +1 allowed claim, 114 → 115.
- `proofs/lakefile.toml`: root `kernel.SqrtTightFullOutwardEnclosure`.
- manifest (113 proof files, 120 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_sqrt_tight_full_outward_enclosure_core.py`
(18 тестов): экспорт, spec, trusted-base, 6 ветвей
(one/low/split/high/mid/four), отрицательные (split, combination,
bracket, `x ≥ 1`, shift bound, scaling wire, hardening, envelope,
hash), документационный контракт и CI matrix.

## 3. Что slice НЕ делает (честная граница C3 strict)

- НЕ снимает non-claims (все 7 сохранены; `global_argument_reduction`
  остаётся excluded).
- НЕ трогает `sqrt_outward`, `sqrt_rational_witness`,
  `sqrt_outward_rounding`, `sqrt_full_outward_enclosure`,
  `sqrt_tight_outward_enclosure`.
- НЕ заявляет другие tight-разбиения, sqrt overflow/underflow,
  композицию с битовой моделью binary64.
- НЕ трогает `_TRUSTED_BASE_BOUNDARY`, stage/status manifest,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Sqrt-блок strict C3 закрыт: witness → rounding → full-range →
tight bracket → tight full-range. Кандидаты slice 12: sqrt
overflow/underflow policy, exp/log tight-версии по аналогии, либо
начало scoped сборки Level 3 (только по отдельному решению владельца).
Level 3/4 не объявляется без отдельного решения владельца.
