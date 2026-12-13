# P3.5 — явная начальная оценка (предложение 5.8.1): AUDIT

Дата: 2026-12-13.
Предмет: `kernel.neumann_initial_estimate.v1`.

## 1. Артефакты

- `proofs/kernel/NeumannInitialEstimate.lean` (~105 строк) —
  `vecNorm_add_le`, `vecNorm_sub_le`, `neumann_initial_estimate`.
- `proofs/lakefile.toml` — root `kernel.NeumannInitialEstimate`.
- `proofs/theorem_registry.json` — запись (194 теоремы).
- `proofs/toolchain.json` — allowed claim (189).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, `book_reference = 5.8.1`.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_neumann_initial_estimate_core.py` — 12 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py`,
  `test/test_book_coverage.py` — обновлены.
- `BOOK_THEOREM_INDEX.md` — позиция §5.8.1 переведена W→M (partial).
- `BOOK_COVERAGE_PLAN.md`, `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5082 jobs)
#print axioms (2 главные цели)     : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check  : current (194 теоремы, 189 claims)
generate_proof_specs.py --check     : current
book_coverage.py --check            : consistent (65, BCI 0.3062)
test_neumann_initial_estimate_core : 12 OK
```

## 3. Границы

- Только rational точечные матрицы и чебышёвская норма.
- Доказано предложение 5.8.1; интервальное включение `Ξuni`
  (предложение 5.8.2), Krawczyk-уточнение и optimality нормы — вне claim.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
