# P8.1a — формулы Лакеева для умножения в KR (предложение 1.7.1): SPEC

Дата: 2026-12-13.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§1.7 «Полная интервальная арифметика», предложение 1.7.1 (формулы Лакеева).
Для `a = [a̲, ā]`, `b = [b̲, b̄] ∈ KR` и `x⁺ := max{x, 0}`,
`x⁻ := max{−x, 0}`:

```text
a · b = [ max{a̲⁺b̲⁺, ā⁻b̄⁻} − max{ā⁺b̲⁻, a̲⁻b̄⁺},
          max{ā⁺b̄⁺, a̲⁻b̲⁻} − max{a̲⁺b̄⁻, ā⁻b̲⁺} ].

если один из a, b правильный:
a · b = [ a̲⁺b̲⁺ + ā⁻b̄⁻ − max{ā⁺b̲⁻, a̲⁻b̄⁺},
          max{ā⁺b̄⁺, a̲⁻b̲⁻} − a̲⁺b̄⁻ − ā⁻b̲⁺ ];              (1.70)

если один правильный, а другой неправильный:
a · b = [ a̲⁺b̲⁺ + ā⁻b̄⁻ − ā⁺b̲⁻ − a̲⁻b̄⁺,
          ā⁺b̄⁺ + a̲⁻b̲⁻ − a̲⁺b̄⁻ − ā⁻b̲⁺ ].               (1.71)
```

Машинно проверены все три тождества для произвольных конечных рациональных
пар концов; `krMul` — endpoint-формула из Python trusted base.

Непокрытыми остаются формулы деления KR (`a / b := a · [1/b, 1/b]`),
binary64-арифметика и compiled-исполнение.

## 2. Claim

`kernel.lakaev_multiplication.v1` — `kernel/LakaevProduct.lean`.

Главная теорема: `lakaev_multiplication` (конъюнкция трёх утверждений).
Вспомогательные: `krMul_eq_lakaev` (общая формула), 
`krMul_eq_lakaev_of_proper` (1.70), `krMul_eq_lakaev_of_mixed` (1.71),
`max_eq_add_of_mul_eq_zero`, `posPart_mul_negPart`,
`posPart_mul_negPart_of_le`, `negPart_mul_posPart_of_le`,
`interval_posPart_eq`, `interval_negPart_eq`.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `LAKAEV_MULTIPLICATION_CLAIM`;
- `_LAKAEV_MULTIPLICATION_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts`
  (`general_formula_agrees`, `one_proper_formula_agrees`,
  `mixed_formula_agrees`), `excluded_claims`, `conclusion`;
- `lakaev_multiplication_facts` — точный rational пересчёт трёх формул и
  их сравнение с `_kaucher_mul`;
- `check_lakaev_multiplication_proof` — сверка объявленных флагов;
- `_TRUSTED_BASE_CHECKERS` и `_BOOK_REFERENCES[claim] = ('1.7.1',)`.

## 4. Границы

- Только rational концы и формулы умножения; правильность множителей
  является гипотезой соответствующих тождеств, а не проверяемым условием.
- Формулы деления KR, binary64 и compiled-исполнение — вне claim.
