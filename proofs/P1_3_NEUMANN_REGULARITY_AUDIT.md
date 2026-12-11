# P1.3 — критерий Неймана: AUDIT

Дата: 2026-12-11.
Предмет: `kernel.neumann_regularity.v1`.

## 1. Артефакты

- `proofs/kernel/NeumannRegularity.lean` — `matVec`, `matMul`, `one`, `sub`,
  `vecNorm`, `rowSum`, `matNorm`, `abs_matVec_le`, `vecNorm_matVec_le`,
  `fixed_point_zero`, `sub_one_mulVec_eq_self`, `neumann_regularity`.
- `proofs/lakefile.toml` — root `kernel.NeumannRegularity`.
- `proofs/theorem_registry.json` — запись (176 теорем).
- `proofs/toolchain.json` — allowed claim (171).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, `book_reference = 2.5`.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_neumann_regularity_core.py` — 9 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py` — реестр.
- `BOOK_THEOREM_INDEX.md` — 63 позиции, BCI 0.218.
- `BOOK_COVERAGE_MAP.md`, `doc/src/proof_specs.rst` — регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (4940 jobs)
manage_theorem_manifest.py --check  : current (176 theorems, 171 claims)
generate_proof_specs.py --check     : current
book_coverage.py --check            : consistent (63, BCI 0.218)
test_neumann_regularity_core        : 9 OK
test_theorem_manifest               : 24 OK
test_trusted_base                   : 15 OK
test_claim_metadata                 : 11 OK
test_book_coverage                  : 10 OK
test_generated_proof_specs          : 160 OK
```

## 3. Границы

- Только точечные рациональные матрицы; интервальные матрицы §2.5 не
  формализованы.
- Доказана инъективность (регулярность), не существование/оценка обратной.
- row-sum норма — достаточное условие; ρ-критерий и Collatz–Wielandt не
  доказываются.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4.

## 4. Вердикт

`SCOPED_PASS`.
