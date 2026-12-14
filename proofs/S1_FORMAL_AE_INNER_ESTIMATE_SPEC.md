# S1 — теорема 11.2.2 (формальное решение ⇒ внутренняя оценка): SPEC

Дата: 2026-12-14.
Статус: scoped slice трека `11_4_2_PLAN.md`. Не меняет stage/status,
freeze-tag, non-claims, гейты и Level 3/4.

Book reference: 11.2.2. Позиция индекса 11.2.2 привязана к этому claim'у
(`_BOOK_REFERENCES`); BCI не меняется (M partial = C partial по весу).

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
  `Ac·p ⊆ bc`;
- `krMul_point_lower`, `krMul_point_upper`,
  `productAt_point_eq_kaucherRowSum` — точечная форма произведения KR
  совпадает с `kaucherRowSum` из 5.2.3;
- `formal_solution_ae_inclusion` — для правильных `A∀, A∃, b∀, b∃`:
  характеристическое включение в точке даёт AE-включение 5.2.2
  `A∀p − b∀ ⊆ b∃ − A∃p`;
- `formal_solution_ae_predicate` — тот же мост в форме кванторного
  AE-предиката (через `ae_characterization`).

Формализация сильнее книжной посылки: правильность `x` не требуется
отдельно, она следует из существования точки `p ∈ x`.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `FORMAL_AE_INNER_ESTIMATE_CLAIM`;
- `_FORMAL_AE_INNER_ESTIMATE_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts`
  (`characteristic_matrix_matches_split`, `characteristic_rhs_matches_split`,
  `point_member`, `formal_solution_row`, `row_inclusion`, `ae_row_inclusion`,
  `characterization_agrees`, `inner_row_estimate`), `excluded_claims`,
  `conclusion`;
- `formal_ae_inner_estimate_facts` — точный rational пересчёт произведения
  строки на решение и на точку, разбиения `A∀/A∃`, `b∀/b∃` и его согласия с
  характеристическими данными, AE-включения 5.2.2 и согласия 5.2.3;
- `check_formal_ae_inner_estimate_proof` — сверка объявленных флагов;
- `_TRUSTED_BASE_CHECKERS`; `_BOOK_REFERENCES` → `('11.2.2',)`.

## 4. Границы

- Одна строка характеристической системы и одна точка, rational концы,
  KR-арифметика ядра; исходные интервалы правильные.
- Максимальность, критерий столбцов 11.4.2, кванторная семантика для
  неправильных исходных данных, binary64/compiled исполнение не покрыты.
