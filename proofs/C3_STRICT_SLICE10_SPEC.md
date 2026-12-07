# C3-strict slice 10 — sqrt tight enclosure (spec)

Дата: 2026-12-08.
Baseline: `42ed7e6` (C4-strict slice 15 зелёный на 3 ОС).
Десятый proof slice строгого пути C3: tight-бракет для `Real.sqrt` на
приведённом интервале `[1, 4]` с разбиением в рациональной точке `9/4`.

## 1. Что уже есть (измерено, не предполагается)

- `sqrt_rational_witness_enclosure` — square bracket `lo² ≤ x ≤ hi²`
  для любого неотрицательного `x` (Mathlib `Real.sq_sqrt`,
  `Real.sqrt_le_left`).
- `sqrt_outward_rounding` — композиция с bounded rounding.
- `sqrt_full_outward_enclosure` (slice 9) — full-range через точное
  масштабирование `x = y·4^k` с `1 ≤ y ≤ 4`, но концы свидетеля
  `lo_y/hi_y` там произвольные (только square bracket).
- Mathlib: `Real.sqrt_le_sqrt`, `Real.one_le_sqrt`, `Real.sqrt_sq`.

**Не доказано**: tight-бракет на `[1, 4]` без обращения к трансцендентным
константам вне рациональных свидетелей; full-range композиция tight-бракета
с масштабированием slice 9.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/SqrtTightEnclosure.lean`:

```text
theorem sqrt_tight_bracket (y : ℚ),
    1 ≤ y ≤ 4
────────────────────────────────────────────────────────────
(if y ≤ 9/4 then 1 else 3/2) ≤ Real.sqrt y
  ∧ Real.sqrt y ≤ (if y ≤ 9/4 then 3/2 else 2)
```

```text
theorem sqrt_tight_outward_enclosure
    (format : RoundingFormat) (y : ℚ),
    1 ≤ y ≤ 4, lo hi : ℚ,
    lo ≤ branch_lower(y), branch_upper(y) ≤ hi
────────────────────────────────────────────────────────────
roundDown lo ≤ Real.sqrt y ≤ roundUp hi
```

где `branch_lower/high` — `[1, 3/2]` при `y ≤ 9/4`, `[3/2, 2]` иначе.
Ключевые факты: `Real.sqrt (9/4) = 3/2` (через `(3/2)² = 9/4` и
`Real.sqrt_sq`), монотонность `Real.sqrt_le_sqrt`, `(Real.one_le_sqrt)`
для левой границы `1`. Рационально-вещественные переходы для `9/4`
и `3/2` идут через умножение на 4/2 + `nlinarith`/`linarith`
(`exact_mod_cast` напрямую не закрывает дроби вида `(9:ℚ)/4 ≤ y`).
Без `sorry`/`admit`/`axiom`/`unsafe`.

### Python

- `SQRT_TIGHT_OUTWARD_ENCLOSURE_CLAIM =
  'kernel.sqrt_tight_outward_enclosure.v1'`.
- `_SQRT_TIGHT_SPEC` (`external_hypotheses = ()`, 9 checked facts:
  wire parsed, format unit/steps positive, `1 ≤ y ≤ 4`,
  `lo ≤ low(y)`, `high(y) ≤ hi`, in-range, holds).
- Facts: точный `Fraction`-пересчёт ветки (`9/4`), концов и in-range
  через `_format_limit`; checker с plain-builtin envelope/wire;
  trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 119
  (`excluded_claims` = 7, те же что slice 9).
- `proofs/toolchain.json`: +1 allowed claim, 113 → 114.
- `proofs/lakefile.toml`: root `kernel.SqrtTightEnclosure`.
- manifest (112 proof files, 119 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_sqrt_tight_outward_enclosure_core.py`
(16 тестов): экспорт, spec, trusted-base, 5 ветвей
(one/low/split/high/four), отрицательные (branch endpoints,
bracket, wire hardening, envelope, hash), документационный контракт
и CI matrix.

## 3. Что slice НЕ делает (честная граница C3 strict)

- НЕ снимает non-claims (все 7 сохранены; `global_argument_reduction`
  остаётся excluded).
- НЕ трогает `sqrt_outward_rounding`, `sqrt_full_outward_enclosure`.
- НЕ заявляет full-range композицию tight-бракета с масштабированием
  slice 9 (кандидат slice 11).
- НЕ трогает `_TRUSTED_BASE_BOUNDARY`, stage/status manifest,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Кандидаты: full-range композиция tight-бракета с масштабированием
slice 9, либо начало scoped сборки Level 3 (только по отдельному решению
владельца). Level 3/4 не объявляется без отдельного решения владельца.
