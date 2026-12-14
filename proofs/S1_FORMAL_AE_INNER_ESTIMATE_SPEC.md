# S1 — теорема 11.2.2 (формальное решение ⇒ внутренняя оценка): SPEC

Дата: 2026-12-14.
Статус: scoped slice трека `11_4_2_PLAN.md`. Не меняет stage/status,
freeze-tag, non-claims, гейты и Level 3/4.

Book reference: 11.2.2. Позиция индекса 11.2.2 остаётся за broader-контрактом
`formal_ae.inner_estimate.v1`; у нового claim'а index-ссылки нет, BCI не
меняется.

## 1. Книга

§11.2, теорема 11.2.2. Если правильный интервальный вектор `x*` является
формальным решением уравнения в дуализациях `Ac x = bc` (11.7), то
`x* ⊆ ΞAβ(A,b)`, то есть `x*` — внутренняя оценка множества AE-решений.

Доказательство книги: для точки `x ∈ x*` монотонность операций KR по
включению даёт `Ac x ⊆ Ac x* = bc`, а по теореме 5.2.2 это означает
`x ∈ ΞAβ(A,b)`.

## 2. Claim

`kernel.formal_ae_inner_estimate.v1` — `kernel/FormalAEInnerEstimate.lean`.

Главные теоремы:

- `included_krMul_of_right`, `included_krMul_of_left` и
  `included_krMul_both` — монотонность умножения KR по каждому и по
  обоим аргументам относительно `Included`, для всех пар концов;
- `krMul_dual` — `dual (a · b) = dual a · dual b`;
- `krMul_lower_mono`, `krMul_lower_mono_left` — нижний конец
  произведения антитонен по каждому аргументу в порядке включения;
- `Included_trans` — транзитивность включения;
- `formal_solution_inner_estimate` — для характеристической матрицы `Ac`,
  правой части `bc`, интервального вектора `x` и точки `p ∈ x`: если все
  строки формально решены, `Ac x = bc`, то для каждой строки
  `Ac·p ⊆ bc`.

Формализация сильнее книжной посылки: правильность `x` не требуется
отдельно, она следует из существования точки `p ∈ x`.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `FORMAL_AE_INNER_ESTIMATE_CLAIM`;
- `_FORMAL_AE_INNER_ESTIMATE_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts` (`point_member`,
  `formal_solution_row`, `row_inclusion`, `inner_row_estimate`),
  `excluded_claims`, `conclusion`;
- `formal_ae_inner_estimate_facts` — точный rational пересчёт произведения
  строки на решение и на точку, проверка формальной строки и включения;
- `check_formal_ae_inner_estimate_proof` — сверка объявленных флагов;
- `_TRUSTED_BASE_CHECKERS`. В `_BOOK_REFERENCES` записи нет.

## 4. Границы

- Одна строка характеристической системы, rational концы, KR-арифметика
  ядра.
- Максимальность, критерий столбцов 11.4.2, кванторная семантика за
  пределами характеристического включения, binary64/compiled исполнение
  не покрыты.
