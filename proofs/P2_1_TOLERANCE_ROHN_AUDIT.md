# P2.1b — представление Рона (теорема 6.2.2): AUDIT

Дата: 2026-12-13.
Предмет: `kernel.tolerance_rohn_representation.v1`.

## 1. Артефакты

- `proofs/kernel/ToleranceRohn.lean` (253 строки) — `rohnProduct`,
  `posPart_sub_eq_min`, `negPart_sub_eq_min`, `abs_sub_eq`,
  `rowProduct_lower_as_sum`, `rowProduct_upper_as_sum`,
  `tolerance_rohn_iff`.
- `proofs/lakefile.toml` — root `kernel.ToleranceRohn`.
- `proofs/theorem_registry.json` — запись (184 теоремы).
- `proofs/toolchain.json` — allowed claim (179).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, `book_reference = 6.2.2`.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_tolerance_rohn_core.py` — 14 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py`,
  `test/test_book_coverage.py` — обновлены.
- `BOOK_THEOREM_INDEX.md` — позиция §6.2.2 переведена W→M (partial).
- `BOOK_COVERAGE_PLAN.md`, `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5064 jobs)
#print axioms (3 главные цели)     : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check  : current (184 теоремы, 179 claims)
generate_proof_specs.py --check     : current
book_coverage.py --check            : consistent (65, BCI 0.2631)
test_tolerance_rohn_core            : 14 OK
```

## 3. Границы

- Только rational proper интервалы; пересчёт использует каноническое
  разложение `x⁺`, `x⁻`.
- Доказана эквивалентность (6.13); полиэдральность, ограниченность,
  перечисление решений и LP-алгоритмы — вне claim.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4.
- `verified`-ID не добавлен; manifest остаётся `stage6` / `scoped_only`.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
