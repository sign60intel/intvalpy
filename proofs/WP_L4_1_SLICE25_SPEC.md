# WP-L4-3 slice 25 — fail-closed builder-side DAG evaluation (spec)

Дата: 2026-12-01.
Baseline: `5f2bdee` (WP-L4-2 completion). Windows закрыт до финализации Level 4.
Настоящий slice — первый шаг WP-L4-3: устранить расхождение строгости между
двумя вычислителями DAG. Checker-side (`_evaluate_rational_expression_dag`
в `proof_carrying.py`) — whitelist + fail-closed (`None` → reject).
Builder-side (`_evaluate_dag` в `expression_dag_certificates.py` и
`_validate_dyadic_dag` в `expression_form_certificates.py`) — БЕЗ whitelist:
неизвестный binary-op проваливается в ветку `power`, unary игнорирует имя
операции. Сегодня это недостижимо через публичный builder (DAG строит только
`serialize_expression_dag`, который отвергает лишнее), но молчаливое
вычисление мусора вместо громкого отказа — нарушение fail-closed принципа
доверенной базы.

## 1. Что меняется (только валидация, не семантика)

- `_evaluate_dag`: явная проверка `operation ∈ {addition, subtraction,
  multiplication, division, power}` для binary (иначе `ValueError`,
  как у сериализатора) и `operation == 'negation'` для unary
  (иначе `ValueError`). Формула power-ветки без изменений.
- `_validate_dyadic_dag`: те же проверки имён операций (сейчас проверяются
  только kind'ы узлов).
- Тексты ошибок — в стиле существующих (`unknown ... operation ...`).

## 2. Что slice НЕ делает

- НЕ меняет семантику легальных DAG (сериализатор выдаёт только whitelisted
  операции — полный сьют это докажет).
- НЕ меняет checker (`_evaluate_rational_expression_dag` уже fail-closed),
  registry, toolchain, manifest, status/stage, freeze-tag, fingerprint.
- НЕ заявляет machine-checked isotonicity theorem (Lean-формализация
  интервального вычисления — за рамками narrow slice; isotonicity
  проверяется per-instance checker'ом `inclusion_preserved`).
- НЕ трогает Level 3 closure-документы. НЕ открывает Windows. НЕ объявляет Level 4.

## 3. Тесты

Новый модуль `test_expression_dag_whitelist_core.py` (15 тестов;
было 54 модуля, стало 55 — пересчитано по факту):

- hand-crafted `{'kind':'binary','operation':'sin',...}` с целочисленной
  константой справа (раньше молча считал степень!) → теперь ValueError;
- hand-crafted unary с `operation != 'negation'` → ValueError;
- unknown node kind → ValueError (уже было, приколотить тестом);
- power с нецелочисленным/нецелочисленным-константным показателем → ValueError
  (уже было поведение, приколотить тестом напрямую на `_evaluate_dag`);
- легальные DAG всех 5 операций + negation → вычисляются как раньше
  (regression guard против перегиба).

## 4. Ожидаемо

- Полный сьют зелёный (состав 89/107 не меняется).
- `git diff --stat`: 2 prod-файла (валидация) + 1 тест + контракт-инфра.
