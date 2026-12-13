# P2.7 — bounds tracking для «ветвей и границ» (§6.9): AUDIT

Дата: 2026-12-13.
Предмет: `kernel.branch_and_bound_bounds.v1`.

## 1. Артефакты

- `proofs/kernel/BranchAndBoundBounds.lean` (273 строки) — `magEndpoint`,
  `abs_magEndpoint`, `abs_le_mag`, `theta_le`, `theta_attained`,
  `mul_bounds`, `boxDot`, `boxDot_member`, `boxDot_proper`,
  `lowerVertex`, `upperVertex`, `lowerVertex_attains`,
  `upperVertex_attains`, `phi_lower_bound`.
- `proofs/lakefile.toml` — root `kernel.BranchAndBoundBounds`.
- `proofs/theorem_registry.json` — запись (188 теорем).
- `proofs/toolchain.json` — allowed claim (183).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация; book reference отсутствует (§6.9 не в индексе).
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_branch_and_bound_bounds_core.py` — 13 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py` —
  обновлены.
- `BOOK_COVERAGE_PLAN.md`, `doc/src/proof_specs.rst` — обновлены.
- `BOOK_THEOREM_INDEX.md` и `BOOK_COVERAGE_MAP.md` не изменяются: §6.9
  не входит в индекс.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5072 jobs)
#print axioms (3 главные цели)     : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check  : current (188 теорем, 183 claims)
generate_proof_specs.py --check     : current
book_coverage.py --check            : consistent (65, BCI 0.2754)
test_branch_and_bound_bounds_core   : 13 OK
```

## 3. Границы

- Только rational proper интервалы; точка обязана лежать в брусе.
- Доказаны факты отслеживания аргументов и нижняя оценка при `Ψ(x) ≥ 0`;
  алгоритм таблицы 6.6, конечность за `2l` шагов, монотонность ведущих
  оценок и точность при пересечении аргументов — вне claim.
- Claim не имеет book index reference, поэтому BCI не меняется.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
