# P8.1a — формулы Лакеева для умножения в KR (предложение 1.7.1): AUDIT

Дата: 2026-12-13.
Предмет: `kernel.lakaev_multiplication.v1`.

## 1. Артефакты

- `proofs/kernel/LakaevProduct.lean` (313 строк) —
  `interval_posPart_eq`, `interval_negPart_eq`, `posPart_mul_negPart`,
  `posPart_mul_negPart_of_le`, `negPart_mul_posPart_of_le`,
  `max_eq_add_of_mul_eq_zero`, `lakaevMul`, `lakaevMulOneProper`,
  `lakaevMulMixed`, `krMul_eq_lakaev`, `krMul_eq_lakaev_of_proper`,
  `krMul_eq_lakaev_of_mixed`, `lakaev_multiplication`.
- `proofs/lakefile.toml` — root `kernel.LakaevProduct`.
- `proofs/theorem_registry.json` — запись (195 теорем).
- `proofs/toolchain.json` — allowed claim (190).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, `book_reference = 1.7.1`.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_lakaev_multiplication_core.py` — 12 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py`,
  `test/test_book_coverage.py` — обновлены.
- `BOOK_THEOREM_INDEX.md` — позиция §1.7.1 переведена W→M (partial).
- `BOOK_COVERAGE_PLAN.md`, `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5084 jobs)
#print axioms (3 главные цели)     : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check : current (195 теорем, 190 claims)
generate_proof_specs.py --check    : current
book_coverage.py --check           : consistent (65, BCI 0.3123)
test_lakaev_multiplication_core    : 12 OK
```

## 3. Границы

- Доказаны только формулы умножения: общая формула Лакеева, (1.70) при
  одном правильном множителе и (1.71) при ровно одном правильном
  (другой неправильный).
- Формулы деления KR, binary64-арифметика и compiled-исполнение
  не покрыты.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
