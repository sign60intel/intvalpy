# P1/глава 12 — теорема 12.2.2: AUDIT

Дата: 2026-12-15.
Предмет: `kernel.absolute_regularity.v1`.

## 1. Артефакты

- `proofs/kernel/AbsoluteRegularityCore.lean` (486 строк) —
  `krMul_left_point_lower/upper`, `posPart_sub_negPart`,
  `posPart_add_negPart`, `pointProduct_eq_zero_iff`,
  `endpointMap_injective_iff`, `signBlockMap_injective_iff`,
  `absolute_regularity_equiv`.
- `proofs/lakefile.toml` — корень `kernel.AbsoluteRegularityCore`.
- `proofs/theorem_registry.json`, `proofs/theorem_manifest.json`,
  `proofs/toolchain.json` — зарегистрировано.
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, book reference; `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_absolute_regularity_core.py` — 11 тестов.
- `BOOK_THEOREM_INDEX.md` (12.2.2), `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel        : success (5106 jobs)
#print axioms (главная цель)    : propext, Classical.choice, Quot.sound
manage_theorem_manifest --check : current
generate_proof_specs --check    : current
book_coverage --check           : consistent (65, BCI 0.3323)
test_absolute_regularity_core   : 11 OK
```

## 3. Что доказано и что нет

- Доказано: (а)⇔(в) и (б)⇔(в) для rational точечной матрицы. Матрица
  (12.6) из книги даёт классически неособенную, но не абсолютно
  регулярную матрицу: `Q` неособенна, `|Q|` — нет (тест).
- Не доказано: детерминантное тождество, полный изоморфизм погружения,
  binary64/compiled.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
