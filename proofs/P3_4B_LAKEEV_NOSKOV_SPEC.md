# P3.4b — теорема Лакеева–Носкова (представление (5.31)): SPEC

Дата: 2026-12-13.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§5.4 «Управляемое множество решений интервальных уравнений», теорема 5.4.1
(теорема Лакеева–Носкова). Для интервальной матрицы `A`, интервального
вектора `b` и точки `x`:

```text
x ∈ Ξctl(A, b)  ⟺  x = x′ − x′′,  x′, x′′ ≥ 0,  (x′)ᵀx′′ = 0,

A̲x′ − Āx′′ ≤ b̲,
−Āx′ + A̲x′′ ≤ −b̄.                                            (5.31)
```

где `Ξctl(A, b) = { x | A · x ⊇ b }`. Надчёркивание/подчёркивание в (5.31)
означает концы интервалов: `A̲`, `Ā` — нижняя/верхняя концы матрицы `A`,
`b̲`, `b̄` — концы правой части. Второе неравенство эквивалентно
`b̄ ≤ Āx′ − A̲x′′`.

Машинно проверено для конечных рациональных данных и правильных элементов
матрицы: эквивалентность включения `b ⊆ A·x` существованию неотрицательного
дополнительного разложения `x = x′ − x′′`, удовлетворяющего (5.31), а также
единственность такого разложения (`x′ = x⁺`, `x′′ = x⁻`).

Непокрытыми остаются критерии пустоты `Ξctl`, NP-трудность распознавания
пустоты (Лакеев–Носков), критерии по ортантам (теорема 5.4.3) и
binary64/compiled исполнение.

## 2. Claim

`kernel.lakeev_noskov_decomposition.v1` — `kernel/LakeevNoskov.lean`.

Главная теорема: `lakeev_noskov_decomposition`.
Вспомогательные: `decomposition_unique`,
`rowSum_lower_pos_neg`, `rowSum_upper_pos_neg`,
`sub_positivePart_negativePart`, `sum_positivePart_mul_negativePart`,
`positivePart_mul_negativePart`.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `LAKEEV_NOSKOV_CLAIM`;
- `_LAKEEV_NOSKOV_SPEC` с полями `theorem_name`, `external_hypotheses = ()`,
  `checked_facts` (`controlled_member`, `decomposition_holds`,
  `endpoint_inequalities_hold`, `equivalence_holds`), `excluded_claims`,
  `conclusion`;
- `lakeev_noskov_facts` — точный rational пересчёт включения `b ⊆ A·x`,
  условий разложения и (5.31);
- `check_lakeev_noskov_proof` — сверка объявленных флагов;
- `_TRUSTED_BASE_CHECKERS` и `_BOOK_REFERENCES[claim] = ('5.4.1',)`.

## 4. Границы

- Только rational данные и правильные элементы `A`.
- Критерии пустоты, NP-трудность, ортанты и binary64/compiled
  исполнение — вне claim.
