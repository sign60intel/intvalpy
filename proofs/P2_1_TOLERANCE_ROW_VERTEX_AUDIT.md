# P2.1a — row-vertex описание допускового множества (теорема 6.2.1): AUDIT

Дата: 2026-12-13.
Предмет: `kernel.tolerance_row_vertex_description.v1`.

## 1. Артефакты

- `proofs/kernel/ToleranceRowVertex.lean` (169 строк) —
  `IsVertexRow`, `lowerVertex`, `upperVertex`, `min_mul_eq`,
  `max_mul_eq`, `rowProduct_lower_eq`, `rowProduct_upper_eq`,
  `tolerance_row_vertex_iff`.
- `proofs/lakefile.toml` — root `kernel.ToleranceRowVertex`.
- `proofs/theorem_registry.json` — запись (183 теоремы).
- `proofs/toolchain.json` — allowed claim (178).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, `book_reference = 6.2.1`.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_tolerance_row_vertex_core.py` — 15 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py`,
  `test/test_book_coverage.py` — обновлены.
- `BOOK_THEOREM_INDEX.md` — позиция §6.2.1 переведена W→M (partial).
- `BOOK_COVERAGE_PLAN.md`, `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5062 jobs)
#print axioms (3 главные цели)     : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check  : current (183 теоремы, 178 claims)
generate_proof_specs.py --check     : current
book_coverage.py --check            : consistent (65, BCI 0.2569)
test_tolerance_row_vertex_core      : 15 OK
```

## 3. Границы

- Только rational proper интервалы; в Python вершинный перебор
  ограничен 12 столбцами.
- Доказано описание (6.12); вершинная форма (6.10), полиэдральность,
  ограниченность (§6.3), представление Рона (6.13) и перечисление
  решений — вне claim.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4.
- `verified`-ID не добавлен; manifest остаётся `stage6` / `scoped_only`.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
