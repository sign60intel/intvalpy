# S6 — упаковка 11.4.2 и снятие самопредположения: AUDIT

Дата: 2026-12-14.
Предмет: `formal_ae.inner_maximality.v1`.

## 1. Артефакты

- `proofs/kernel/FormalAEMaximality.lean` (2391 строка) —
  `maximal_iff_criterion` и вспомогательные леммы S4/S5.
- `proofs/lakefile.toml` — root `kernel.FormalAEMaximality`.
- `proofs/theorem_registry.json` — запись (201 теорема).
- `proofs/toolchain.json` — allowed claim (196).
- `proofs/theorem_manifest.json` — 201 теорема.
- `intvalpy/kernel/proof_carrying.py`:
  - удаление из `_CONTRACT_CLAIMS`;
  - удаление гипотезы `theorem_11_4_2_column_conditions_imply_maximality`
    из контракта #8.
- `BOOK_THEOREM_INDEX.md` — позиции 10.2.1 и 11.4.2 переведены `C → M`
  (scope `partial`).
- `BOOK_COVERAGE_MAP.md`, `doc/src/proof_specs.rst` — регенерированы.
- `test/test_book_coverage.py`, `test/test_theorem_manifest.py`,
  `test/test_formal_ae_theorem_contracts.py` — обновлены.
- `11_4_2_PLAN.md` — статус S6.

## 2. Проверки

```text
lake build IntvalpyKernel        : success (5096 jobs)
#print axioms maximal_iff_criterion : propext, Classical.choice, Quot.sound
manage_theorem_manifest --check : current (201 теорема)
generate_proof_specs --check    : current
book_coverage --check           : consistent (65, BCI 0.3185)
full suite                      : 5472 passed, 9 skipped
```

## 3. Границы

- Доказана теорема 11.4.2 в семантике характеристического включения,
  позиции индекса переведены в `M` без изменения scope и BCI.
- Гипотеза 11.4.2 снята с контракта #8; гипотеза характеризации 5.2.2
  осталась.
- Рантайм не проверяет Lean-доказательство; связь через trusted-base
  claim и manifest.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS`; 3-OS CI по `ad5d318` зелёный: Proof job `49297442011` — success,
Tests `49297441969` — success. S6 закрыт в scoped смысле.
