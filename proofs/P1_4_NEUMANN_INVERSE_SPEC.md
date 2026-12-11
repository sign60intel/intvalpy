# P1.4 — оценка обратной матрицы: SPEC

Дата: 2026-12-11.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§2.7 «Обратные интервальные матрицы»: норменная оценка обратной через
сжатие `E = I − A`.

Доказан точечный рациональный аналог: если `‖E‖∞ < 1`, то `A = I − E`
имеет двустороннюю обратную `B`, и `‖B‖∞ ≤ 1 / (1 − ‖E‖∞)`. Это
норменная оценка Неймана, а не интервальный enclosure и не
спектральный критерий.

## 2. Claim

`kernel.neumann_inverse_bound.v1` — `kernel/NeumannInverse.lean`,
теорема `neumann_inverse_bound`.

- `toLin` — линейное отображение`x ↦ A x` над `ℚ`;
- `injective_sub_one`: `‖E‖∞ < 1 ⇒ I − E` инъективно (через P1.3);
- `LinearMap.injective_iff_surjective` даёт сюръективность в конечной
  размерности;
- обратная `B` строится по прообразам стандартного базиса;
- `matMul (I − E) B = one` и `matMul B (I − E) = one`;
- субмультипликативность row-sum нормы и `B = I + E B` дают
  `‖B‖∞ ≤ 1 / (1 − ‖E‖∞)`.

`scope=partial`: двусторонняя обратная и норменная оценка, но не
интервальная матрица, не Schultz enclosure, не ρ/Перрон–Фробениус.

## 3. Checker

`neumann_inverse_bound_facts` пересчитывает:
- `E = I − A`;
- `‖E‖∞` и `‖B‖∞` по суммам модулей строк;
- `A·B` и `B·A`;
- флаги `contraction_holds`, `right_inverse_holds`, `left_inverse_holds`,
  `norm_bound_holds` (точное сравнение `Fraction` с `1/(1−q)`).

`check_neumann_inverse_bound_proof` сверяет флаги с пересчётом и требует
все четыре факта.

## 4. Исключения

`verified_compiled_kernel`, `IEEE_754_rounding`, `Cython_extension_conformance`,
`compiled_binary64_conformance`, `compiled_fenv_conformance`,
`verified_libm_conformance`, `spectral_radius_conformance`,
`interval_matrix_inverse_enclosure`, `solution_set_preservation`,
`optimal_or_sharp_enclosure`.

## 5. Индекс

Добавлена позиция **§2.7** (M, partial). Курируемый список расширен
с 63 до 64 осознанно: это первая реально покрытая теорема §2.7, а не
лёгкая запись ради BCI. BCI: 0.218 → 0.222.

## 6. Приёмка

- Lake build — success (5050 jobs);
- manifest `--check` — current (177 теорем, 172 claim);
- `book_coverage --check` — 64 позиции, BCI ≈ 0.222;
- `test_neumann_inverse_bound_core.py` — 11/11;
- manifest/trusted-base/metadata/docs-тесты — зелёные.
