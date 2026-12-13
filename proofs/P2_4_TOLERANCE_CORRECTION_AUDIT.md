# P2.4 — коррекция правой части и предложение 6.6.1: AUDIT

Дата: 2026-12-13.
Предмет: `kernel.tolerance_correction_core.v1`.

## 1. Артефакты

- `proofs/kernel/ToleranceCorrection.lean` (169 строк) — `balanced`,
  `innerSub`, `mid_balanced`, `rad_balanced`, `mid_rhs_widen`,
  `rad_rhs_widen`, `inner_sub_balanced_mag`, `tolRowPoint_rhs_widen`,
  `inf'_add_const`, `tolValue_rhs_widen`, `tolerance_member_widened`,
  `maximizer_widen`.
- `proofs/lakefile.toml` — root `kernel.ToleranceCorrection`.
- `proofs/theorem_registry.json` — запись (185 теорем).
- `proofs/toolchain.json` — allowed claim (180).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация; book reference отсутствует (§6.6 не в индексе).
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_tolerance_correction_core.py` — 14 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py` —
  обновлены.
- `BOOK_COVERAGE_PLAN.md`, `doc/src/proof_specs.rst` — обновлены.
- `BOOK_THEOREM_INDEX.md` и `BOOK_COVERAGE_MAP.md` не изменяются: §6.6
  не входит в индекс.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5066 jobs)
#print axioms (4 главные цели)     : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check  : current (185 теорем, 180 claims)
generate_proof_specs.py --check     : current
book_coverage.py --check            : consistent (65, BCI 0.2631)
test_tolerance_correction_core      : 14 OK
```

## 3. Границы

- Только rational proper интервалы; `K ≥ 0` фиксирован.
- Максимум `T(A, b)`, общий масштабирующий вектор `v`, ЛП для `e_ij`
  и compiled/binary64 исполнение — вне claim.
- Claim не имеет book index reference, поэтому BCI не меняется.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
