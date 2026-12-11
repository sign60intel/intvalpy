# P1.4 — оценка обратной матрицы: AUDIT

Дата: 2026-12-11.
Предмет: `kernel.neumann_inverse_bound.v1`.

## 1. Артефакты

- `proofs/kernel/NeumannInverse.lean` — `toLin`, `sub_one_matVec`,
  `injective_sub_one`, `rowSum_one`, `matNorm_nonneg`,
  `rowSum_matMul_le`, `matMul_sub_one`, `matVec_one`, `matVec_matMul`,
  `pi_single_eq_one`, `neumann_inverse_bound`.
- `proofs/kernel/KernelMathlib.lean` — добавлен
  `Mathlib.LinearAlgebra.FiniteDimensional.Basic` (injective ↔ surjective).
- `proofs/lakefile.toml` — root `kernel.NeumannInverse`.
- `proofs/theorem_registry.json` — запись (177 теорем).
- `proofs/toolchain.json` — allowed claim (172).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, `book_reference = 2.7`.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_neumann_inverse_bound_core.py` — 11 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py`,
  `test/test_book_coverage.py` — реестр и индекс.
- `BOOK_THEOREM_INDEX.md` — 64 позиции, BCI 0.222; добавлена §2.7.
- `BOOK_COVERAGE_PLAN.md`, `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5050 jobs)
manage_theorem_manifest.py --check  : current (177 theorems, 172 claims)
generate_proof_specs.py --check     : current
book_coverage.py --check            : consistent (64, BCI 0.222)
test_neumann_inverse_bound_core     : 11 OK
test_neumann_regularity_core        : 9 OK
test_theorem_manifest               : 24 OK
test_trusted_base                   : 15 OK
test_claim_metadata                 : 11 OK
test_book_coverage                  : 10 OK
test_generated_proof_specs          : 160 OK
```

## 3. Границы

- Только точечные рациональные матрицы; интервальные матрицы §2.7 не
  формализованы.
- Обратная строится из конечномерной сюръективности, а не как сумма
  бесконечного Neumann-ряда; оценка нормы — стандартная `B = I + E B`.
- Не доказаны Schultz enclosure, спектральный радиус, Collatz–Wielandt,
  сохранение множества решений.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4.
- Добавление `FiniteDimensional.Basic` расширяет Mathlib-замыкание
  (~110 модулей). Windows-кэш должен подтвердить доступность на CI; это
  infra-риск, а не математическая гипотеза.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
