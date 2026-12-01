# WP-L4-1 slice 33 — zpow positivity extension import (spec)

Дата: 2026-12-02.
Baseline: `075cf1d` (slice 32). CI run 46765582123: Windows cache-gap ушёл
(сборка дошла до [2130/2180], ни одного `failed to read file`), но ubuntu
упал на элаборации: `Binary64OutOfRangeBoundary.lean:76:4: failed to prove
positivity` для `0 < (2 : ℚ) ^ ((bits.exponent : ℤ) - 1075)`.

## 1. Диагноз (точно, по вендоренному Mathlib @6c9a0a07)

Четыре точечные нехватки seed-списка slice 32 (все — ubuntu-ошибки run 46765582123):

1. `positivity` для `a ^ (n : ℤ)`: расширение объявлено в
   `Mathlib/Algebra/Order/Field/Power.lean` (`@[positivity _ ^ (_ : ℤ), ...]`,
   строка 126). Симптом: `Binary64OutOfRangeBoundary.lean:76:4: failed to
   prove positivity`.
2. `Finset.min'`/`max'` + `min'_le`/`le_max'`: живут в
   `Mathlib/Data/Finset/Max.lean` (def `max'` строка 134, `min'_le` следом).
   Симптом: `MultiBoxHullEnclosure.lean:58:17: Invalid field 'min''` +
   `Unknown constant 'Finset.min'_le'`.
3. Трансцендентные ряды (`Real.sin/cos/exp/log/sqrt/artanh`,
   `cos_eq_tsum`, `summable_pow_div_factorial`, `log_eq_two_mul_artanh`,
   `sqrt_le_iff`, ...): покрываются 7 seed'ами
   `Analysis.SpecialFunctions.{Trigonometric.{Basic,Series}, Log.Basic,
   Exp, Exponential, Sqrt, Artanh}` (все пути проверены существованием;
   пре-маппинг по 7 witness/transfer-файлам — других Mathlib-зависимостей
   у них нет). Симптом: класс ошибок 11 упавших witness/transfer-target'ов
   run 1 (точные строки — из присланного лога).

При зонтичном импорте всё подтягивалось автоматически. Доказательства
не переписываются — чинятся именно зависимости.

4. `∑'`-нотация (`missing end of character literal` — парсер видит `∑`
без нотации и давится на `'`): объявлена в
`Mathlib.Topology.Algebra.InfiniteSum.Defs` (строка 163) + API в
`.Basic`. Без прямого импорта нотация недоступна (транзитивного
присутствия в замыкании недостаточно — проверено walk'ом: модули УЖЕ были
в замыкании через Analysis-seeds, а нотации не было). Симптом:
`SinRationalWitness.lean:93:20`, `CosRationalWitness.lean:61:20`.
Каскады (`Type mismatch`, `failed to synthesize`, `No goals`, странные
`numerals are data`) — следствия нерesolved имён выше; отдельный разбор
каждого не требуется,Ubuntu-ран подтвердит исчезновение.

## 2. Что меняется

- `proofs/kernel/KernelMathlib.lean`: +11 seed'ов (Field.Power,
  Finset.Max, 7 Analysis-модулей, 2 InfiniteSum-модуля; все пути проверены
  существованием).
- Локальный re-walk: closure 1382 → 1926, неразрешимых 0, пересечение
  с известными отсутствующими — 0 (новые модули тянут только
  order/field/finset/analysis/topology-леммы, не тактик-углы).
- Manifest + docs: штатные регенерации (хеш KernelMathlib.lean изменился).

## 3. Что slice НЕ делает

- НЕ меняет доказательства, утверждения, registry (89), toolchain, stage/status,
  Python. НЕ трогает Level 3 closure-документы. НЕ объявляет Level 4.
- Если ubuntu после этого упадёт на другом `unknown identifier`/расширении —
  следующий точечный добор тем же порядком (маппинг по вендоренному дереву).

## 4. Ожидаемо

- ubuntu/macOS: зелёный build + сьют (расширение на месте).
- Windows: зелёный build (модуль — order/field, вне cache-gap класса) + сьют.
