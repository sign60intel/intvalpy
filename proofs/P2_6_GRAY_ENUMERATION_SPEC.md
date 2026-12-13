# P2.6 — Gray-перебор (предложение 6.8.1): SPEC

Дата: 2026-12-13.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§6.8 «Переборный алгоритм построения бруса решения», таблица 6.5 и
предложение 6.8.1:

> Алгоритм табл. 6.5 проходит ровно по одному разу через каждую вершину
> бруса X, а любые две исследуемые алгоритмом вершины с последовательными
> номерами µ_k и µ_{k+1} являются смежными.

Машинно проверено над конечными булевыми векторами: отражённая
Gray-последовательность `grayList n` (первая половина — `grayList n` с
ведущим `false`, вторая — её разворот с ведущим `true`) не содержит
дубликатов, содержит все `2^n` вершин и любые две соседние вершины
различаются ровно в одной координате. Начало алгоритма с произвольной
вершины `µ_0` эквивалентно побитовому переобозначению и отдельно не
формализовано.

Не формализованы: рекуррентные формулы (6.38)–(6.39) для `Υ` и `Θ`,
численная реализация бруса, накопление ошибок и compiled исполнение.

## 2. Claim

`kernel.gray_enumeration.v1` — `kernel/GrayEnumeration.lean`.

Главная теорема:

- `gray_enumeration` — `Nodup ∧ (∀ vertex, vertex ∈ grayList n) ∧
  ChainAdjacent (grayList n)`.

Вспомогательные определения и леммы:

- `Adjacent`, `adjacent_symm`, `ChainAdjacent` — смежность и цепочка;
- `adjacent_cons_same`, `adjacent_cons_bits` — поведение смежности при
  добавлении координаты;
- `chainAdjacent_append`, `chainAdjacent_append_singleton`,
  `chainAdjacent_reverse`, `chainAdjacent_map`,
  `chainAdjacent_grayList` — сохранение цепочки при конкатенации,
  развороте и отображении;
- `nodup_grayList`, `mem_grayList` — перестановочность;
- `length_grayList` — число вершин `2^n`.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `GRAY_ENUMERATION_CLAIM`;
- `_GRAY_ENUMERATION_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts`
  (`visits_each_vertex_once`, `consecutive_vertices_adjacent`),
  `excluded_claims`, `conclusion`;
- `gray_enumeration_facts` — точная реализация алгоритма таблицы 6.5
  (переворот старшего различающегося бита `k` и `k+1`) с проверкой
  перестановочности и смежности (размерность 1–12);
- `check_gray_enumeration_proof` — сверка объявленного
  `vertices_checked` и флагов;
- `_TRUSTED_BASE_CHECKERS` и `_BOOK_REFERENCES[claim] = ('6.8.1',)`.

## 4. Границы

- Только булевы вершины; размерность в Python ограничена 12.
- Рекуррентные суммы (6.38)–(6.39), численная реализация, ошибки
  округления и compiled исполнение — вне claim.
