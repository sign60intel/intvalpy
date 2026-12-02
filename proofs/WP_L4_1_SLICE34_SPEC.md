# WP-L4-1 slice 34 — seed additions round 2 (spec)

Дата: 2026-12-02.
Baseline: `8633b6d` (slice 33). CI run 46765582123 c суженными импортами:
все три ОС упали одинаково — прогресс (ни одного `failed to read file`;
дыры кеша обходятся), осталось 4 ошибки / 2 файла.

## 1. Диагноз (точно: полные логи run'а лежат в `errors/`, все 3 ОС совпадают)

1. `OrthantEliminationCore.lean:71,75: Unknown constant 'Finset.sum_div'` —
   живёт в `Mathlib/Algebra/BigOperators/Field.lean` (проверено git grep).
2. `LogArtanhTailWitness.lean:54:23: Unknown constant
   'Real.sum_range_le_artanh'` (+ парный `artanh_le_sum_range_add`) —
   живут в `Mathlib/Analysis/SpecialFunctions/Log/Deriv.lean:352,357`
   (проверено; странный дом, но факт).
3. `LogArtanhTailWitness.lean:33:44: unsolved goals` (`positivity` на
   частном `(argument-1)/(argument+1)`) — расширение для `a / b`
   (`@[positivity _ / _]`, `Mathlib/Algebra/Order/Field/Basic.lean:738`,
   проверено). Остальные `Type mismatch`/`failed to synthesize`/`No goals`
   в логе — каскады нерesolved имён выше (проверено чтением: все следуют
   за unknown-идентификаторами в тех же файлах).

## 2. Что меняется

- `proofs/kernel/KernelMathlib.lean`: +3 seed'а (все пути проверены).
- Локальный re-walk: closure 1926 → 1959, неразрешимых 0, пересечение
  с известными отсутствующими — 0.
- Manifest + docs: штатные регенерации (хеш KernelMathlib.lean).

## 3. Что slice НЕ делает

- НЕ меняет доказательства, утверждения, registry (89 — ID тождественны),
  toolchain, stage/status, Python. НЕ трогает Level 3 closure-документы.
  НЕ объявляет Level 4.

## 4. Ожидаемо

- Все 3 ОС: зелёный build (все известные unknown-имена покрыты) + зелёный
  сьют. При новых `unknown` — следующий точечный добор тем же порядком.
