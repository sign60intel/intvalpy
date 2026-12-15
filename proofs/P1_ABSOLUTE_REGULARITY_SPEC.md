# P1/глава 12 — теорема 12.2.2 (абсолютная регулярность): SPEC

Дата: 2026-12-15.
Статус: scoped slice трека `BOOK_VALUE_PLAN.md` (P1, глава 12).
Не меняет stage/status, freeze-tag, non-claims, гейты и Level 3/4.

Book reference: 12.2.2. Позиция индекса 12.2.2 привязана к этому claim'у
(`_BOOK_REFERENCES`); A→M partial повышает BCI.

## 1. Книга

§12.2д, теорема 12.2.2. Для точечной `n×n`-матрицы `Q` равносильны:

```text
(а) Qx = 0 в KR^n  ⟺  x = 0;
(б) знаково-блочная матрица Qe = [[Q+, Q−], [Q−, Q+]] неособенна;
(в) неособенны Q и |Q|.
```

Книжное доказательство: (а)⇔(б) через стандартное погружение
`sti(x) = (−x, x)`, (б)⇔(в) через строчно-столбцовые преобразования
`Qe → [[|Q|, |Q|], [Q−, Q+]] → [[|Q|, 0], [Q−, Q]]` и
`det = det |Q| · det Q`.

## 2. Claim

`kernel.absolute_regularity.v1` — `kernel/AbsoluteRegularityCore.lean`.

- `krMul_left_point_lower/upper` — поконечная формула произведения KR
  на точечный интервал;
- `pointProduct_eq_zero_iff` — `Qx = 0` равносильно занулению обеих
  координат endpoint-отображения;
- `endpointMap_injective_iff` — инъективность endpoint-отображения
  равносильна инъективности `Q` и `|Q|`;
- `signBlockMap_injective_iff` — инъективность знаково-блочного
  отображения равносильна тому же;
- `absolute_regularity_equiv` — обе эквивалентности.

Стандартное погружение используется как биекция
`(lower, upper) ↦ (−lower, upper)`; детерминант явно не вычисляется,
вместо этого доказывается эквивалентность инъективности.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `ABSOLUTE_REGULARITY_CLAIM`;
- `_ABSOLUTE_REGULARITY_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts`
  (`matrix_nonsingular_recomputed`, `abs_matrix_nonsingular_recomputed`,
  `endpoint_map_nonsingular_recomputed`,
  `sign_block_nonsingular_recomputed`,
  `absolute_regularity_equivalences_hold`), `excluded_claims`, `conclusion`;
- `absolute_regularity_facts` — точный rational пересчёт трёх форм
  (`_nonsingular` для `Q`, `|Q|`, endpoint-матрицы и sign-block матрицы)
  и согласия эквивалентностей;
- `check_absolute_regularity_proof` — сверка объявленных флагов;
- `_TRUSTED_BASE_CHECKERS`; `_BOOK_REFERENCES` → `('12.2.2',)`.

## 4. Границы

- Только rational точечная матрица; KR-инъективность пересчитывается
  через endpoint-матрицу (`Q`, `0`; `0`, `Q`), а не через полный
  изоморфизм погружения.
- Детерминантное тождество `det Qe = det Q · det |Q|`, полный
  изоморфизм погружения, binary64/compiled не покрыты.
