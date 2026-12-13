# P3.1 — AE-характеризация (теорема 5.2.2): AUDIT

Дата: 2026-12-13.
Предмет: `kernel.ae_characterization.v1`.

## 1. Артефакты

- `proofs/kernel/AeCharacterization.lean` (400 строк) — `rowSum`,
  `rowSum_lower_eq`, `rowSum_upper_eq`, `linear_sum_bounds_holds`,
  `convex_member`, `rowSum_mem_iff`, `MatrixMember`, `VectorMember`,
  `rowSum_bounds_of`, `rowSum_proper`, `ae_row_characterization`,
  `ae_characterization`.
- `proofs/lakefile.toml` — root `kernel.AeCharacterization`.
- `proofs/theorem_registry.json` — запись (189 теорем).
- `proofs/toolchain.json` — allowed claim (184).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, `book_reference = 5.2.2`.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_ae_characterization_core.py` — 12 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py`,
  `test/test_book_coverage.py` — обновлены.
- `BOOK_THEOREM_INDEX.md` — позиция §5.2.2 переведена W→M (partial).
- `BOOK_COVERAGE_PLAN.md`, `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5074 jobs)
#print axioms (3 главные цели)     : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check  : current (189 теорем, 184 claims)
generate_proof_specs.py --check     : current
book_coverage.py --check            : consistent (65, BCI 0.2815)
test_ae_characterization_core      : 12 OK
```

## 3. Границы

- Только rational proper интервалы и точечный `x`; вещественные данные не
  покрыты.
- Доказана теорема 5.2.2 (5.15) с точным диапазоном интервального
  произведения; 5.2.3–5.2.5, управляемые множества, сложность
  AE-множеств и binary64/compiled исполнение — вне claim.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
