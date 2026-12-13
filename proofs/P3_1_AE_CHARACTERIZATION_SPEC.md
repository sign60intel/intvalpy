# P3.1 — AE-характеризация (теорема 5.2.2): SPEC

Дата: 2026-12-13.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§5.2 «AE-решения интервальных линейных уравнений», теорема 5.2.2:

```text
x ∈ Ξ_{A β}(A, b)  ⟺  A∀·x − b∀ ⊆ b∃ − A∃·x       (5.15)
```

где `A = A∀ + A∃`, `b = b∀ + b∃` — дизъюнктные разложения по типам
неопределённости (`∀`/`∃`), а `·` — интервальное матричное умножение.

Машинно проверен **рациональный конечный срез**: proper интервальные
матрицы/векторы с рациональными концами и точечный `x ∈ ℚⁿ`. Вещественные
данные, перечисление AE-множеств, характеризация Рона (5.18, теорема
5.2.4), пересечение с ортантами (5.2.5), управляемые множества (§5.4) и
сложность AE-множеств не формализованы.

## 2. Claim

`kernel.ae_characterization.v1` — `kernel/AeCharacterization.lean`.

Главные теоремы:

- `rowSum_mem_iff` — **точный диапазон**: значение принадлежит
  интервальному произведению строки на точечный вектор тогда и только
  тогда, когда оно равно `Σ_j â_j x_j` для некоторого `â_j` из
  соответствующих интервалов. Это ядро доказательства;
- `ae_row_characterization` — однострочная форма (5.15);
- `ae_characterization` — полная матричная форма: кванторный предикат
  `(∀ am ∈ A∀)(∀ bm ∈ b∀)(∃ ae ∈ A∃)(∃ be ∈ b∃)((am+ae)x = bm+be)`
  эквивалентен включению `A∀x − b∀ ⊆ b∃ − A∃x`.

Вспомогательные определения и леммы: `rowSum`, `rowSum_lower_eq`,
`rowSum_upper_eq`, `linear_sum_bounds_holds`, `convex_member`,
`MatrixMember`, `VectorMember`, `rowSum_bounds_of`, `rowSum_proper`.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `AE_CHARACTERIZATION_CLAIM`;
- `_AE_CHARACTERIZATION_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts` (`inclusion_holds`,
  `challenge_answers_valid`), `excluded_claims`, `conclusion`;
- `ae_characterization_facts` — точный rational пересчёт включения по
  строкам и проверка того, что для поданных ∀-испытаний
  (`challenges`: `am ∈ A∀`, `bm ∈ b∀`) построенный по доказательству
  ответ `ae ∈ A∃`, `be ∈ b∃` удовлетворяет `(am+ae)x = bm+be`;
- `check_ae_characterization_proof` — сверка флагов;
- `_TRUSTED_BASE_CHECKERS` и `_BOOK_REFERENCES[claim] = ('5.2.2',)`.

## 4. Границы

- Только rational proper интервалы; проверяются точное включение и
  конкретные испытания, а не перечисление AE-множеств.
- 5.2.3–5.2.5, управляемые множества, сложность AE-множеств и
  binary64/compiled исполнение — вне claim.
