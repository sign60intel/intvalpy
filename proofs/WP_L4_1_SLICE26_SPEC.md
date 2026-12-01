# WP-L4-1 slice 26 — inclusion → polynomial-core bridge (spec)

Дата: 2026-12-01.
Baseline: `007c8e0` (WP-L4-2 DoD) + slice 25 `16253e4`. Windows закрыт до финализации Level 4.
Настоящий slice — isotonicity-шаг WP-L4-3: связать per-instance inclusion
witness с machine-checked Lean-ядром там, где это честно.

## 1. Разрыв, который закрывается

Два inclusion-пути сегодня не связаны:

- `expression_inclusion_certificate` / `check_expression_inclusion_proof`
  (claim `expression.dag_inclusion_pair.v1`): per-instance пересчёт для
  произвольного DAG (addition, subtraction, multiplication, division, power,
  negation). Возвращает `inclusion_preserved=True`, но НЕ имеет Lean-подложки.
- `check_expression_polynomial_core_proof`
  (claim `expression.rational_polynomial_dag_inclusion.v1` = registry ID,
  Lean `RationalExpressionCore.lean`): machine-checked ядро, но только для
  полиномиального фрагмента (plus, minus, times, opposite; division/power
  отвергаются через `DAG is outside the proper rational polynomial fragment`).

Полиномиальный inclusion-witness (например `x+1` на вложенных боксах) сегодня
получает `claim_holds=True` безо всякой связи с Lean-теоремой, которая ровно
этот фрагмент и покрывает. Division/power inclusion, наоборот, НЕ должны
притворяться machine-checked.

## 2. Что меняется (только мост, не семантика)

`solver_core_bridge.py` (+ экспорт в `__init__.py`):

- `_checked_expression_inclusion_source_inputs`: валидация только конверта
  источника (claim `EXPRESSION_INCLUSION_CLAIM`, envelope valid, proof inputs —
  dict). Флаги источника (`inclusion_preserved`, `is_certified`) НЕ читаются.
- `expression_polynomial_core_inputs_from_inclusion`: берёт `dag`,
  `inner_box`, `outer_box` из inclusion proof inputs, каноникализирует боксы,
  собирает core payload с контрактными полями `True`, пересчитывает через
  `expression_polynomial_core_facts`; division/power/трансцендентные узлы
  отвергаются ошибкой фактов (не аппроксимируются).
- `proof_carrying_expression_polynomial_core_from_inclusion` +
  `check_expression_polynomial_core_from_inclusion`: обёртка и проверка через
  trusted base (аналог `*_from_form`).

Паттерн — дословно `*_from_form` (§619–698), но inner box — из inclusion
сертификата, а не схлопнутый center. Дублирования логики checker'а нет
(пересчёт делегирован `expression_polynomial_core_facts`).

## 3. Что slice НЕ делает

- НЕ меняет checker'ы, Lean, registry (89), toolchain (84), manifest,
  status/stage, freeze-tag, fingerprint.
- НЕ заявляет machine-checked покрытия division/power (мост их отвергает;
  per-instance inclusion остаётся per-instance и честно маркированным).
- НЕ связывает формы с theorem ID (это следующий шаг — привязка, slice 27+).
- НЕ доказывает mean-value/Baumann (остаются external). НЕ открывает Windows.
  НЕ объявляет Level 4. НЕ трогает Level 3 closure-документы.

## 4. Тесты

Новый модуль `test_expression_inclusion_core_bridge.py`:

- полиномиальный inclusion (x+1 / x*y − z) → bridge строится, trusted base
  принимает, `inclusion_preserved` совпадает с источником;
- division inclusion → bridge отвергается (`outside the proper rational
  polynomial fragment`);
- power inclusion → bridge отвергается;
- подмена DAG/бокса с пересчитанным хэшем в источнике → bridge либо строится
  из подменённого (честно: источник валиден — мост не детектор подмен,
  детектор — исходный checker), а невалидный источник (испорченный envelope)
  → `ValueError`;
- та же операция через `*_from_form` для сравнения не дублируется (покрыта
  существующим `test_expression_polynomial_core.py`).

## 5. Ожидаемо

- Полный сьют зелёный (состав 89/107 не меняется).
- `git diff --stat`: 1 prod-файл (мост) + экспорт + 1 тест + контракт-инфра.
