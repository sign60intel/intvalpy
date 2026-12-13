# P2.7 — bounds tracking для «ветвей и границ» (§6.9): SPEC

Дата: 2026-12-13.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§6.9 «Алгоритмы типа „ветвей и границ“», таблица 6.6 и вспомогательные
конструкции: отслеживание `Arg Ψ(X)` и `Arg Θ(X)`, нижняя оценка
`Φ(X) = Ψ(X)/Θ(X)`.

**§6.9 не входит в фиксированный индекс 65 позиций**, поэтому claim не
имеет book index reference и не меняет BCI (индекс не расширяется).

Машинно проверено:

1. `Θ(X) = Σ_j mag X_j` — максимум `Θ(x) = Σ_j |x_j|` по брусу `X`,
   достигаемый в вершине, которая в каждой компоненте выбирает конец с
   большим модулем (псевдокод книги для `Θ(X)` и `Arg Θ(X)`).
2. Для линейной формы `Σ_j c_j x_j` минимум и максимум по `X` равны
   суммам концевых экстремумов и достигаются в вершинах, выбираемых по
   знаку коэффициентов (отслеживание `Arg` для (6.41)).
3. Если `Ψ(x) = R − |M − Σ_j x_j y_j| ≥ 0` в точке `x ∈ X`, то нижняя
   оценка бруса `Φ(X) = (R − mag(M − Σ_j X_j y_j)) / Θ(X)` не превосходит
   `Φ(x) = Ψ(x)/Θ(x)`.

Не формализованы: сам алгоритм таблицы 6.6, гарантия конечности за не
более чем `2l` шагов, монотонность ведущих оценок и точность оценки при
пересечении `Arg Ψ(X) ∩ Arg Θ(X) ≠ ∅`.

## 2. Claim

`kernel.branch_and_bound_bounds.v1` — `kernel/BranchAndBoundBounds.lean`.

Главная теорема: `phi_lower_bound`.

Вспомогательные определения и леммы: `magEndpoint`,
`magEndpoint_member`, `abs_magEndpoint`, `abs_le_mag`, `theta_le`,
`theta_attained`, `mul_bounds`, `boxDot`, `boxDot_member`,
`boxDot_proper`, `lowerVertex`, `upperVertex`, их принадлежность брусу и
достижение экстремумов (`lowerVertex_attains`, `upperVertex_attains`).

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `BRANCH_AND_BOUND_BOUNDS_CLAIM`;
- `_BRANCH_AND_BOUND_BOUNDS_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts`
  (`theta_maximum_attained`, `linear_bounds_hold`, `phi_bound_holds`),
  `excluded_claims`, `conclusion`;
- `branch_and_bound_bounds_facts` — точный rational пересчёт `Θ`, вершины
  с максимальным модулем, экстремумов линейной формы с вершинами и
  нижней оценки `Φ(X) ≤ Φ(x)`;
- `check_branch_and_bound_bounds_proof` — сверка `theta_box` и флагов;
- `_TRUSTED_BASE_CHECKERS`; без записи в `_BOOK_REFERENCES`.

## 4. Границы

- Только rational proper интервалы и точки из бруса.
- Алгоритм таблицы 6.6, конечность за `2l` шагов, монотонность оценок и
  точность при пересечении аргументов — вне claim.
