# P2.2 — критерий грубой неразрешимости (теорема 6.4.1): AUDIT

Дата: 2026-12-13.
Предмет: `kernel.tolerance_inconsistency_criterion.v1`.

## 1. Артефакты

- `proofs/kernel/ToleranceInconsistency.lean` (554 строки) —
  `width`, `narrowness`, `narrowness_eq_one_sub`,
  `narrowness_add_le_max`, `narrowness_inclusion`,
  `narrowness_mul_pointInterval`, `sumIntervals`,
  `narrowness_sumIntervals_lt`, `tolerance_inconsistent_of_narrowness`.
- `proofs/lakefile.toml` — root `kernel.ToleranceInconsistency`.
- `proofs/theorem_registry.json` — запись (182 теоремы).
- `proofs/toolchain.json` — allowed claim (177).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, `book_reference = 6.4.1`.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_tolerance_inconsistency_core.py` — 18 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py`,
  `test/test_book_coverage.py` — обновлены.
- `BOOK_THEOREM_INDEX.md` — позиция §6.4.1 переведена W→M (partial).
- `BOOK_COVERAGE_PLAN.md`, `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5060 jobs)
#print axioms (5 главных целей)     : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check  : current (182 theorems, 177 claims)
generate_proof_specs.py --check     : current
book_coverage.py --check            : consistent (65, BCI 0.2508)
test_tolerance_inconsistency_core   : 18 OK
```

## 3. Границы

- Только rational proper интервалы; `n` столбцов в Lean-типе
  произвольно, точная перепроверка пустоты в Python — один столбец.
- Доказана достаточность условия 6.4.1 и свойства `χ` (1.42), (1.43),
  (1.46); обратное направление, `D(A, b)`, `T(A, b)`, коррекция,
  многомерная перепроверка пустоты и floating-point оценка — вне claim.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4.
- `verified`-ID не добавлен; manifest остаётся `stage6` / `scoped_only`.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
