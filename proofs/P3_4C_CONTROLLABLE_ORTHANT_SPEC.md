# P3.4c — критерий пустоты по ортантам (теорема 5.4.3): SPEC

Дата: 2026-12-14.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

Book reference: теорема 5.4.3 **не входит** в фиксированный индекс 65
позиций, поэтому claim не имеет index-ссылки и BCI не меняется.

## 1. Книга

§5.4, теорема 5.4.3. Пусть для некоторой строки `k` интервальной
матрицы `A` и вектора `b`

```text
min{ χ(a_kj) | a_kj ≠ 0 } > χ(b_k) ≥ 0,
```

где `χ` — функционал Рачека (1.38). Тогда `Ξctl(A, b)` не пересекается с
ортантами `(sgn a_k1, …, sgn a_kn)` и `(−sgn a_k1, …, −sgn a_kn)`.

Машинно проверено однострочное ядро доказательства: если для точки `t`
все произведения строки `a_kj · t_j` неотрицательны (или все
неположительны) и `b_k ⊆ Σ_j a_kj · t_j`, то условие на χ противоречиво.
Использованы свойства книги

```text
χ(a · t) = χ(a)                 (1.42)  [для t ≠ 0],
χ(Σ p_j) ≥ min χ(p_j)           (1.45)  [p_j одного знака],
p ⊇ q, χ(q) ≥ 0 ⟹ χ(p) ≤ χ(q)   (1.46).
```

Непокрытыми остаются NP-трудность распознавания пустоты `Ξctl`,
полная матричная формулировка `Ξctl(A,b) ∩ ортант = ∅` с перебором
ортантов и binary64/compiled исполнение.

## 2. Claim

`kernel.controllable_orthant_empty.v1` — `kernel/ControllableOrthant.lean`.

Главные теоремы: `controllable_orthant_empty` (произведения ≥ 0) и
`controllable_orthant_empty_of_nonpositive` (произведения ≤ 0).
Вспомогательные: `narrowness_le_of_included_of_chi_nonneg` (1.46),
`narrowness_sumIntervals_gt_of_nonnegative` (1.45 для конечного семейства),
`narrowness_add_gt_of_nonnegative` (два слагаемых),
`mag_sumIntervals_of_nonnegative`, `mag_add_of_nonnegative`,
`rowSum_neg`, `irMul_neg_pointInterval`, `proper_neg`, `included_neg`,
`neg_ne_zero`.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `CONTROLLABLE_ORTHANT_CLAIM`;
- `_CONTROLLABLE_ORTHANT_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts`
  (`narrowness_condition`, `same_side_products`,
  `no_member_in_orthant`), `excluded_claims`, `conclusion`;
- `controllable_orthant_facts` — точный rational пересчёт произведений
  строки, χ по (1.38) и включения `b_k ⊆ rowSum`;
- `check_controllable_orthant_proof` — сверка объявленных флагов;
- `_TRUSTED_BASE_CHECKERS`. В `_BOOK_REFERENCES` записи нет (позиции 5.4.3
  в индексе нет).

## 4. Границы

- Только rational концы и одна строка; ортант задаётся условием на знак
  произведений, а не явным sgn-вектором.
- NP-трудность, полная матричная формулировка, перебор ортантов и
  binary64/compiled исполнение — вне claim.
