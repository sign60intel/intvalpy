# P3.2b — пересечение AE-множества с ортантом (теорема 5.2.5, выпуклость): AUDIT

Дата: 2026-12-13.
Предмет: `kernel.ae_orthant_convexity.v1`.

## 1. Артефакты

- `proofs/kernel/AeOrthant.lean` (217 строк) — `Orthant`, `combination`,
  `orthant_combination`, `min_mul_orthant_nonneg`,
  `min_mul_orthant_nonpos`, `max_mul_orthant_nonneg`,
  `max_mul_orthant_nonpos`, `rowSum_lower_on_orthant`,
  `rowSum_upper_on_orthant`, `rowSum_combination_lower`,
  `rowSum_combination_upper`, `ae_orthant_convex`.
- `proofs/lakefile.toml` — root `kernel.AeOrthant`.
- `proofs/theorem_registry.json` — запись (191 теорема).
- `proofs/toolchain.json` — allowed claim (186).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, `book_reference = 5.2.5`.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_ae_orthant_core.py` — 12 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py`,
  `test/test_book_coverage.py` — обновлены.
- `BOOK_THEOREM_INDEX.md` — позиция §5.2.5 переведена W→M (partial).
- `BOOK_COVERAGE_PLAN.md`, `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5076 jobs)
#print axioms (3 главные цели)     : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check  : current (191 теорема, 186 claims)
generate_proof_specs.py --check     : current
book_coverage.py --check            : consistent (65, BCI 0.2938)
test_ae_orthant_core               : 12 OK
```

## 3. Границы

- Только rational proper интервалы и знаковый вектор; `t ∈ [0, 1]`.
- Доказана выпуклость пересечения с ортантом; вершинная характеризация
  5.2.5, полиэдральные алгоритмы, перечисление AE-множеств и
  binary64/compiled исполнение — вне claim.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
