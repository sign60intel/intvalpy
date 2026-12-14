# P0/Oettli converse — SPEC

Дата: 2026-12-14.
Статус: scoped slice трека P0 (`BOOK_VALUE_PLAN.md`). Не меняет
stage/status, freeze-tag, non-claims, гейты и Level 3/4.

Book reference: нет отдельной позиции индекса. Результат вместе с уже
доказанной необходимостью даёт эквивалентность Оеттли–Прагера для
объединённого множества решений.

## 1. Постановка

Для рациональных `C, R : ℚ^{n×n}`, `b, δ, x : ℚ^n`, `R ≥ 0`, `δ ≥ 0`:

```text
|Σ_j C_ij x_j − b_i| ≤ Σ_j R_ij |x_j| + δ_i   для всех i
⟹ ∃ A : ℚ^{n×n}, bp : ℚ^n:
    |A_ij − C_ij| ≤ R_ij,  |bp_i − b_i| ≤ δ_i,  Σ_j A_ij x_j = bp_i.
```

Вместе с `oettli_united_residual_necessary` это даёт полную
характеризацию Оеттли–Прагера для `Ξuni`.

## 2. Claim

`solver.core.oettli_united_residual_sufficient.v1` —
`kernel/OettliCore.lean`.

Главные теоремы: `row_decomposition`, `oettli_united_residual_sufficient`,
`residualSign_mul_self`, `abs_residualSign`.

Конструкция: остаток строки `r` раскладывается как `T·t + e`, где
`T = Σ_j R_ij|x_j|`, `|t| ≤ 1`, `|e| ≤ δ`; затем
`A_ij = C_ij − R_ij·sign(x_j)·t_i`, `bp_i = b_i + e_i`.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `OETTLI_SUFFICIENT_CORE_CLAIM`;
- `_OETTLI_SUFFICIENT_CORE_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts` (`radius_nonnegative`,
  `residual_holds`, `witness_bounds`, `witness_solves`), `excluded_claims`,
  `conclusion`;
- `oettli_sufficient_core_facts` — точный rational пересчёт остатка,
  построение свидетеля `(A, bp)` и проверка его границ и уравнения;
- `check_oettli_sufficient_core_proof` — сверка объявленных флагов;
- `_TRUSTED_BASE_CHECKERS`. В `_BOOK_REFERENCES` записи нет.

## 4. Границы

- Только объединённое множество решений, rational данные.
- Допусковое и управляемое множества, LP/FE-решатели, binary64 и
  compiled-исполнение не покрыты.
