# P3.4 — управляемое множество решений (теорема 5.4.2): SPEC

Дата: 2026-12-13.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§5.4 «Управляемое множество решений интервальных уравнений»:

```text
Ξctl(A, b) = { x ∈ ℝⁿ | (∀b ∈ b)(∃A ∈ A)(Ax = b) } = { x | A · x ⊇ b }.
```

Теорема 5.4.2: если для всех `i`
(i) `b_i ≠ 0`,
(ii) `−1 < max{χ(a_ij)} ≤ χ(b_i)`,
и «средняя система» `(mid A)x = mid b` совместна, то её решение принадлежит
`Ξctl(A, b)` (и множество непусто).

Машинно проверен **рациональный конечный срез**: proper интервалы,
рациональное решение средней системы. NP-трудность распознавания
непустоты, представление Лакеева–Носкова (5.31), критерии непустоты по
ортантам, максимум распознающего функционала и binary64/compiled
исполнение не формализованы.

## 2. Claim

`kernel.controllable_midpoint_member.v1` — `kernel/ControllableSet.lean`.

Главная теорема: `controllable_midpoint_member`.

Вспомогательные определения и леммы: `mid_neg`,
`mag_eq_abs_mid_add_rad`, `mid_zero_narrowness`,
`mid_ne_zero_of_narrowness`, `included_neg_iff`,
`included_of_mid_eq_of_narrowness` (предложение 5.4.1 в рабочей форме:
`mid p = mid q ≠ 0`, `χ(p) ≤ χ(q)` ⇒ `p ⊇ q`),
`narrowness_sumIntervals_le` (нестрогая версия (1.43) для суммы).

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `CONTROLLABLE_MIDPOINT_CLAIM`;
- `_CONTROLLABLE_MIDPOINT_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts` (`criterion_applies`,
  `controllable_membership`, `conclusion_agrees`), `excluded_claims`,
  `conclusion`;
- `controllable_midpoint_facts` — точный rational пересчёт условий
  теоремы 5.4.2 и включения `b ⊆ A·x`;
- `check_controllable_midpoint_proof` — сверка флагов;
- `_TRUSTED_BASE_CHECKERS` и `_BOOK_REFERENCES[claim] = ('5.4.2',)`.

## 4. Границы

- Только rational proper интервалы и конкретное решение средней системы.
- Теорема Лакеева–Носкова (5.4.1), NP-трудность, ортантные критерии и
  binary64/compiled исполнение — вне claim.
