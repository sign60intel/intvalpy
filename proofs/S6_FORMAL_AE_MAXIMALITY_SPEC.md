# S6 — упаковка 11.4.2 и снятие самопредположения: SPEC

Дата: 2026-12-14.
Статус: scoped slice трека `11_4_2_PLAN.md`. Не меняет stage/status,
freeze-tag, non-claims, гейты и не объявляет Level 3/4.

Book reference: 11.4.2 (и 10.2.1), claim `formal_ae.inner_maximality.v1`.
Позиции индекса переведены из `C` в `M`; scope остаётся `partial`, поэтому
BCI не меняется (`0.3185`, `M=26, C=9, W=27, A=3`).

## 1. Что упаковано

`proofs/kernel/FormalAEMaximality.lean` (2391 строка) — полное доказательство
теоремы 11.4.2 в семантике характеристического включения:

```text
MaximalInner A bc x ↔ ∀ k, columnMaximalityHolds A x k
```

для правильного формального решения `A x = bc`.

Основные составляющие:

- (11.15) в форме достижения экстремумов: `exists_lower_min`,
  `exists_upper_max`, `exists_lower_min_row`, `exists_upper_max_row`,
  `exists_point_not_included`;
- условия (i)–(iv) в обратную сторону: `not_inner_of_zeroFree_extension`,
  `krMul_opposite_strict`, `krMul_ne_zero_of_zeroProperSubset`,
  `krMul_ne_of_chi_ge`;
- прямое направление: `maximal_of_column_criterion`;
- конструктивное расширение столбца при провале критерия:
  `exists_extension_of_not_criterion` (χ-случай через `inf'` и явное δ;
  случаи `x_k > 0`, `x_k < 0`, `x_k = 0`);
- `not_maximal_of_column_extension` и итоговая `maximal_iff_criterion`.

## 2. Claim и контракт

- `proofs/theorem_registry.json`: запись для `formal_ae.inner_maximality.v1`
  с `proof_file = kernel/FormalAEMaximality.lean` (теперь 201 теорема).
- `proofs/toolchain.json`: claim разрешён (196).
- `intvalpy/kernel/proof_carrying.py`:
  - `formal_ae.inner_maximality.v1` убран из `_CONTRACT_CLAIMS`
    (теперь это Lean-backed theorem, а не контракт);
  - из `_SOLVER_THEOREM_SPECS[FORMAL_AE_MAXIMALITY_THEOREM_CLAIM]`
    удалена внешняя гипотеза
    `theorem_11_4_2_column_conditions_imply_maximality`.
    Гипотеза
    `ae_characterization_matches_the_declared_solution_set`
    остаётся: она соответствует 5.2.2 и вне данного slice'а.

Важно: рантайм не запускает Lean. Связь контракта с доказательством —
через зарегистрированный trusted-base claim и manifest; сам checker
по-прежнему пересчитывает характеристическую систему, кванторы, остаток,
столбцовые условия и флаги максимальности.

## 3. Границы

- Кванторная семантика за пределами характеристического включения,
  перебор множества решений, LP/FE-решатели, binary64 и compiled
  исполнение не заявлены.
- Снятие гипотезы из контракта не означает, что checker проверяет
  Lean-доказательство во время исполнения; это декларативная разгрузка,
  опирающаяся на manifest и CI.
