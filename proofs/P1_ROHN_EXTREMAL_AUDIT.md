# P1/глава 9 — теорема Рона 9.3.1: AUDIT

Дата: 2026-12-15.
Предмет: `kernel.rohn_extremal_core.v1`.

## 1. Артефакты

- `proofs/kernel/RohnExtremalCore.lean` (110 строк) — `IsSignVector`,
  `extremal_equality`, `extremal_member`.
- `proofs/lakefile.toml` — корень `kernel.RohnExtremalCore`.
- `proofs/theorem_registry.json`, `proofs/theorem_manifest.json`,
  `proofs/toolchain.json` — зарегистрировано.
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, book reference; `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_rohn_extremal_core.py` — 13 тестов.
- `BOOK_THEOREM_INDEX.md` (9.3.1), `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel        : success (5104 jobs)
manage_theorem_manifest --check : current
generate_proof_specs --check    : current
book_coverage --check           : consistent (65, BCI 0.3246)
test_rohn_extremal_core         : 13 OK
```

## 3. Что доказано и что нет

- Доказано: алгебраическая часть 9.3.1 — sign-система (9.7) при
  `sy ∈ {±1}` и `sx·x = |x|` даёт равенство Оеттли, а значит (по уже
  доказанной converse Оеттли) точку `Ξuni`.
- Не доказано: единственность решения (9.6) для каждой матрицы знаков,
  равенство выпуклых оболочек, перебор экстремальных решений, LP/FE.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
