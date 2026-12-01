# WP-L4-1 slice 23 — live instantiation proof for all families (spec)

Дата: 2026-12-01.
Baseline: `a812df2` + slice 22 (`theorem_contract_for`).
Windows закрыт до финализации Level 4.
Настоящий slice — встраивание, ч.2 (доказательство): каждое из 8 семейств
инстанцирует свой theorem contract из ЖИВОГО solver-результата через единую
точку входа. Lean/registry/toolchain/manifest НЕ меняются (89/81/107,
состав тот же).

## 1. Что делается

Новый тест-модуль `test_theorem_contract_instantiation.py` (54-й модуль
proof suite): для каждого семейства — живой вызов solver'а → `theorem_contract_for`
→ `check()` valid+holds:

1. preconditioning: `precondition_system` (envelope) → contract;
2. krawczyk: `krawczyk_certificate` (скалярный корень) → contract;
3. oettli: `oettli_membership_certificate` → contract;
4. rohn: `rohn_cell_certificate((1,))` (feasible) → contract;
5. jansson: `proof_carrying_enumeration` (complete) → contract;
6. pss: `proof_carrying_pss` → contract;
7. formal AE inner/maximality: `proof_carrying_formal_ae_*` → contracts.

Плюс: emblem-пример в `doc/src/general.rst` (Phase 3, проза — general.rst
не гоняется как doctest, consistent with existing practice).

## 2. Что slice НЕ делает

- НЕ меняет production-код вообще (только тесты + 1 абзац docs + CI-список).
- НЕ меняет builders/checkers/контракты/registry/toolchain/manifest.
- НЕ добавляет опциональные флаги в solver'ы и новые поля в result'ы —
  отдельные API-решения отклонены здесь как ненужные: единая точка входа
  покрывает все случаи без смены сигнатур (записано как решение).
- НЕ трогает Level 3 closure-документы. НЕ открывает Windows. НЕ объявляет Level 4.

## 3. Ожидаемо

- `test/test_theorem_contract_instantiation.py` (8 live-instantiation тестов +
  1 emblem. всего 9);
- `+1` абзац в `doc/src/general.rst`;
- контракт CI: 53 → 54 модуля;
- полный сьют зелёный (состав 89/107 не меняется).
