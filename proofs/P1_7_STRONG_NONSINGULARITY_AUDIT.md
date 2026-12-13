# P1.7 — сильная неособенность (норменный достаточный критерий): AUDIT

Дата: 2026-12-13.
Предмет: `kernel.strong_nonsingularity.v1`.

## 1. Артефакты

- `proofs/kernel/StrongRegularity.lean` — `absMatrix`, `abs_matMul_le`,
  `matNorm_matMul_le`, `matMul_assoc`, `one_matMul`, `matMul_one`,
  `left_inverse_regular`, `perturbed_identity_regular`,
  `sub_one_neg_matMul`, `matMul_add_of_left_inverse`,
  `interval_strongly_nonsingular`.
- `proofs/lakefile.toml` — root `kernel.StrongRegularity`.
- `proofs/theorem_registry.json` — запись (180 теорем).
- `proofs/toolchain.json` — allowed claim (175).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, `book_reference = 2.6.1`.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_strong_nonsingularity_core.py` — 12 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py`,
  `test/test_book_coverage.py` — обновлены.
- `BOOK_THEOREM_INDEX.md` — позиция §2.6.1 переведена W→M.
- `BOOK_COVERAGE_PLAN.md`, `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5056 jobs)
manage_theorem_manifest.py --check  : current (180 theorems, 175 claims)
generate_proof_specs.py --check     : current
book_coverage.py --check            : consistent (65, BCI 0.2385)
test_strong_nonsingularity_core     : 12 OK
test_h_matrix_regular_core          : 11 OK
test_m_matrix_normalized_core       : 13 OK
test_neumann_inverse_bound_core     : 11 OK
test_neumann_regularity_core        :  9 OK
test_theorem_manifest               : 24 OK
test_trusted_base                   : 15 OK
test_claim_metadata                 : 11 OK
test_book_coverage                  : 10 OK
test_generated_proof_specs          : 160 OK
```

## 3. Границы

- Только рациональные матрицы `mid`, `inverseMid`, `radius` и одно
  рациональное возмущение `D` в сертификате.
- Достаточное условие в ∞-норме; точный критерий
  `ρ(|(mid A)⁻¹|·rad A) < 1`, его необходимость и интервальная
  конструкция `(mid A)⁻¹A` — вне claim.
- Enclosure обратной, множества решений и «сильная неособенность
  исходной интервальной матрицы» как отдельный объект — вне claim.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
