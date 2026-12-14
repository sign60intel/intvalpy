# P8.1 — аддитивная решёточно-упорядоченная группа KR: AUDIT

Дата: 2026-12-14.
Предмет: `kernel.kaucher_ordered_group.v1`.

## 1. Артефакты

- `proofs/kernel/KaucherOrderedGroup.lean` (77 строк) —
  `add_commutative`, `add_associative`, `add_zero`, `zero_add`,
  `add_opp`, `opp_add`, `dual_add` (1.64), `add_meet` (1.72),
  `add_join` (1.73), `add_monotone`.
- `proofs/lakefile.toml` — root `kernel.KaucherOrderedGroup`.
- `proofs/theorem_registry.json` — запись (198 теорем).
- `proofs/toolchain.json` — allowed claim (193).
- `intvalpy/kernel/proof_carrying.py` — claim, spec, facts, checker,
  регистрация; `_BOOK_REFERENCES` без записи (§1.7 уже представлен
  позицией 1.7.1).
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_kaucher_ordered_group_core.py` — 11 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py` — обновлены.
- `BOOK_COVERAGE_PLAN.md` — статус P8.1; `doc/src/proof_specs.rst` —
  регенерирован.
- `BOOK_THEOREM_INDEX.md`, `BOOK_COVERAGE_MAP.md`, BCI — **без изменений**.

## 2. Проверки

```text
lake build IntvalpyKernel           : success (5090 jobs)
#print axioms (главные цели)       : propext, Classical.choice, Quot.sound
manage_theorem_manifest.py --check : current (198 теорем, 193 Lean claims)
generate_proof_specs.py --check    : current
book_coverage.py --check           : consistent (65, BCI 0.3185)
test_kaucher_ordered_group_core   : 12 OK
```

## 3. Границы

- Доказана аддитивная часть §1.7: группа по сложению, (1.64),
  (1.72)–(1.73), монотонность включения. Утверждения верны для всех
  рациональных пар, включая неправильные интервалы.
- Умножение KR (ассоциативность, полная алгебра), деление, степени,
  binary64 и compiled-исполнение не покрыты.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4;
  `verified`-ID не добавлен.

## 4. Вердикт

`SCOPED_PASS`; 3-OS CI по `c5d5ad2` зелёный: Proof job `49184847132` — success,
Tests `49184847180` — success. P8.1-slice закрыт в scoped смысле.
