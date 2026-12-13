# P2.3 — распознающий функционал `Tol` (теорема 6.5.1): SPEC

Дата: 2026-12-13.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§6.5 «Полное исследование разрешимости», теорема 6.5.1 и
предложение 6.5.1.

Для интервальной `m × n` матрицы `A`, интервального `m`-вектора `b` и
точки `x ∈ ℝⁿ` распознающий функционал

```text
Tol(x) = min_i { rad b_i − | mid b_i − Σ_j A_ij x_j | }
       = min_i { rad b_i − Σ_j rad A_ij |x_j|
                 − | Σ_j mid A_ij x_j − mid b_i | }.
```

Теорема 6.5.1: `x ∈ Ξtol(A, b)` (то есть `A x ⊆ b`) равносильно
`Tol(x) ≥ 0`. Предложение 6.5.1: `Tol` вогнут.

Машинно проверен **рациональный конечный срез**: `A` — proper
интервальная матрица с рациональными концами, `b` — rational proper
intervals, `x ∈ ℚⁿ`. Вещественные `x`, непрерывность/липшицевость,
полиэдральность (6.5.2), достижение максимума (6.5.3), interior
(6.5.4–6.5.5), перечисление множества решений и compiled/binary64
исполнение не формализованы.

## 2. Claim

`kernel.tolerance_recognizing_functional.v1` —
`kernel/ToleranceFunctional.lean`.

Главные теоремы:

- `tolerance_membership_iff_nonnegative` — построчная эквивалентность
  `Included (rowProduct A x i) (b i) ↔ 0 ≤ tolRowPoint A b x i`
  (теорема 6.5.1 в row-форме);
- `tolerance_membership_iff_value_nonnegative` — эквивалентность
  `toleranceMember A b x ↔ 0 ≤ tolValue A b x`, где `tolValue` — минимум
  по строкам через `Finset.inf'` (теорема 6.5.1 в форме множества
  уровня);
- `tolerance_functional_concave` — вогнутость `tolValue` на
  `x ∈ ℚⁿ` (предложение 6.5.1).

Вспомогательные леммы:

- `pointInterval`, `mid`, `rad`, `rowProduct`, `toleranceMember`,
  `tolRow`, `tolRowPoint`, `tolValue` — определения;
- `mid_pointInterval`, `rad_pointInterval`, `mid_add`, `rad_add` —
  аддитивность середины и радиуса;
- `standardLower_pointInterval`, `standardUpper_pointInterval`,
  `mid_pointMul`, `rad_pointMul` — умножение интервала на точечный
  скаляр: `rad (A_ij · x_j) = rad A_ij · |x_j|` для proper `A_ij`;
- `lower_eq_mid_sub_rad`, `upper_eq_mid_add_rad`,
  `included_iff_abs_mid_add_rad` — включение
  `J ⊆ I ↔ |mid I − mid J| + rad J ≤ rad I`;
- `mid_rowProduct`, `rad_rowProduct`, `rowProduct_proper` — середина,
  радиус и properness интервального row-product;
- `max_abs_sub_add`, `mag_sub_pointInterval_eq` — магнитуда
  `|m − J| = |m − mid J| + rad J`;
- `tolRow_eq_tolRowPoint` — совпадение интервальной и точечной форм
  строки `Tol`;
- `abs_weighted_le`, `tolRowPoint_concave` — выпуклость модуля и
  вогнутость строки;
- `tolerance_functional_concave` — минимум вогнутых функций вогнут.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `TOLERANCE_RECOGNIZING_FUNCTIONAL_CLAIM`;
- `_TOLERANCE_RECOGNIZING_FUNCTIONAL_SPEC` с полями
  `theorem_name`, `external_hypotheses = ()`, `checked_facts`
  (`row_inclusions_hold`, `functional_nonnegative`,
  `characterization_agrees`, `concavity_holds`), `excluded_claims`,
  `conclusion`;
- `tolerance_recognizing_functional_facts` — независимый rational
  пересчёт: интервальный row-product, `Tol`, membership и проверка
  вогнутости на `point`, `secondPoint`, `weight ∈ [0, 1]`;
- `check_tolerance_recognizing_functional_proof` — сверка
  объявленных флагов, `tolerance_value` и пересчитанных фактов;
- `_TRUSTED_BASE_CHECKERS` и
  `_BOOK_REFERENCES[claim] = ('6.5.1',)`.

## 4. Границы

- Только rational данные и proper интервалы; деление, трансцендентные
  операции и binary64 не входят.
- `Tol` реализован как минимум по строкам конечной матрицы размера
  `(m+1) × n`; пустые матрицы исключены типом `Fin (m+1)`.
- Вогнутость проверена на рациональных выпуклых комбинациях; вещественная
  непрерывность и липшицевость — вне claim.
- Полиэдральность, максимум `Tol`, interior-характеризация, перебор
  вершин и optimality — вне claim.
