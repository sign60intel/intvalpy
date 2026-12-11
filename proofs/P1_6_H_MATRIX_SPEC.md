# P1.6 — H-матрицы (точечный компарант): SPEC

Дата: 2026-12-11.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

§2.9 «Интервальные H-матрицы». Компарант матрицы `A` (определение 2.9.1)
— это матрица `⟨A⟩` с `⟨A⟩_ij = |a_ij|` при `i = j` и `⟨A⟩_ij = -|a_ij|`
при `i ≠ j`. Точечная матрица `A` называется H-матрицей (определение 2.9.2),
если её компарант `⟨A⟩` является M-матрицей. Теорема 2.9.1 утверждает, что
интервальная H-матрица неособенна и `|A⁻¹| ≤ ⟨A⟩⁻¹`.

Машинно проверен **точечный рациональный случай** теоремы 2.9.1 без оценки
нормы обратной: если компарант `⟨A⟩` имеет положительные строковые суммы
`⟨A⟩·1 > 0` (нормализованный критерий M-матрицы из P1.5), то `A`
неособенна и имеет двустороннюю рациональную обратную.

## 2. Claim

`kernel.h_matrix_regular.v1` — `kernel/HMatrix.lean`, теорема
`h_matrix_regular`.

- `comparisonMatrix`: компарант `⟨A⟩`;
- `comparisonMatrix_z`: компарант — Z-матрица;
- `abs_row_bound`: если `A x = 0`, то
  `|a_ii| |x_i| ≤ Σ_{j≠i} |a_ij| |x_j|` (покоординатно);
- `comparison_matVec_abs_nonpos`: если `A x = 0`, то `⟨A⟩ |x| ≤ 0`;
- `h_matrix_regular`: `⟨A⟩·1 > 0` ⇒ `∃ B, A B = B A = I`.

Доказательство: `⟨A⟩` — нормированная M-матрица, поэтому по P1.5
`⟨A⟩⁻¹ ≥ 0`; из `A x = 0` следует `⟨A⟩|x| ≤ 0`, значит
`|x| = ⟨A⟩⁻¹⟨A⟩|x| ≤ 0`, то есть `x = 0`. Инъективность плюс
конечномерность дают существование обратной (как в P1.3/P1.4).

`scope=partial`: точечный случай; интервальная H-матрица, оценка
`|A⁻¹| ≤ ⟨A⟩⁻¹`, общий положительный вектор и ρ-критерий — вне claim.

## 3. Checker

`h_matrix_regular_facts` пересчитывает:
- компарант `⟨A⟩` (диагональ `|a_ii|`, внедиагональ `-|a_ij|`);
- Z-матричность компаранта;
- положительные строковые суммы `⟨A⟩·1 > 0`;
- `A·B` и `B·A`.

`check_h_matrix_regular_proof` сверяет флаги с пересчётом.

## 4. Исключения

`verified_compiled_kernel`, `IEEE_754_rounding`, `Cython_extension_conformance`,
`compiled_binary64_conformance`, `compiled_fenv_conformance`,
`verified_libm_conformance`, `spectral_radius_conformance`,
`general_positive_vector_comparant_criterion`, `interval_h_matrix_regularity`,
`inverse_norm_bound_by_comparant`, `solution_set_preservation`,
`optimal_or_sharp_enclosure`.

## 5. Индекс

Добавлена позиция §2.9 «Интервальные H-матрицы» (cursor: 64 → 65),
статус M (partial). BCI 0.228 → 0.232 (15.1/65).

## 6. Приёмка

- Lake build — success (5054 jobs, HMatrix добавлен);
- manifest `--check` — current (179 теорем, 174 claim);
- `book_coverage --check` — 65 позиций, BCI ≈ 0.232;
- `test_h_matrix_regular_core.py` — 11/11;
- manifest/trusted-base/metadata/docs-тесты — зелёные.
