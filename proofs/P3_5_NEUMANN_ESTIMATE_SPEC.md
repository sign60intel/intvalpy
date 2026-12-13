# P3.5 — явная начальная оценка (предложение 5.8.1): SPEC

Дата: 2026-12-13.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§5.8 «Предварительное оценивание множеств решений», предложение 5.8.1:

> Пусть матрицы `A, Λ ∈ ℝⁿˣⁿ` таковы, что `η := ‖I − ΛA‖ < 1` в некоторой
> матричной норме. Тогда для решения системы `Ax = b` в согласованной
> векторной норме справедлива оценка `‖x‖ ≤ ‖Λb‖ / (1 − η)`.

Машинно проверен **рациональный конечный срез** в чебышёвской норме:
для точечных рациональных матриц `A, Λ` и векторов `b, x` с `A x = b`,
если `‖I − ΛA‖∞ < 1`, то `‖x‖∞ ≤ ‖Λb‖∞ / (1 − ‖I − ΛA‖∞)`.

Интервальное включение `Ξuni(A, b) ⊆ [−θ, θ]·e` (предложение 5.8.2),
Krawczyk-уточнение, оптимальный выбор нормы и binary64/compiled
исполнение не формализованы.

## 2. Claim

`kernel.neumann_initial_estimate.v1` — `kernel/NeumannInitialEstimate.lean`.

Главная теорема: `neumann_initial_estimate`.

Вспомогательные леммы: `vecNorm_add_le`, `vecNorm_sub_le`; используются
`matVec_matMul`, `sub_one_matVec`, `vecNorm_matVec_le`, `matNorm_nonneg`,
`le_vecNorm` из `kernel.NeumannRegularity`/`kernel.NeumannInverse`.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `NEUMANN_INITIAL_ESTIMATE_CLAIM`;
- `_NEUMANN_INITIAL_ESTIMATE_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts` (`contractive`,
  `solution_holds`, `estimate_holds`), `excluded_claims`, `conclusion`;
- `neumann_initial_estimate_facts` — точный rational пересчёт `η`,
  решения `Ax = b` и оценки `‖x‖∞ ≤ ‖Λb‖∞/(1−η)`;
- `check_neumann_initial_estimate_proof` — сверка флагов;
- `_TRUSTED_BASE_CHECKERS` и `_BOOK_REFERENCES[claim] = ('5.8.1',)`.

## 4. Границы

- Только rational точечные матрицы и чебышёвская норма.
- Предложение 5.8.2, Krawczyk-уточнение и optimality нормы — вне claim.
