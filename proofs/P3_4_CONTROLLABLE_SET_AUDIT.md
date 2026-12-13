# P3.4 — управляемое множество решений (теорема 5.4.2): AUDIT

Дата: 2026-12-13.
Предмет: `kernel.controllable_midpoint_member.v1`.

## 1. Артефакты

- `proofs/kernel/ControllableSet.lean` (299 строк) — `mid_neg`,
  `mag_eq_abs_mid_add_rad`, `mid_zero_narrowness`,
  `mid_ne_zero_of_narrowness`, `included_neg_iff`,
  `included_of_mid_eq_of_narrowness`, `narrowness_sumIntervals_le`,
  `controllable_midpoint_member`.
- `proofs/lakefile.toml` — root `kernel.ControllableSet`.
- `proofs/theorem_registry.json` — запись (192 теоремы).
- `proofs/toolchain.json` — allowed claim (187).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, `book_reference = 5.4.2`.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_controllable_midpoint_core.py` — 12 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py`,
  `test/test_book_coverage.py` — обновлены.
- `BOOK_THEOREM_INDEX.md` — позиция §5.4.2 переведена W→M (partial).
- `BOOK_COVERAGE_PLAN.md`, `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5078 jobs)
#print axioms (2 главные цели)     : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check  : current (192 теоремы, 187 claims)
generate_proof_specs.py --check     : current
book_coverage.py --check            : consistent (65, BCI 0.3000)
test_controllable_midpoint_core     : 12 OK
```

## 3. Границы

- Только rational proper интервалы; проверяется конкретное решение
  средней системы.
- Доказана теорема 5.4.2 и предложение 5.4.1; теорема Лакеева–Носкова
  (5.4.1), NP-трудность, ортантные критерии и binary64/compiled
  исполнение — вне claim.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
