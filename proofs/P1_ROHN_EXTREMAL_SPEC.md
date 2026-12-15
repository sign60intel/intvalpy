# P1/глава 9 — теорема Рона 9.3.1: SPEC

Дата: 2026-12-15.
Статус: scoped slice трека `BOOK_VALUE_PLAN.md` (P1, глава 9).
Не меняет stage/status, freeze-tag, non-claims, гейты и Level 3/4.

Book reference: 9.3.1. Позиция индекса 9.3.1 привязана к этому claim'у
(`_BOOK_REFERENCES`); W→M partial повышает BCI.

## 1. Книга

§9.3, теорема 9.3.1 (Рон). Для неособенной квадратной интервальной
матрицы `A` и вектора `b`, для каждой матрицы знаков `Sgn(y)` система

```text
(mid A − Sgn(y)·(rad A)·Sgn(x))·x = mid b + Sgn(y)·rad b      (9.7)
```

имеет ровно одно решение, оно является экстремальным решением неравенства
Оеттли–Прагера, а выпуклая оболочка всех таких решений совпадает с
оболочкой `Ξ(A, b)`.

Книга не даёт доказательства (ссылается на [51], [18], [43]).

## 2. Claim

`kernel.rohn_extremal_core.v1` — `kernel/RohnExtremalCore.lean`.

- `extremal_equality` — если `sy` имеет элементы `±1`, `sx·x = |x|`,
  `R ≥ 0`, `br ≥ 0` и `x` решает (9.7), то
  `|C x − bc| = R|x| + br` покоординатно (экстремальное решение);
- `extremal_member` — применяя доказанную converse Оеттли
  (`oettli_united_residual_sufficient`), получаем возмущённую систему
  `A x = bp` с `|A − C| ≤ R`, `|bp − bc| ≤ br`, то есть `x ∈ Ξuni`.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `ROHN_EXTREMAL_CORE_CLAIM`;
- `_ROHN_EXTREMAL_CORE_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts` (`sign_matrix_valid`,
  `orthant_consistent`, `radii_nonnegative`,
  `characteristic_equation_recomputed`, `oettli_equality_recomputed`,
  `oettli_inequality_recomputed`, `perturbed_membership_witness`),
  `excluded_claims`, `conclusion`;
- `rohn_extremal_core_facts` — точный rational пересчёт (9.7), равенства и
  неравенства Оеттли и свидетеля возмущённой системы (через
  `oettli_sufficient_core_facts`);
- `check_rohn_extremal_core_proof` — сверка объявленных флагов;
- `_TRUSTED_BASE_CHECKERS`; `_BOOK_REFERENCES` → `('9.3.1',)`.

## 4. Границы

- Только rational данные и одна точка; `sy` — матрица знаков `±1`.
- Единственность решения (9.6) для каждой матрицы знаков, равенство
  выпуклых оболочек, перебор экстремальных решений, LP/FE, binary64 и
  compiled не покрыты.
