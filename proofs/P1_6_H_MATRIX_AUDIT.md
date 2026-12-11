# P1.6 — H-матрицы (точечный компарант): AUDIT

Дата: 2026-12-11.
Предмет: `kernel.h_matrix_regular.v1`.

## 1. Артефакты

- `proofs/kernel/HMatrix.lean` — `comparisonMatrix`, `comparisonMatrix_z`,
  `abs_row_bound`, `comparison_matVec_abs_nonpos`, `h_matrix_regular`.
- `proofs/lakefile.toml` — root `kernel.HMatrix`.
- `proofs/theorem_registry.json` — запись (179 теорем).
- `proofs/toolchain.json` — allowed claim (174).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, `book_reference = 2.9`.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_h_matrix_regular_core.py` — 11 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py`,
  `test/test_book_coverage.py` — обновлены.
- `BOOK_THEOREM_INDEX.md` — добавлена позиция §2.9 (W→M).
- `BOOK_COVERAGE_PLAN.md`, `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5054 jobs)
manage_theorem_manifest.py --check  : current (179 theorems, 174 claims)
generate_proof_specs.py --check     : current
book_coverage.py --check            : consistent (65, BCI 0.2323)
test_h_matrix_regular_core          : 11 OK
test_m_matrix_normalized_core       : 13 OK
test_neumann_inverse_bound_core     : 11 OK
test_neumann_regularity_core        :  9 OK
test_theorem_manifest               : 24 OK
test_trusted_base                   : 15 OK
test_claim_metadata                 : 11 OK
test_book_coverage                  : 10 OK
test_generated_proof_specs          : 160 OK
```

## 3. Границы

- Только точечная рациональная матрица `A` с компарантом `⟨A⟩·1 > 0`.
- Интервальная H-матрица, оценка `|A⁻¹| ≤ ⟨A⟩⁻¹` и ρ-критерий
  (теорема 2.9.2) — вне claim.
- Нормализованный критерий компаранта (`⟨A⟩·1 > 0`); общий положительный
  вектор `⟨A⟩v > 0` документирован, но не машинно проверен.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
