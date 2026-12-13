# P2.4 — коррекция правой части и предложение 6.6.1: SPEC

Дата: 2026-12-13.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§6.6 «Коррекция линейной задачи о допусках»: пункт 6.6а (коррекция вектора
правой части) и предложение 6.6.1 (вспомогательное утверждение для
коррекции матрицы).

**§6.6 не входит в фиксированный индекс 65 позиций** (`BOOK_THEOREM_INDEX.md`
содержит по главе 6 только 6.2.1, 6.2.2, 6.4.1, 6.5.1, 6.7.1, 6.8.1),
поэтому claim **не имеет book index reference** и не меняет BCI. Это
согласовано с владельцем: индекс не расширяется.

Машинно проверено ядро §6.6:

1. Предложение 6.6.1: для уравновешенного `s = [−K, K]` (`K ≥ 0`) и
   proper `x` с `rad x ≥ K` внутренняя разность
   `x ⊖ s = [x̲ + K, x̄ − K]` правильна и `|x ⊖ s| = |x| − |s|`.
2. Сдвиг распознающего функционала при равномерном уширении правой части:
   `Tol(x, A, b + K·e) = K + Tol(x, A, b)`, где `e` — вектор из `[−1, 1]`.
3. Следствия: `Tol(x, A, b) ≥ −K ⇒ x ∈ Ξtol(A, b + Ke)`; множество
   максимизаторов `Tol` при уширении не меняется (условно, без
   существования максимума).

Не формализованы: существование и численное нахождение максимума
`T(A, b) = max Tol` (позиция 6.5.3 остаётся non-claim), общий
масштабирующий вектор `v` (6.27), процедура коррекции матрицы с ЛП для
`e_ij` (6.29)–(6.30), floating-point и compiled исполнение.

## 2. Claim

`kernel.tolerance_correction_core.v1` — `kernel/ToleranceCorrection.lean`.

Главные теоремы:

- `inner_sub_balanced_mag` (предложение 6.6.1);
- `tolValue_rhs_widen` (сдвиг `Tol` на `K`);
- `tolerance_member_widened` (`Tol ≥ −K ⇒` точка решает уширенную задачу);
- `maximizer_widen` (максимизаторы не меняются).

Вспомогательные определения и леммы: `balanced`, `innerSub`,
`mid_balanced`, `rad_balanced`, `mid_rhs_widen`, `rad_rhs_widen`,
`tolRowPoint_rhs_widen`, `inf'_add_const`.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `TOLERANCE_CORRECTION_CLAIM`;
- `_TOLERANCE_CORRECTION_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts`
  (`inner_sub_balanced`, `tol_value_shift`, `widened_membership`,
  `correction_applies`), `excluded_claims`, `conclusion`;
- `tolerance_correction_facts` — точный rational пересчёт: предложение
  6.6.1 на элементах матрицы с `rad a_ij ≥ K`, `Tol(b + Ke) = K + Tol(b)`,
  принадлежность точки уширенной задаче и применимость коррекции;
- `check_tolerance_correction_proof` — сверка объявленных флагов;
- `_TRUSTED_BASE_CHECKERS`; без записи в `_BOOK_REFERENCES`.

## 4. Границы

- Только rational proper интервалы и фиксированный `K ≥ 0`.
- Максимум `T(A, b)`, общий масштабирующий вектор, ЛП коррекции матрицы и
  compiled/binary64 исполнение — вне claim.
