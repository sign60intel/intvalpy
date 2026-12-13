# P3.2c — характеристическая матрица Каухера (теорема 5.2.3): SPEC

Дата: 2026-12-13.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§5.2, определение 5.2.3 и теорема 5.2.3:

```text
Ac := A∀ + dual A∃,  bc := dual b∀ + b∃,
x ∈ ΞAE  ⟺  Ac · x ⊆ bc     (5.16)
```

в полной интервальной арифметике Каухера. Для точечного `x` произведение
Каухера задаётся концами: при `x_j ≥ 0` берётся нижний конец элемента
матрицы, при `x_j < 0` — верхний (соответственно для верхнего конца).

**§5.2.3 не входит в фиксированный индекс 65 позиций**, поэтому claim не
имеет book index reference и не меняет BCI.

Машинно проверен **рациональный конечный срез**: proper интервальные
матрицы/векторы и `x ∈ ℚⁿ`. Система (5.22), вершины 5.2.5, вещественные
данные и binary64/compiled исполнение не формализованы.

## 2. Claim

`kernel.ae_kaucher_characteristic.v1` — `kernel/AeKaucher.lean`.

Главная теорема: `ae_characterization_kaucher` — эквивалентность
включения (5.15) и включения Каухера (5.16).

Вспомогательные определения и леммы: `kaucherRowSum`, `characteristicRow`,
`characteristicRhs`, `rowSum_endpoint_lower`,
`rowSum_endpoint_upper`, `kaucher_term`, `kaucher_lower_eq`,
`kaucher_upper_eq`, `characteristic_rhs_lower`,
`characteristic_rhs_upper`.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `AE_KAUCHER_CLAIM`;
- `_AE_KAUCHER_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts` (`inclusion_holds`,
  `kaucher_inclusion_holds`, `characterization_agrees`),
  `excluded_claims`, `conclusion`;
- `ae_kaucher_facts` — точный rational пересчёт обоих включений;
- `check_ae_kaucher_proof` — сверка флагов;
- `_TRUSTED_BASE_CHECKERS`; без записи в `_BOOK_REFERENCES`.

## 4. Границы

- Только rational proper интервалы; произведение Каухера реализовано в
  концевой форме для точечного `x`.
- Система (5.22), вершинная характеризация 5.2.5 и compiled/binary64
  исполнение — вне claim.
