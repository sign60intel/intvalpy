# P2.3 — распознающий функционал `Tol` (теорема 6.5.1): AUDIT

Дата: 2026-12-13.
Предмет: `kernel.tolerance_recognizing_functional.v1`.

## 1. Артефакты

- `proofs/kernel/ToleranceFunctional.lean` — `pointInterval`, `mid`,
  `rad`, `rowProduct`, `toleranceMember`, `tolRow`, `tolRowPoint`,
  `tolValue`, `included_iff_abs_mid_add_rad`, `tolRow_eq_tolRowPoint`,
  `tolerance_membership_iff_nonnegative`,
  `tolerance_membership_iff_value_nonnegative`,
  `tolRowPoint_concave`, `tolerance_functional_concave`.
- `proofs/lakefile.toml` — root `kernel.ToleranceFunctional`.
- `proofs/theorem_registry.json` — запись (181 теорема).
- `proofs/toolchain.json` — allowed claim (176).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, `book_reference = 6.5.1`.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_tolerance_recognizing_functional_core.py` — 13 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py`,
  `test/test_book_coverage.py` — обновлены.
- `BOOK_THEOREM_INDEX.md` — позиция §6.5.1 переведена W→M (partial).
- `BOOK_COVERAGE_PLAN.md`, `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5058 jobs)
#print axioms (3 главные цели)      : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check  : current (181 theorem, 176 claims)
generate_proof_specs.py --check     : current
book_coverage.py --check            : consistent (65, BCI 0.2446)
test_tolerance_recognizing_functional_core : 13 OK
test_theorem_manifest               : OK
test_trusted_base                   : OK
test_claim_metadata                 : OK
test_book_coverage                  : OK
```

## 3. Границы

- Только rational `A`, `b`, `x`; proper интервалы; `m+1` строк и `n`
  столбцов в Lean-типе.
- Доказаны membership-характеризация 6.5.1 и вогнутость 6.5.1;
  непрерывность/липшицевость, полиэдральность 6.5.2, максимум 6.5.3,
  interior 6.5.4–6.5.5, перечисление решений — вне claim.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4.
- `verified`-ID не добавлен; manifest остаётся `stage6` / `scoped_only`.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
