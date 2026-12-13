# P2.5 — формула размеров бруса решения (теорема 6.7.1): SPEC

Дата: 2026-12-13.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§6.7 «Формулы для размеров бруса решения», теорема 6.7.1.

Для точки `y ∈ Ξtol(A, b)` и

```text
r = min_{1≤i≤m} min_{A∈vert A} ( rad b_i − |mid b_i − Σ_j a_ij y_j| ) / ( Σ_j |a_ij| )
```

(6.31) верно `r ≥ 0` и брус `U = y + r e`, `e = ([−1,1],…,[−1,1])ᵀ`, целиком
лежит в `Ξtol(A, b)`.

Машинно проверен **рациональный конечный срез** в row-vertex форме:
минимум по парам (строка, знаковая маска) эквивалентен (6.31), поскольку
слагаемое зависит только от строки. Вещественные данные, весовой вектор
`w`, методы А. Ноймайера (табл. 6.2) и В.В. Шайдурова (табл. 6.3),
оптимальный выбор центра, численная оптимизация радиуса и
binary64/compiled исполнение не формализованы.

## 2. Claim

`kernel.tolerance_box_radius.v1` — `kernel/ToleranceBoxRadius.lean`.

Главная теорема:

- `tolerance_member_box_vertex_radius` — `0 ≤ boxRadius(A,b,y)` и для
  любой точки `x` с `|x_j − y_j| ≤ boxRadius(A,b,y)` выполнено
  `x ∈ Ξtol(A, b)`.

Вспомогательные определения и леммы:

- `maskVertex`, `isVertexRow_maskVertex`,
  `exists_mask_eq_of_isVertexRow` — вершинные строки как знаковые маски;
- `vertexTerm`, `boxRadius` — точная формула (6.31);
- `abs_sum_mul_sub_le` — оценка отклонения от центра на вершинной строке;
- `le_add_abs_sub`, `sub_abs_sub_le` — вспомогательные одномерные оценки.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `TOLERANCE_BOX_RADIUS_CLAIM`;
- `_TOLERANCE_BOX_RADIUS_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts`
  (`center_membership`, `radius_nonnegative`,
  `corner_inclusions_hold`), `excluded_claims`, `conclusion`;
- `tolerance_box_radius_facts` — точный rational пересчёт радиуса (6.31),
  неотрицательности, принадлежности центра и всех углов бруса (не более
  10 столбцов);
- `check_tolerance_box_radius_proof` — сверка объявленного `box_radius`
  и флагов;
- `_TRUSTED_BASE_CHECKERS` и `_BOOK_REFERENCES[claim] = ('6.7.1',)`.

## 4. Границы

- Только rational proper интервалы; угловая проверка ограничена 10
  столбцами (в Lean ограничения нет).
- Весовой вектор `w`, методы Ноймайера/Шайдурова, оптимальный центр и
  численная оптимизация `r` — вне claim.
