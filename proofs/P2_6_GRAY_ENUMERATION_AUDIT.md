# P2.6 — Gray-перебор (предложение 6.8.1): AUDIT

Дата: 2026-12-13.
Предмет: `kernel.gray_enumeration.v1`.

## 1. Артефакты

- `proofs/kernel/GrayEnumeration.lean` (232 строки) — `Adjacent`,
  `ChainAdjacent`, `grayList`, `chainAdjacent_append`,
  `chainAdjacent_reverse`, `chainAdjacent_map`,
  `chainAdjacent_grayList`, `nodup_grayList`, `mem_grayList`,
  `gray_enumeration`.
- `proofs/lakefile.toml` — root `kernel.GrayEnumeration`.
- `proofs/theorem_registry.json` — запись (187 теорем).
- `proofs/toolchain.json` — allowed claim (182).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, `book_reference = 6.8.1`.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_gray_enumeration_core.py` — 12 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py`,
  `test/test_book_coverage.py` — обновлены.
- `BOOK_THEOREM_INDEX.md` — позиция §6.8.1 переведена W→M (partial).
- `BOOK_COVERAGE_PLAN.md`, `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5070 jobs)
#print axioms (3 главные цели)     : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check  : current (187 теорем, 182 claims)
generate_proof_specs.py --check     : current
book_coverage.py --check            : consistent (65, BCI 0.2754)
test_gray_enumeration_core         : 12 OK
```

## 3. Границы

- Только булевы векторы; в Python размерность ограничена 12.
- Доказано предложение 6.8.1 (перестановка + смежность); рекуррентные
  суммы (6.38)–(6.39), численная реализация бруса, накопление ошибок и
  compiled исполнение — вне claim.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
