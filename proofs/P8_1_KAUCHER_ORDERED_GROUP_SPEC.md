# P8.1 — аддитивная решёточно-упорядоченная группа KR: SPEC

Дата: 2026-12-14.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

Book reference: §1.7. В фиксированном индексе 65 позиций у §1.7 одна
позиция — 1.7.1, уже связанная с `kernel.lakaev_multiplication.v1`.
Поэтому новый claim не имеет index-ссылки, и BCI не меняется.

## 1. Книга

§1.7б–1.7в. Полная интервальная арифметика Каухера `KR` — это решётка
по включению (1.59), а относительно сложения (поконцевого) она является
коммутативной группой, изоморфной аддитивной группе `R²`. В книге
зафиксированы:

```text
dual(a + b) = dual a + dual b                     (1.64)
a + (b ∧ c) = (a + b) ∧ (a + c)                    (1.72)
a + (b ∨ c) = (a + b) ∨ (a + c)                    (1.73)
```

и монотонность арифметических операций по включению `⊆` (§1.7в).

## 2. Claim

`kernel.kaucher_ordered_group.v1` — `kernel/KaucherOrderedGroup.lean`.

Главные теоремы: `add_commutative`, `add_associative`, `add_zero`,
`zero_add`, `add_opp`, `opp_add`, `dual_add` (1.64), `add_meet` (1.72),
`add_join` (1.73), `add_monotone` (монотонность по `Included`).

Все утверждения — поконцевые тождества для произвольных рациональных
пар, правильных и неправильных.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `KAUCHER_ORDERED_GROUP_CLAIM`;
- `_KAUCHER_ORDERED_GROUP_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts`
  (`addition_group_laws`, `dual_add_law`,
  `addition_distributes_over_lattice`, `inclusion_monotone`),
  `excluded_claims`, `conclusion`;
- `kaucher_ordered_group_facts` — точный rational пересчёт групповых
  законов, (1.64), (1.72)–(1.73) и монотонности на трёх интервалах;
- `check_kaucher_ordered_group_proof` — сверка объявленных флагов;
- `_TRUSTED_BASE_CHECKERS`. В `_BOOK_REFERENCES` записи нет (позиции для
  этого slice'а в индексе нет).

## 4. Границы

- Только rational концы и аддитивная структура; умножение KR не входит.
- Ассоциативность умножения KR, полная мультипликативная алгебра,
  формулы деления, степени, binary64/compiled исполнение — вне claim.
