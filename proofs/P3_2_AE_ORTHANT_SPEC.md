# P3.2b — пересечение AE-множества с ортантом (теорема 5.2.5, выпуклость): SPEC

Дата: 2026-12-13.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§5.2, теорема 5.2.5 (пересечение AE-множества с ортантами), первая часть
утверждения:

> Пересечение множества AE-решений Ξ_Αβ(A, b) интервальной линейной
> системы уравнений с каждым из ортантов пространства ℝⁿ ... является
> выпуклым полиэдральным множеством.

Машинно проверена **выпуклость**: для знакового вектора `σ` (ортант),
двух точек `x, y` из ортанта, лежащих в ΞAE, и `t ∈ [0, 1]` точка
`t x + (1 − t) y` снова лежит в ортанте и в ΞAE. Основание: на фиксированном
ортанте концы интервального row-product линейны по точке, поэтому
включение `A∀x − b∀ ⊆ b∃ − A∃x` задаётся конечной системой линейных
неравенств.

**Характеризация вершин** из 5.2.5 (вершины суть решения точечных систем
с вершинными уравнениями `ã_i x = b̃_i` или `x_i = 0`), полиэдральные
алгоритмы и перечисление AE-множеств не формализованы.

## 2. Claim

`kernel.ae_orthant_convexity.v1` — `kernel/AeOrthant.lean`.

Главная теорема: `ae_orthant_convex`.

Вспомогательные определения и леммы: `Orthant`, `combination`,
`orthant_combination`, `min_mul_orthant_nonneg`,
`min_mul_orthant_nonpos`, `max_mul_orthant_nonneg`,
`max_mul_orthant_nonpos`, `rowSum_lower_on_orthant`,
`rowSum_upper_on_orthant`, `rowSum_combination_lower`,
`rowSum_combination_upper`.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `AE_ORTHANT_CLAIM`;
- `_AE_ORTHANT_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts` (`orthant_membership`,
  `ae_membership`, `convexity_holds`), `excluded_claims`, `conclusion`;
- `ae_orthant_facts` — точный rational пересчёт принадлежности ортанту и
  ΞAE для `left`, `right` и их выпуклой комбинации;
- `check_ae_orthant_proof` — сверка флагов;
- `_TRUSTED_BASE_CHECKERS` и `_BOOK_REFERENCES[claim] = ('5.2.5',)`.

## 4. Границы

- Только rational proper интервалы, знаковый вектор и `t ∈ [0, 1]`.
- Вершинная характеризация 5.2.5, полиэдральные алгоритмы, перечисление
  AE-множеств, управляемые множества и binary64/compiled исполнение —
  вне claim.
