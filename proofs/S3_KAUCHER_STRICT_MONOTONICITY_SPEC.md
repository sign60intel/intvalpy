# S3 — строгая монотонность умножения KR: SPEC

Дата: 2026-12-14.
Статус: scoped slice трека `11_4_2_PLAN.md`. Не меняет stage/status,
freeze-tag, non-claims, гейты и Level 3/4.

Book reference: нет отдельной позиции индекса. Результат используется в
доказательстве 11.4.2 (§11.4), но сам по себе не является книжной
теоремой; BCI не меняется.

## 1. Постановка

Для интервала `a` в арифметике Каухера умножение на `a` монотонно по
включению. Строгая версия нужна, чтобы из `b ⊂ c` получать
`a·b ⊂ a·c`. Наивная формулировка «для ненулевого правильного `a`»
**ложна**: при `a = [-3, 0]`, `b = [-3, -3]`, `c = [-3, -2]` имеем
`b ⊂ c`, но `a·b = a·c = [0, 9]`.

Верное условие — `0 ∉ pro a`, то есть `avoidsZero a`: оба конца строго
одного знака. Тогда умножение на `a` обратимо в мультипликативной группе
`P ∪ (−P)` и строго монотонно.

## 2. Claim

`kernel.kaucher_strict_monotonicity.v1` —
`kernel/KaucherStrictMonotonicity.lean` (214 строк).

Главные теоремы:

- `piecewise_linear_injective` — кусочно-линейное отображение с двумя
  ненулевыми наклонами одного знака инъективно;
- `krMul_lower_eq_of_pos`, `krMul_upper_eq_of_pos`,
  `krMul_lower_eq_of_neg`, `krMul_upper_eq_of_neg` — точные поконцевые
  формулы произведения при множителе фиксированного знака;
- `krMul_right_eq_of_pos`, `krMul_right_eq_of_neg` — инъективность;
- `krMul_right_injective_of_avoidsZero`:
  `Function.Injective (fun right => krMul left right)` при
  `avoidsZero left`;
- `krMul_strict_right_of_included`: при `avoidsZero left`, `inner ⊆ outer`
  и `inner ≠ outer` — `Included` сохраняется и становится строгим
  (`krMul left inner ≠ krMul left outer`).

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `KAUCHER_STRICT_MONOTONICITY_CLAIM`;
- `_KAUCHER_STRICT_MONOTONICITY_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts` (`left_avoids_zero`,
  `included`, `distinct`, `strict_products`, `strict_monotonicity`),
  `excluded_claims`, `conclusion`;
- `kaucher_strict_monotonicity_facts` — точный rational пересчёт знака
  множителя, включения, различия и строгости произведений;
- `check_kaucher_strict_monotonicity_proof` — сверка объявленных флагов;
- `_TRUSTED_BASE_CHECKERS`. В `_BOOK_REFERENCES` записи нет.

## 4. Границы

- Только rational концы и строгость по правому аргументу.
- Множители, содержащие нуль; строгость по левому аргументу; полные
  мультипликативные законы группы; теорема 11.4.2; binary64/compiled
  исполнение — вне claim.
