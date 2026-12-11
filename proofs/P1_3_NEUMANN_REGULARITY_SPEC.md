# P1.3 — критерий Неймана: SPEC

Дата: 2026-12-11.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§2.5 «Неособенные интервальные матрицы» / §2.7 «Обратные интервальные
матрицы»: норменный достаточный критерий регулярности через
`‖I − C A‖ < 1`.

Доказан **более сильный, чем ρ-критерий, норменный достаточный признак**:
если row-sum норма `I − C A` меньше 1, то `A` инъективна. Это фрагмент
теории §2.5, а не полная теорема 2.5.6 (Бек) и не enclosure обратной.

## 2. Claim

`kernel.neumann_regularity.v1` — `kernel/NeumannRegularity.lean`,
теорема `neumann_regularity`.

- `matNorm B = max_i Σ_j |B i j|` (row-sum operator norm);
- `matVec`, `matMul`, `one`, `sub` — точечные рациональные матрицы;
- `fixed_point_zero`: `‖B‖ < 1 ∧ B x = x ⇒ x = 0`;
- `neumann_regularity`: `‖I − C A‖ < 1 ⇒ (A x = 0 ⇒ x = 0)`.

`scope=partial`: инъективность, а не обратная матрица; не ρ/Перрон–Фробениус;
не интервальные матрицы, а точечные рациональные.

## 3. Checker

`neumann_regularity_facts` пересчитывает:
- `B = I − C·A`;
- `‖B‖∞` как максимум сумм модулей по строкам;
- `A·x`;
- флаги `contraction_holds`, `annihilator_is_zero`, `vector_is_zero`.

`check_neumann_regularity_proof` сверяет флаги с пересчётом и принимает
claim только при `contraction ∧ annihilator ∧ vector = 0`.

## 4. Исключения

`verified_compiled_kernel`, `IEEE_754_rounding`, `Cython_extension_conformance`,
`compiled_binary64_conformance`, `compiled_fenv_conformance`,
`verified_libm_conformance`, `spectral_radius_conformance`,
`inverse_matrix_enclosure`, `solution_set_preservation`,
`optimal_or_sharp_enclosure`.

## 5. Приёмка

- Lake build — success;
- manifest `--check` — current (176 теорем, 171 claim);
- `book_coverage --check` — 63 позиции, BCI ≈ 0.218;
- `test_neumann_regularity_core.py` — 9/9;
- manifest/trusted-base/docs-тесты — зелёные.
