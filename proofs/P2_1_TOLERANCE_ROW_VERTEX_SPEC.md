# P2.1a — row-vertex описание допускового множества (теорема 6.2.1): SPEC

Дата: 2026-12-13.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§6.2 «Строение и описание допускового множества решений», теорема 6.2.1
(теорема И.А. Шарой) и представление (6.12):

```text
Ξtol(A, b) = ∩_{i} ∩_{a ∈ vert A_i:} { x ∈ ℝⁿ | b̲_i ≤ a x ≤ b̄_i },
```

где `vert A_i:` — множество вершинных точечных строк интервального ряда
`A_i:`, то есть строк, каждая компонента которых есть один из концов
соответствующего интервала.

Машинно проверен **рациональный конечный срез**: `A` — proper
интервальная матрица, `b` — интервалы, `x ∈ ℚⁿ`. Вещественные данные,
вершинная форма (6.10), полиэдральность, ограниченность (§6.3),
представление Рона (6.13), перечисление множества решений и
binary64/compiled исполнение не формализованы.

## 2. Claim

`kernel.tolerance_row_vertex_description.v1` —
`kernel/ToleranceRowVertex.lean`.

Главная теорема:

- `tolerance_row_vertex_iff` — `Ξtol(A, b) ∋ x` тогда и только тогда,
  когда для каждого ряда `i` и каждой вершинной строки `a` из `A_i:`
  выполнено `b̲_i ≤ a x ≤ b̄_i`.

Вспомогательные леммы:

- `IsVertexRow`, `lowerVertex`, `upperVertex` — определения;
- `isVertexRow_lowerVertex`, `isVertexRow_upperVertex` — выбранная по
  знаку `x` строка является вершиной;
- `min_mul_eq`, `max_mul_eq` — `min(l y, u y)` и `max(l y, u y)` равны
  произведению выбранного конца на `y`;
- `rowProduct_lower_eq`, `rowProduct_upper_eq` — нижний/верхний конец
  интервального row-product реализуется соответствующей вершинной
  строкой.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `TOLERANCE_ROW_VERTEX_CLAIM`;
- `_TOLERANCE_ROW_VERTEX_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts`
  (`row_inclusions_hold`, `vertex_conditions_hold`,
  `description_agrees`), `excluded_claims`, `conclusion`;
- `tolerance_row_vertex_facts` — точный rational пересчёт: включения
  row-product в `b`, полный перебор вершинных строк (`2^n` на ряд,
  не более 12 столбцов) и совпадение двух условий;
- `check_tolerance_row_vertex_proof` — сверка объявленных флагов и
  `vertex_rows_checked` с пересчитанными;
- `_TRUSTED_BASE_CHECKERS` и `_BOOK_REFERENCES[claim] = ('6.2.1',)`.

## 4. Границы

- Только rational proper интервалы; вершинный перебор ограничен 12
  столбцами в Python (в Lean ограничения нет).
- Проверяется описание (6.12); вершинная форма (6.10),
  полиэдральность, ограниченность, представление Рона (6.13) и
  перечисление решений — вне claim.
