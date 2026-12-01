# WP-L4-1 slice 14 — subdivision refinement monotonicity (spec)

Дата: 2026-12-01.
Baseline: `697beb5` (slice 13). Windows закрыт до финализации Level 4.
Настоящий slice — аналог slice 1/4/6/9 для subdivision: machine-checked лемма
о том, что измельчение семейства не расширяет покомпонентный hull, + helper +
тесты + CI. Manifest: только дайджест изменённого файла. Registry/toolchain/
status/stage — без изменений (88/81).

## 1. Цель slice 14

Доказать machine-checked монотонность hull при измельчении:

```text
(∀ j, fine_j ⊆ coarse_{a(j)})  ⇒  hull(fine) ⊆ hull(coarse)
```

где `a` — отображение назначения каждой мелкой ячейки в содержащую её крупную.
Существующая `family_hull_monotonicity` покрывает только поточечное включение
внутри ОДНОГО семейства; измельчение (разные семейства, разные мощности,
assignment map) — новый результат. Это математическое ядро утверждения
"subdivision refines ⇒ reference hull shrinks-or-stays", на которое опираются
`tolerance_based_bounds_recomputed` / `reference_hull_comparison_recomputed`
PSS/PPS-контрактов.

## 2. Lean-обязательства

Файл `proofs/kernel/FamilyHullMonotonicity.lean` (там же `familyHull`,
`min/max_image_mono`-паттерн):

```text
theorem family_hull_refinement_monotonicity {n m k}
  [Nonempty (Fin m)] [Nonempty (Fin k)]
  {coarse : Fin m → Box n} {fine : Fin k → Box n}
  (assign : Fin k → Fin m)
  (member_inclusion : ∀ cell, boxIncluded (fine cell) (coarse (assign cell))) :
  boxIncluded (familyHull fine) (familyHull coarse)
```

Доказательство — покомпонентно через `Finset.le_min'` / `Finset.max'_le`:
`min coarse ≤ fine_j` следует из `min'_le` на `assign j` + транзитивность.
Только стандартные аксиомы.

## 3. Python-обязательства

Чистая функция (Fraction-only, exact builtins):

```text
subdivision_refinement_hull_bound(coarse_boxes, fine_boxes, assignment)
  -> (ok: bool, (hull_lower, hull_upper) | None, errors)
```

- боксы — списки `[lo, hi]` пар; `assignment` — список точных `int`
  (индексы в coarse; `type(x) is int`, `bool` отвергается);
- проверяет упорядоченность всех боксов, диапазон индексов, каждое
  `fine_j ⊆ coarse_{a(j)}` покомпонентно;
- пересчитывает оба hull (min lo / max hi) и проверяет
  `hull(fine) ⊆ hull(coarse)`;
- возвращает финальный hull coarse? Нет — возвращает hull(fine)
  (уточнённую границу, предмет slice); детерминирован;
- helper only, не новый claim/checker ID.

## 4. Тесты

Новый модуль `test_solver_subdivision_refinement_core.py`:

- позитив: coarse `[[0,4]]`, fine `[[0,1],[1,4]]` с assignment `[0,0]` —
  hull(fine) = [0,4] ⊆ [0,4]; строгое сужение: coarse `[[0,4]]`,
  fine `[[1,3]]` → hull [1,3];
- негатив: fine вне coarse → reject; assignment вне диапазона → reject;
  неупорядоченный бокс → reject; пустые семейства → reject;
  нерациональность → reject; `assignment` не-`int`/bool → reject;
  subclass `int`/`list` → reject; детерминизм.

## 5. CI

- `proof.yml`: +1 модуль (станет 51); `PROOF_MODULES` в том же порядке.

## 6. Что slice НЕ делает

- НЕ регистрирует лемму (slice 15). НЕ меняет spec/checker/контракты, registry,
  toolchain, status/stage.
- НЕ заявляет soundness ячеек, оптимальность PSS/PPS, скорость сходимости,
  preservation, conformance.
- НЕ открывает Windows. НЕ объявляет Level 4.
