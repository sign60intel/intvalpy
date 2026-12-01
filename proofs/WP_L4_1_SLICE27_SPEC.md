# WP-L4-1 slice 27 — live form binding proof (spec)

Дата: 2026-12-01.
Baseline: `efe8e0f` (slice 26). Windows закрыт до финализации Level 4.
Настоящий slice — привязка форм WP-L4-3: живое доказательство, что каждый
form witness полиномиального фрагмента имеет machine-checked inclusion
linkage через уже существующий мост `*_from_form`, а вне фрагмента честно
остаётся per-instance.

## 1. Что уже есть (измерено, не предполагается)

Мост `expression_polynomial_core_inputs_from_form` /
`check_expression_polynomial_core_from_form` существует и работает для всех
4 конфигураций (замер slice 27 probe: centered, slope, bicentric,
bicentric-slopes на `x*y − x + 1` → все `valid=True, holds=True`; power →
`ValueError: DAG is outside the proper rational polynomial fragment`).
Но в тестах через мост гоняется только centered form
(`test_expression_polynomial_core.py`); slope/bicentric — никогда. Живого
доказательства «все семейства форм» нет (аналог slice 23 для 8 solver-семейств).

## 2. Что меняется

- Prod (1 строка docstring): в `expression_polynomial_core_inputs_from_form`
  зафиксировать честную границу — для bicentric мостится point-inclusion
  первого центра; второй центр отдельно не мостится (intersection двух
  оценок остаётся per-instance фактом form checker'а). Поведение не меняется.
- Тест (новый модуль `test_form_polynomial_core_instantiation.py`,
  57-й в proof-матрице): живое доказательство для всех 4 конфигураций на
  полиномиальном выражении — мост строится, trusted base принимает,
  claim равен registry ID `expression.rational_polynomial_dag_inclusion.v1`,
  `inclusion_preserved=True`; power/division отвергаются мостом
  (формы остаются per-instance вне Lean-фрагмента); битый
  envelope → `ValueError`. Измеренная граница: на `x**2` slope/bicentric
  источники не строятся вообще (builder fail-closed: slope даёт [nan, nan],
  bicentric enclosure'ы не пересекаются) — мост проверяется на centered.

## 3. Что slice НЕ делает

- НЕ меняет checker'ы, Lean, registry (89), toolchain (84), manifest,
  status/stage, freeze-tag, fingerprint, поведение моста.
- НЕ заявляет покрытия division/power Lean-ядром; НЕ доказывает
  mean-value/Baumann (остаются external hypotheses, задекларированы в spec).
- НЕ вводит новых wrapper'ов (API-решение WP-L4-2: единой точки достаточно;
  `check_expression_polynomial_core_from_form` уже едина для всех форм).
- НЕ трогает Level 3 closure-документы. НЕ открывает Windows. НЕ объявляет Level 4.

## 4. Ожидаемо

- Полный сьют зелёный (состав 89/107 не меняется).
- `git diff --stat`: 1 prod-строка (docstring) + 1 тест + контракт-инфра + spec/audit.
