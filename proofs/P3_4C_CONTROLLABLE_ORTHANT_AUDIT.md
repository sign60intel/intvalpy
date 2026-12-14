# P3.4c — критерий пустоты по ортантам (теорема 5.4.3): AUDIT

Дата: 2026-12-14.
Предмет: `kernel.controllable_orthant_empty.v1`.

## 1. Артефакты

- `proofs/kernel/ControllableOrthant.lean` (386 строк) —
  `narrowness_nonpos_of_zero_mem`,
  `narrowness_le_of_included_of_chi_nonneg` (1.46),
  `mag_eq_upper_of_nonnegative`, `mag_add_of_nonnegative`,
  `mag_sumIntervals_of_nonnegative`, `narrowness_add_gt_of_nonnegative`,
  `narrowness_sumIntervals_gt_of_nonnegative` (1.45),
  `controllable_orthant_empty`, `proper_neg`, `included_neg`,
  `neg_ne_zero`, `irMul_neg_pointInterval`, `rowSum_neg`,
  `controllable_orthant_empty_of_nonpositive`.
- `proofs/lakefile.toml` — root `kernel.ControllableOrthant`.
- `proofs/theorem_registry.json` — запись (197 теорем).
- `proofs/toolchain.json` — allowed claim (192).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация; `_BOOK_REFERENCES` без записи (§5.4.3 вне индекса).
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_controllable_orthant_core.py` — 12 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py` — обновлены.
- `BOOK_COVERAGE_PLAN.md` — статус P3.4c; `doc/src/proof_specs.rst` —
  регенерирован.
- `BOOK_THEOREM_INDEX.md`, `BOOK_COVERAGE_MAP.md`, BCI — **без изменений**
  (5.4.3 не входит в индекс).

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5088 jobs)
#print axioms (главные цели)       : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check : current (197 теорем, 192 claims)
generate_proof_specs.py --check    : current
book_coverage.py --check           : consistent (65, BCI 0.3185)
test_controllable_orthant_core    : 12 OK
```

## 3. Границы

- Доказано однострочное ядро теоремы 5.4.3 для обоих ортантов
  (произведения ≥ 0 или ≤ 0), включая (1.45) для неотрицательных семейств
  и (1.46).
- NP-трудность, полная матричная формулировка, перебор ортантов,
  binary64 и compiled-исполнение не покрыты.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS`; 3-OS CI по `19a0a4d` зелёный: Proof job `49180714422` — success,
Tests `49180714417` — success. P3.4c закрыт в scoped смысле.
