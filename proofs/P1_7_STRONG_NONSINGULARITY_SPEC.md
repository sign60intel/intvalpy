# P1.7 — сильная неособенность (норменный достаточный критерий): SPEC

Дата: 2026-12-13.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§2.6 «Сильно неособенные интервальные матрицы», определение 2.6.1 и
предложение 2.6.1. Интервальная матрица `A` сильно неособенна, если
`(mid A)⁻¹A` существует и неособенна; предложение 2.6.1 даёт точный
критерий `ρ(|(mid A)⁻¹|·rad A) < 1`.

Машинно проверен **достаточный норменный срез** без спектрального радиуса:
если рациональные матрицы `mid`, `inverseMid`, `radius` таковы, что
`inverseMid · mid = I`, `radius ≥ 0` и
`‖ |inverseMid| · radius ‖∞ < 1`, то для любого рационального возмущения
`D` с `|D_ij| ≤ radius_ij` матрица `mid + D` имеет двустороннюю
рациональную обратную.

Поскольку `‖·‖∞ ≥ ρ(·)`, проверенное условие влечёт `ρ(|(mid A)⁻¹|·rad A) < 1`
для соответствующим образом построенных `mid` и `rad`; но сама
спектральная формулировка, необходимость и интервальная конструкция
`(mid A)⁻¹A` не формализованы.

## 2. Claim

`kernel.strong_nonsingularity.v1` — `kernel/StrongRegularity.lean`,
теорема `interval_strongly_nonsingular`.

Вспомогательные леммы:

- `absMatrix` — поэлементный модуль рациональной матрицы;
- `abs_matMul_le` — поэлементная оценка `|L·R| ≤ |L|·bound` при
  `|R_ij| ≤ bound_ij`;
- `matNorm_matMul_le` — `‖L·R‖∞ ≤ ‖ |L|·bound ‖∞`;
- `matMul_assoc`, `one_matMul`, `matMul_one` — алгебра матричного
  произведения;
- `left_inverse_regular` — квадратная рациональная матрица с левой
  обратной имеет двустороннюю обратную (конечномерность);
- `perturbed_identity_regular` — `I − L·R` обратима при
  `‖ |L|·bound ‖∞ < 1` и `|R| ≤ bound` (через P1.4);
- `sub_one_neg_matMul`, `matMul_add_of_left_inverse` — тождества
  `I − C(−D) = I + C·D` и `C(M+D) = I + C·D` при `C·M = I`.

Основная теорема: из `I + inverseMid·D` обратимой и левой обратной
`(I + inverseMid·D)⁻¹·inverseMid` к `mid + D` конечномерность даёт
двустороннюю обратную.

`scope=partial`: точный ρ-критерий, необходимость, интервальная
арифметика `mid/rad`, enclosure обратной и множества решений — вне claim.

## 3. Checker

`strong_nonsingularity_facts` пересчитывает по рациональному свидетелю:

- `mid_left_inverse_holds`: `inverseMid · mid = I`;
- `radius_nonnegative`: `radius_ij ≥ 0`;
- `row_sum_contraction_holds`: `‖ |inverseMid| · radius ‖∞ < 1`;
- `deviation_within_radius`: `|deviation_ij| ≤ radius_ij`;
- `right_inverse_holds`, `left_inverse_holds`:
  `(mid + D)·B = B·(mid + D) = I`.

`check_strong_nonsingularity_proof` сверяет объявленные флаги с
пересчётом и требует, чтобы все шесть фактов были истинны.

## 4. Исключения

`verified_compiled_kernel`, `IEEE_754_rounding`,
`Cython_extension_conformance`, `compiled_binary64_conformance`,
`compiled_fenv_conformance`, `verified_libm_conformance`,
`transcendental_operations`, `division_support`, `integer_power_support`,
`machine_checked_mean_value_theorem`, `spectral_radius_conformance`,
`exact_book_criterion_necessity`, `interval_arithmetic_mid_rad_construction`,
`interval_inverse_enclosure`, `solution_set_preservation`,
`optimal_or_sharp_enclosure`.

## 5. Индекс

Позиция §2.6.1 «Критерий сильной неособенности» переведена `W → M`
(64 → 65 позиций не менялось), статус M (partial). BCI 0.2323 → 0.2385
(15.5/65); статусы M=11, C=11, W=40, A=3.

## 6. Приёмка

- Lake build — success (5056 jobs, `StrongRegularity` добавлен);
- manifest `--check` — current (180 теорем, 175 claim);
- `book_coverage --check` — 65 позиций, BCI ≈ 0.2385;
- `test_strong_nonsingularity_core.py` — 12/12;
- manifest/trusted-base/metadata/docs-тесты — зелёные.
