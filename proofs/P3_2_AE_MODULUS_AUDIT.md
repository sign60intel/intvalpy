# P3.2 — модульная характеризация Рона (теорема 5.2.4): AUDIT

Дата: 2026-12-13.
Предмет: `kernel.ae_modulus_characterization.v1`.

## 1. Артефакты

- `proofs/kernel/AeModulus.lean` (120 строк) — `mid_neg`, `rad_neg`,
  `mid_sub`, `rad_sub`, `row_modulus_iff`, `ae_modulus_characterization`.
- `proofs/lakefile.toml` — root `kernel.AeModulus`.
- `proofs/theorem_registry.json` — запись (190 теорем).
- `proofs/toolchain.json` — allowed claim (185).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, `book_reference = 5.2.4`.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_ae_modulus_core.py` — 11 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py`,
  `test/test_book_coverage.py` — обновлены.
- `BOOK_THEOREM_INDEX.md` — позиция §5.2.4 переведена W→M (partial).
- `BOOK_COVERAGE_PLAN.md`, `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5076 jobs)
#print axioms (2 главные цели)     : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check  : current (190 теорем, 185 claims)
generate_proof_specs.py --check     : current
book_coverage.py --check            : consistent (65, BCI 0.2877)
test_ae_modulus_core               : 11 OK
```

## 3. Границы

- Только rational proper интервалы; модульное условие и включение
  пересчитываются точно.
- Доказана теорема 5.2.4; 5.2.3, 5.2.5, управляемые множества,
  сложность AE-множеств и binary64/compiled исполнение — вне claim.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
