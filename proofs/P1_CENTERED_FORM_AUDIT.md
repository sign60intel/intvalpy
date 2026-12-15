# P1/глава 3 — теорема 3.3.2: AUDIT

Дата: 2026-12-15.
Предмет: `kernel.centered_form_enclosure.v1`.

## 1. Артефакты

- `proofs/kernel/CenteredFormCore.lean` (442 строки) — включение
  центрированной формы и оценка расстояния (3.12).
- `proofs/lakefile.toml` — корень `kernel.CenteredFormCore`.
- `proofs/theorem_registry.json` — запись.
- `proofs/toolchain.json` — allowed claim.
- `proofs/theorem_manifest.json` — сгенерирован.
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, book reference.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_centered_form_enclosure_core.py` — 13 тестов.
- `BOOK_THEOREM_INDEX.md` (3.3.2), `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5100 jobs)
#print axioms (главные цели)       : propext, Classical.choice, Quot.sound
manage_theorem_manifest --check    : current
generate_proof_specs --check       : current
book_coverage --check              : consistent (65, BCI 0.3185)
test_centered_form_enclosure_core  : 13 OK
```

## 3. Что доказано

- Для функции `f` с представлением (3.11) на брусе `X` центрированная
  форма `f(c) + g·(X − c)` содержит `f(x)` для каждой точки `x ∈ X`.
- Для любого `K` с `ran(f, X) ⊆ K` зазоры концов ограничены
  `Σ wid(g_j) · mag(X_j − c_j)`; если `K ⊆ centered`, это в точности
  оценка (3.12) для `K = □ran(f, X)`.

## 4. Границы

- Только rational концы и абстрактная `f`.
- DAG-вычисление выражения, mean-value identity конкретного выражения,
  трансцендентные функции, binary64 и compiled-исполнение не покрыты;
  теорема Баумана 3.5.1 не входит.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 5. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
