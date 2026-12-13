# P3.4b — теорема Лакеева–Носкова (представление (5.31)): AUDIT

Дата: 2026-12-13.
Предмет: `kernel.lakeev_noskov_decomposition.v1`.

## 1. Артефакты

- `proofs/kernel/LakeevNoskov.lean` (216 строк) —
  `positivePart`, `negativePart`, `positivePart_nonneg`,
  `negativePart_nonneg`, `sub_positivePart_negativePart`,
  `positivePart_mul_negativePart`, `sum_positivePart_mul_negativePart`,
  `rowSum_lower_pos_neg`, `rowSum_upper_pos_neg`, `decomposition_unique`,
  `lakeev_noskov_decomposition`.
- `proofs/lakefile.toml` — root `kernel.LakeevNoskov`.
- `proofs/theorem_registry.json` — запись (196 теорем).
- `proofs/toolchain.json` — allowed claim (191).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, `book_reference = 5.4.1`.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_lakeev_noskov_core.py` — 11 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py`,
  `test/test_book_coverage.py` — обновлены.
- `BOOK_THEOREM_INDEX.md` — позиция §5.4.1 переведена W→M (partial).
- `BOOK_COVERAGE_PLAN.md`, `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5086 jobs)
#print axioms (2 главные цели)     : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check : current (196 теорем, 191 claim)
generate_proof_specs.py --check    : current
book_coverage.py --check           : consistent (65, BCI 0.3185)
test_lakeev_noskov_core           : 11 OK
```

## 3. Границы

- Доказана именно теорема 5.4.1: эквивалентность `b ⊆ A·x` и
  существования `x′, x′′ ≥ 0` с `x = x′ − x′′`, `(x′)ᵀx′′ = 0` и (5.31),
  плюс единственность разложения.
- Критерии пустоты, NP-трудность, теорема 5.4.3 (ортанты), binary64 и
  compiled-исполнение не покрыты.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
