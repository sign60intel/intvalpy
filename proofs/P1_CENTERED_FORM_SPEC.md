# P1/глава 3 — теорема 3.3.2 (центрированная форма): SPEC

Дата: 2026-12-15.
Статус: scoped slice трека `BOOK_VALUE_PLAN.md` (P1, глава 3).
Не меняет stage/status, freeze-tag, non-claims, гейты и Level 3/4.

Book reference: 3.3.2. Позиция индекса 3.3.2 привязана к этому claim'у
(`_BOOK_REFERENCES`); BCI не меняется (M partial = C partial по весу).

## 1. Книга

§3.3, теорема 3.3.2. Пусть `f : R^n ⊇ D → R`, `X ∈ ID`, `c ∈ X` и
`g ∈ IR^{1×n}` таковы, что для любого `x ∈ X`

```text
f(x) = f(c) + g·(x − c)   для некоторого g ∈ g.        (3.11)
```

Тогда интервал `f(c) + g·(X − c)` содержит область значений `ran(f, X)` и

```text
dist( f(c) + g·(X − c), □ran(f, X) ) ≤ wid g · |X − c|.   (3.12)
```

## 2. Claim

`kernel.centered_form_enclosure.v1` — `kernel/CenteredFormCore.lean`.

Главные теоремы:

- `centered_form_contains` — для любого `x ∈ X` с представлением (3.11)
  выполнено `centered.lower ≤ f x ≤ centered.upper`;
- `centered_form_endpoint_gaps` — для любого интервала `K` с
  `ran(f, X) ⊆ K` оба направленных зазора ограничены
  `Σ_j wid(g_j) · mag(X_j − c_j)`;
- `centered_form_distance` — если дополнительно `K ⊆ centered`, то
  `dist(centered, K) ≤ Σ_j wid(g_j) · mag(X_j − c_j)`; при
  `K = □ran(f, X)` это ровно (3.12).

Вспомогательные: `standardLower_le_mul`, `mul_le_standardUpper`,
`exists_mul_lower`, `exists_mul_upper`, `exists_row_lower`,
`exists_row_upper`, `abs_sub_le_wid`, `abs_sub_center_le_mag`.

Формулировка параметризована интервалом `K` вместо явного `□ran`:
это сильнее книжной оценки (для `□ran` выполняются и `ran ⊆ K`, и
`K ⊆ centered`), и не требует условно-полной решётки `ℚ` в ядре.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `CENTERED_FORM_ENCLOSURE_CLAIM`;
- `_CENTERED_FORM_ENCLOSURE_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts` (`source_data_proper`,
  `center_belongs_to_box`, `point_belongs_to_box`,
  `slope_belongs_to_enclosure`, `mean_value_identity_recomputed`,
  `centered_form_encloses_value`, `outer_contains_value`,
  `outer_included_in_centered`, `endpoint_gaps_within_bound`,
  `distance_within_bound`), `excluded_claims`, `conclusion`;
- `centered_form_enclosure_facts` — точный rational пересчёт центральной
  формы, включения значения, зазоров и границы;
- `check_centered_form_enclosure_proof` — сверка объявленных флагов;
- `_TRUSTED_BASE_CHECKERS`; `_BOOK_REFERENCES` → `('3.3.2',)`.

## 4. Границы

- Только rational концы; `f` абстрактна, поэтому Python-контракт проверяет
  арифметику на свидетеле (значения `f(c)`, `f(x)` и наклон объявлены),
  а не саму функцию.
- DAG-вычисление конкретного выражения, mean-value identity для
  поставленного выражения, трансцендентные функции, binary64/compiled
  не покрыты.
- Теорема 3.5.1 (Бауман) не входит в этот slice.
