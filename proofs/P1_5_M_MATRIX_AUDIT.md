# P1.5 — M-матрицы (нормализованный критерий): AUDIT

Дата: 2026-12-11.
Предмет: `kernel.m_matrix_normalized_criterion.v1`.

## 1. Артефакты

- `proofs/kernel/MMatrix.lean` — `inverse_nonnegative_of_right_inverse`,
  `m_matrix_normalized`.
- `proofs/lakefile.toml` — root `kernel.MMatrix`.
- `proofs/theorem_registry.json` — запись (178 теорем).
- `proofs/toolchain.json` — allowed claim (173).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, `book_reference = 2.8.2`.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_m_matrix_normalized_core.py` — 13 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py`,
  `test/test_book_coverage.py` — обновлены.
- `BOOK_THEOREM_INDEX.md` — §2.8.2 переведён W→M.
- `BOOK_COVERAGE_PLAN.md`, `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5051 jobs)
manage_theorem_manifest.py --check  : current (178 theorems, 173 claims)
generate_proof_specs.py --check     : current
book_coverage.py --check            : consistent (64, BCI 0.228)
test_m_matrix_normalized_core       : 13 OK
test_neumann_inverse_bound_core     : 11 OK
test_theorem_manifest               : 24 OK
test_trusted_base                   : 15 OK (после добавления claim — 16?)
test_claim_metadata                 : 11 OK
test_book_coverage                  : 10 OK
test_generated_proof_specs          : 160 OK
```

## 3. Границы

- Только точечные рациональные Z-матрицы с `A·1 > 0`.
- Общий положительный вектор (диагональное масштабирование) документирован,
  но не машинно проверен.
- Интервальный критерий через граничные матрицы §2.8.2 — вне claim.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
