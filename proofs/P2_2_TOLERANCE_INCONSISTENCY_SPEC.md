# P2.2 — критерий грубой неразрешимости (теорема 6.4.1): SPEC

Дата: 2026-12-13.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§6.4 «Грубое исследование разрешимости», теорема 6.4.1.

Для интервальной `m × n` матрицы `A` и интервального `m`-вектора `b`,
если для некоторого `k ∈ {1, …, m}`

(i) `0 ∉ b_k`,
(ii) `max{ χ(a_kj) : 1 ≤ j ≤ n, a_kj ≠ 0 } < χ(b_k)`,

то допусковое множество решений `Ξtol(A, b)` пусто. Здесь `χ` —
относительная узость Рачека (1.38):

```text
χ([l, u]) = l/u, если |l| ≤ |u|,
          = u/l, иначе.
```

Машинно проверен **рациональный конечный срез**: `A`, `b` — proper
интервалы с рациональными концами. Вещественные данные, обратное
направление (непустота), величина `D(A, b)`, максимум распознающего
функционала `T(A, b)`, процедуры коррекции, floating-point и compiled
исполнение не формализованы.

## 2. Claim

`kernel.tolerance_inconsistency_criterion.v1` —
`kernel/ToleranceInconsistency.lean`.

Главная теорема:

- `tolerance_inconsistent_of_narrowness` — если `avoidsZero (b k)` и
  для каждого ненулевого `A_kj` выполнено
  `χ(A_kj) < χ(b_k)`, то `¬ ∃ x, Ξtol(A, b) ∋ x`.

Вспомогательные леммы:

- `width`, `narrowness` — ширина и относительная узость;
- `mag_pos`, `mag_add_le`, `width_add`, `proper_add` — основа для
  аддитивности ширины и субаддитивности магнитуды;
- `narrowness_eq_one_sub` — эквивалентность (1.41):
  `χ = 1 − wid / mag` для ненулевых proper интервалов;
- `narrowness_add_le_max` — (1.43): `χ(a + b) ≤ max(χ(a), χ(b))`;
- `narrowness_neg`, `narrowness_inclusion_positive`,
  `narrowness_inclusion` — (1.46): `a ⊇ b`, `b` не содержит нуль ⇒
  `χ(a) ≤ χ(b)` (отрицательный случай сводится к положительному
  отрицанием концов);
- `irMul_pointInterval_eq`, `width_irMul_pointInterval`,
  `mag_irMul_pointInterval`, `narrowness_mul_pointInterval` — (1.42):
  `χ(a · y) = χ(a)` для ненулевой точки `y`;
- `sumIntervals` и `narrowness_sumIntervals_lt` — итерация (1.43) на
  конечную сумму: если каждый ненулевой член строго уже границы `B`,
  а сумма не нулевая, то `χ(суммы) < B`.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `TOLERANCE_INCONSISTENCY_CLAIM`;
- `_TOLERANCE_INCONSISTENCY_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts`
  (`rhs_avoids_zero`, `narrowness_bound_holds`, `solution_set_empty`),
  `excluded_claims`, `conclusion`;
- `tolerance_inconsistency_facts` — точный rational пересчёт:
  `χ(b_k)`, максимум `χ` по ненулевым элементам строки `k`,
  `0 ∉ b_k` и точная проверка пустоты `Ξtol` для одностолбцовых систем
  (оба ортанта, одномерные линейные неравенства);
- `check_tolerance_inconsistency_proof` — сверка объявленных `chi_rhs`,
  `maximum_chi_matrix` и флагов с пересчитанными фактами;
- `_TRUSTED_BASE_CHECKERS` и `_BOOK_REFERENCES[claim] = ('6.4.1',)`.

## 4. Границы

- Только rational proper интервалы; деление, трансцендентные операции и
  binary64 не входят.
- Точная перепроверка пустоты реализована для систем с одним
  столбцом; многомерный случай — non-claim (сама теорема в Lean
  размерности не ограничивает).
- Обратное направление 6.4.1, `D(A, b)`, `T(A, b)`, коррекция правой
  части и матрицы, максимум `Tol` и optimality — вне claim.
