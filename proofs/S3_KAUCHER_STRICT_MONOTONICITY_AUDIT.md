# S3 — строгая монотонность умножения KR: AUDIT

Дата: 2026-12-14.
Предмет: `kernel.kaucher_strict_monotonicity.v1`.

## 1. Артефакты

- `proofs/kernel/KaucherStrictMonotonicity.lean` (214 строк) —
  `piecewise_linear_injective`, `krMul_lower_eq_of_pos`,
  `krMul_upper_eq_of_pos`, `krMul_right_eq_of_pos`,
  `krMul_lower_eq_of_neg`, `krMul_upper_eq_of_neg`,
  `krMul_right_eq_of_neg`, `krMul_right_injective_of_avoidsZero`,
  `krMul_strict_right`, `krMul_strict_right_of_included`.
- `proofs/lakefile.toml` — root `kernel.KaucherStrictMonotonicity`.
- `proofs/theorem_registry.json` — запись (200 теорем).
- `proofs/toolchain.json` — allowed claim (195).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация; `_BOOK_REFERENCES` без записи.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_kaucher_strict_monotonicity_core.py` — 11 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py` — обновлены.
- `11_4_2_PLAN.md` — статус S3; `doc/src/proof_specs.rst` — регенерирован.
- `BOOK_THEOREM_INDEX.md`, `BOOK_COVERAGE_MAP.md`, BCI — **без изменений**.

## 2. Проверки

```text
lake build IntvalpyKernel              : success (5094 jobs)
#print axioms (главные цели)          : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check    : current (200 теорем, 195 Lean claims)
generate_proof_specs.py --check       : current
book_coverage.py --check             : consistent (65, BCI 0.3185)
test_kaucher_strict_monotonicity_core: 11 OK
```

## 3. Границы

- Доказана инъективность умножения на интервал, не содержащий нуль, и
  строгая монотонность по правому аргументу.
- Контрпример `a = [-3,0]`, `b = [-3,-3]`, `c = [-3,-2]` показывает, что
  одной ненулевой правильности множителя недостаточно; это зафиксировано
  в формальном утверждении.
- Множители, содержащие нуль, левый аргумент, полные групповые законы,
  11.4.2, binary64 и compiled-исполнение не покрыты.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS`; 3-OS CI по `7bbc714` зелёный: Proof job `49197214063` — success,
Tests `49197214087` — success. S3 закрыт в scoped смысле.
