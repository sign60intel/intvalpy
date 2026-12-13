# P3.2c — характеристическая матрица Каухера (теорема 5.2.3): AUDIT

Дата: 2026-12-13.
Предмет: `kernel.ae_kaucher_characteristic.v1`.

## 1. Артефакты

- `proofs/kernel/AeKaucher.lean` (214 строк) — `kaucherRowSum`,
  `characteristicRow`, `characteristicRhs`, `rowSum_endpoint_lower`,
  `rowSum_endpoint_upper`, `kaucher_term`, `kaucher_lower_eq`,
  `kaucher_upper_eq`, `characteristic_rhs_lower`,
  `characteristic_rhs_upper`, `ae_characterization_kaucher`.
- `proofs/lakefile.toml` — root `kernel.AeKaucher`.
- `proofs/theorem_registry.json` — запись (193 теоремы).
- `proofs/toolchain.json` — allowed claim (188).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация; book reference отсутствует (§5.2.3 не в индексе).
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_ae_kaucher_core.py` — 12 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py` —
  обновлены.
- `BOOK_COVERAGE_PLAN.md`, `doc/src/proof_specs.rst` — обновлены.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5080 jobs)
#print axioms (3 главные цели)     : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check  : current (193 теоремы, 188 claims)
generate_proof_specs.py --check     : current
book_coverage.py --check            : consistent (65, BCI 0.3000)
test_ae_kaucher_core              : 12 OK
```

## 3. Границы

- Только rational proper интервалы; произведение Каухера в концевой форме
  для точечного `x`.
- Доказана теорема 5.2.3; система (5.22), вершины 5.2.5 и
  compiled/binary64 исполнение — вне claim.
- Claim не имеет book index reference, BCI не меняется.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
