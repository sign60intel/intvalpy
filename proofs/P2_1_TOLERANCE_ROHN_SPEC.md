# P2.1b — представление Рона (теорема 6.2.2): SPEC

Дата: 2026-12-13.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§6.2, теорема 6.2.2 (теорема И. Рона о допусковом множестве решений),
система (6.13):

```text
x ∈ Ξtol(A, b)  ⟺  x = x′ − x′′,  x′, x′′ ≥ 0,
                    A x′ − A x′′ ⊆ b,
```

где для неотрицательного `x′` интервал `A x′` имеет концы
`A̲ x′` и `Ā x′`.

Машинно проверен **рациональный конечный срез**: `A` — proper
интервальная матрица, `b` — интервалы, `x ∈ ℚⁿ`. Вещественные данные,
полиэдральность, ограниченность (§6.3), перечисление решений,
LP-алгоритмы и binary64/compiled исполнение не формализованы.

## 2. Claim

`kernel.tolerance_rohn_representation.v1` — `kernel/ToleranceRohn.lean`.

Главная теорема:

- `tolerance_rohn_iff` — `x ∈ Ξtol(A, b)` тогда и только тогда, когда
  существуют `x′, x′′ ≥ 0` с `x = x′ − x′′` и `A x′ − A x′′ ⊆ b`.

Вспомогательные леммы:

- `rohnProduct` — интервал `A x′ − A x′′` для неотрицательных векторов;
- `posPart_sub_eq_min`, `negPart_sub_eq_min`, `abs_sub_eq` —
  одномерные тождества для `x⁺ = max(x, 0)`, `x⁻ = max(−x, 0)`,
  `d = min(x′, x′′)`;
- `rowProduct_lower_as_sum`, `rowProduct_upper_as_sum` — концевые формы
  `A x = [(mid A)x − (rad A)|x|, (mid A)x + (rad A)|x|]`
  (используется P2.3-леммы `mid_rowProduct`, `rad_rowProduct`).

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `TOLERANCE_ROHN_CLAIM`;
- `_TOLERANCE_ROHN_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts`
  (`decomposition_holds`, `rohn_inclusion_holds`,
  `tolerance_membership`, `representation_agrees`), `excluded_claims`,
  `conclusion`;
- `tolerance_rohn_facts` — точный rational пересчёт для `x⁺`, `x⁻`:
  разложение точки, включение `A x′ − A x′′ ⊆ b`, принадлежность
  `x ∈ Ξtol` и совпадение этих двух условий;
- `check_tolerance_rohn_proof` — сверка объявленных флагов с
  пересчитанными;
- `_TRUSTED_BASE_CHECKERS` и `_BOOK_REFERENCES[claim] = ('6.2.2',)`.

## 4. Границы

- Только rational proper интервалы; пересчёт берёт каноническое
  разложение `x = x⁺ − x⁻`, а не произвольное.
- Полиэдральность, ограниченность, перечисление решений и
  LP-алгоритмы — вне claim.
