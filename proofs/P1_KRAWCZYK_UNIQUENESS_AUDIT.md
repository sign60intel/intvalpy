# P1/глава 8 — Krawczyk uniqueness core: AUDIT

Дата: 2026-12-15.
Предмет: `kernel.krawczyk_uniqueness_core.v1`.

## 1. Артефакты

- `proofs/kernel/KrawczykUniquenessCore.lean` (133 строки) —
  `weighted_strict_collatz_zero`, `krawczyk_zero_unique`.
- `proofs/lakefile.toml` — корень `kernel.KrawczykUniquenessCore`.
- `proofs/theorem_registry.json`, `proofs/theorem_manifest.json`,
  `proofs/toolchain.json` — зарегистрировано.
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация, book reference; `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_krawczyk_uniqueness_core.py` — 13 тестов.
- `BOOK_THEOREM_INDEX.md` (8.3.3), `BOOK_COVERAGE_MAP.md`,
  `doc/src/proof_specs.rst` — обновлены/регенерированы.

## 2. Проверки

```text
lake build IntvalpyKernel        : success (5102 jobs)
manage_theorem_manifest --check : current
generate_proof_specs --check    : current
book_coverage --check           : consistent (65, BCI 0.3185)
test_krawczyk_uniqueness_core   : 13 OK
```

## 3. Что доказано и что нет

- Доказано: единственность нуля в брусе при строгом радиальном
  сжатии, без спектрального радиуса.
- Не доказано (вне границы): существование решения (Брауэр),
  сильная неособенность `S`, `ρ(|I − ΛS|) < 1` (Шрёдер).
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS` локально; 3-OS CI — после push.
