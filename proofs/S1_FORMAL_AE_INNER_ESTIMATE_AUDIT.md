# S1 — теорема 11.2.2 (формальное решение ⇒ внутренняя оценка): AUDIT

Дата: 2026-12-14.
Предмет: `kernel.formal_ae_inner_estimate.v1`.

## 1. Артефакты

- `proofs/kernel/FormalAEInnerEstimate.lean` (235 строк) —
  `negPart_eq_max_neg`, `posPart_nonneg`, `negPart_nonneg`,
  `posPart_mono`, `negPart_anti`, `krMul_dual`, `krMul_lower_mono`,
  `included_krMul_of_right`, `Included_trans`, `krMul_lower_mono_left`,
  `included_krMul_of_left`, `included_krMul_both`, `PointVector`,
  `pointInterval_proper`, `included_pointInterval`,
  `formal_solution_inner_estimate`.
- `proofs/lakefile.toml` — root `kernel.FormalAEInnerEstimate`.
- `proofs/theorem_registry.json` — запись (199 теорем).
- `proofs/toolchain.json` — allowed claim (194).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация; `_BOOK_REFERENCES` без записи.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_formal_ae_inner_estimate_core.py` — 12 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py` — обновлены.
- `11_4_2_PLAN.md` — статус S1; `doc/src/proof_specs.rst` — регенерирован.
- `BOOK_THEOREM_INDEX.md`, `BOOK_COVERAGE_MAP.md`, BCI — **без изменений**.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5092 jobs)
#print axioms (главные цели)       : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check : current (199 теорем, 194 Lean claims)
generate_proof_specs.py --check    : current
book_coverage.py --check           : consistent (65, BCI 0.3185)
test_formal_ae_inner_estimate_core: 12 OK
```

## 3. Границы

- Доказана импликация 11.2.2 в форме поконцевого включения
  характеристической строки для каждой точки интервального решения,
  плюс общая монотонность `krMul` по правому аргументу и дуальность
  умножения.
- Максимальность, критерий 11.4.2, кванторная семантика, binary64 и
  compiled-исполнение не покрыты.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS`; 3-OS CI по `1bd8de1` зелёный: Proof job `49190614308` — success,
Tests `49190614231` — success. Расширение S2 (`6cf9dcb`) также зелёное:
Proof job `49192627416` — success, Tests `49192627495` — success.

## 5. Дополнение (2026-12-15)

Добавлен семантический мост 5.2.3/11.2.2 для правильных исходных данных:
`formal_solution_ae_inclusion` и `formal_solution_ae_predicate`. Гипотеза
`kaucher_arithmetic_is_sound_for_the_declared_quantifiers` снята с
`solver.theorem.formal_ae_inner.v1` (контракт переведён из applicability в
contract), Python-контракт расширен пересчётом разбиения и AE-включения,
позиция индекса 11.2.2 переведена на `kernel.formal_ae_inner_estimate.v1`
(C→M, BCI без изменений). Registry: 202 теоремы.
