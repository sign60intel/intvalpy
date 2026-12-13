# P3.2 — модульная характеризация Рона (теорема 5.2.4): SPEC

Дата: 2026-12-13.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§5.2, теорема 5.2.4 (характеризация Рона множеств AE-решений) и
формула (5.18):

```text
| (mid A)·x − mid b | ≤ (rad A∃ − rad A∀)·|x| + (rad b∃ − rad b∀),
```

где `A = A∀ + A∃`, `b = b∀ + b∃` — дизъюнктные разложения по типам
неопределённости. Это переформулировка включения (5.15) в виде линейных
неравенств с модулями.

Машинно проверен **рациональный конечный срез**: proper интервальные
матрицы/векторы и `x ∈ ℚⁿ`. Перечисление AE-множеств, теорема 5.2.3
(характеристическая матрица Каухера), пересечение с ортантами (5.2.5),
управляемые множества (§5.4) и сложность AE-множеств не формализованы.

## 2. Claim

`kernel.ae_modulus_characterization.v1` — `kernel/AeModulus.lean`.

Главная теорема: `ae_modulus_characterization` — эквивалентность
AE-предиката и (5.18).

Вспомогательные леммы: `mid_neg`, `rad_neg`, `mid_sub`, `rad_sub`,
`row_modulus_iff` (однострочная форма через
`included_iff_abs_mid_add_rad` и `mid_rowProduct`/`rad_rowProduct` из
P2.3).

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `AE_MODULUS_CLAIM`;
- `_AE_MODULUS_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts` (`inclusion_holds`,
  `modulus_holds`, `characterization_agrees`), `excluded_claims`,
  `conclusion`;
- `ae_modulus_facts` — точный rational пересчёт включения (5.15) и
  модульного условия (5.18);
- `check_ae_modulus_proof` — сверка флагов;
- `_TRUSTED_BASE_CHECKERS` и `_BOOK_REFERENCES[claim] = ('5.2.4',)`.

## 4. Границы

- Только rational proper интервалы; обе стороны (включение и модульное
  условие) пересчитываются точно.
- 5.2.3, 5.2.5, управляемые множества, сложность AE-множеств и
  binary64/compiled исполнение — вне claim.
