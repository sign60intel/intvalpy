# P0/Oettli converse — AUDIT

Дата: 2026-12-14.
Предмет: `solver.core.oettli_united_residual_sufficient.v1`.

## 1. Артефакты

- `proofs/kernel/OettliCore.lean` (201 строка) — `residualSign`,
  `abs_residualSign`, `residualSign_mul_self`, `row_decomposition`,
  `oettli_united_residual_sufficient`.
- `proofs/theorem_registry.json` — запись (202 теоремы).
- `proofs/toolchain.json` — allowed claim (197).
- `proofs/theorem_manifest.json` — 202 теоремы.
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_oettli_converse_core.py` — 12 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py` — обновлены.
- `doc/src/proof_specs.rst` — регенерирован.

## 2. Проверки

```text
lake build IntvalpyKernel       : success
#print axioms                  : propext, Classical.choice, Quot.sound
manage_theorem_manifest --check: current (202 теоремы)
generate_proof_specs --check   : current
book_coverage --check          : consistent (65, BCI 0.3185)
test_oettli_converse_core      : 12 OK
```

## 3. Границы

- Доказана достаточность остаточного неравенства Оеттли для объединённого
  множества решений (конструктивный свидетель).
- Допусковое/управляемое множества, LP/FE, binary64 и compiled-исполнение
  не покрыты.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4.

## 4. Вердикт

`SCOPED_PASS`; 3-OS CI по `4823f8e` зелёный: Proof job `49329458314` — success,
Tests `49329458290` — success.
