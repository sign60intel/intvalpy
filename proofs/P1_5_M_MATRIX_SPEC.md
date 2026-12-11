# P1.5 — M-матрицы (нормализованный критерий): SPEC

Дата: 2026-12-11.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§2.8.2 «Интервальная M-матрица: критерий через граничные матрицы» (и
общая теория §2.8): Z-матрица с положительным вектором в образе имеет
неотрицательную обратную.

Машинно проверен **нормализованный случай**: Z-матрица `A` (неположительные
внедиагональные элементы) с `A·1 > 0` (положительные строковые суммы) имеет
неособенную матрицу `A` и `A⁻¹ ≥ 0`. Общий случай `∃ x > 0, A x > 0`
сводится к нормализованному диагональным масштабированием `B = diag(x)⁻¹ A diag(x)`
и документирован, но не формализован отдельно.

## 2. Claim

`kernel.m_matrix_normalized_criterion.v1` — `kernel/MMatrix.lean`,
теорема `m_matrix_normalized`.

- `inverse_nonnegative_of_right_inverse`: неотрицательная сжимающая `E` даёт
  неотрицательную обратную `(I − E)⁻¹` (принцип максимума);
- `m_matrix_normalized`: `A = D (I − E)`, `D = diag(A)`, `E ≥ 0`,
  `‖E‖∞ < 1`; обратная `A⁻¹ = (I − E)⁻¹ D⁻¹ ≥ 0`;
- использует `Inverse.neumann_inverse_bound` для существования обратной.

`scope=partial`: нормализованный случай `A·1 > 0`; общий положительный
вектор и интервальный критерий через граничные матрицы — вне claim.

## 3. Checker

`m_matrix_normalized_facts` пересчитывает:
- Z-матрица (внедиагональные `≤ 0`);
- положительные строковые суммы `A·1 > 0`;
- `A·B`, `B·A`;
- неотрицательность `B`.

`check_m_matrix_normalized_proof` сверяет флаги с пересчётом.

## 4. Исключения

`verified_compiled_kernel`, `IEEE_754_rounding`, `Cython_extension_conformance`,
`compiled_binary64_conformance`, `compiled_fenv_conformance`,
`verified_libm_conformance`, `spectral_radius_conformance`,
`general_positive_vector_criterion`, `interval_matrix_m_matrix_criterion`,
`solution_set_preservation`, `optimal_or_sharp_enclosure`.

## 5. Индекс

Позиция §2.8.2 переведена из W в M (partial). Курируемый список остаётся 64,
BCI 0.228 → 0.228 (вес 14.6/64).

## 6. Приёмка

- Lake build — success (5050 jobs, MMatrix добавлен);
- manifest `--check` — current (178 теорем, 173 claim);
- `book_coverage --check` — 64 позиции, BCI ≈ 0.228;
- `test_m_matrix_normalized_core.py` — 13/13;
- manifest/trusted-base/metadata/docs-тесты — зелёные.
