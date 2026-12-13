# P2.5 — формула размеров бруса решения (теорема 6.7.1): AUDIT

Дата: 2026-12-13.
Предмет: `kernel.tolerance_box_radius.v1`.

## 1. Артефакты

- `proofs/kernel/ToleranceBoxRadius.lean` (210 строк) — `maskVertex`,
  `isVertexRow_maskVertex`, `exists_mask_eq_of_isVertexRow`, `vertexTerm`,
  `boxRadius`, `abs_sum_mul_sub_le`, `le_add_abs_sub`, `sub_abs_sub_le`,
  `tolerance_member_box_vertex_radius`.
- `proofs/lakefile.toml` — root `kernel.ToleranceBoxRadius`.
- `proofs/theorem_registry.json` — запись (186 теорем).
- `proofs/toolchain.json` — allowed claim (181).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, `book_reference = 6.7.1`.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_tolerance_box_radius_core.py` — 14 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py`,
  `test/test_book_coverage.py` — обновлены.
- `BOOK_THEOREM_INDEX.md` — позиция §6.7.1 переведена W→M (partial).
- `BOOK_COVERAGE_PLAN.md`, `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5068 jobs)
#print axioms (3 главные цели)     : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check  : current (186 теорем, 181 claim)
generate_proof_specs.py --check     : current
book_coverage.py --check            : consistent (65, BCI 0.2692)
test_tolerance_box_radius_core      : 14 OK
```

## 3. Границы

- Только rational proper интервалы; угловая проверка в Python ограничена
  10 столбцами.
- Доказана теорема 6.7.1 в row-vertex форме; весовой вектор,
  методы Ноймайера/Шайдурова, оптимальный центр и численная оптимизация
  радиуса — вне claim.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
