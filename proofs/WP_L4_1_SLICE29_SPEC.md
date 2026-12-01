# WP-L4-1 slice 29 — pipeline center linkage (spec)

Дата: 2026-12-01.
Baseline: `f5f0de2` (WP-L4-3 completion). Windows закрыт до финализации Level 4.
Настоящий slice — первый шаг WP-L4-4: согласованность центров между звеньями
цепочки (пункт плана «перепроверять согласованность DAG/box/centers/Jacobian»).

## 1. Измеренный разрыв

Pipeline checker связывает DAG (digest, stages 0–1), box (digest, stages 0–1–2),
Jacobian enclosure (form ⊆ solver) и contract base link — но НЕ центры.
Замер (probe slice 29): подмена form-стадии на валидный сертификат того же
DAG и того же бокса, но с другим центром (`3/2` → `1.1`), с полностью
пересчитанными метаданными — pipeline checker ПРИНИМАЕТ (`valid: True`).
Jacobian-подмена не ловит: form Jacobian от центра не зависит (совпал
побайтово). Подмена безвредна для истинности заключения (все стадии валидны
по отдельности), но нарушает явное требование плана: foreign звено должно
отвергаться, даже если его локальный checker проходит.

Дополнительно измерено: стадия с устаревшей checker-версией уже отвергается
(`stage 1 checker rejected its proof`) — пинится тестом без prod-изменений.

## 2. Что меняется

`intvalpy/kernel/proof_carrying.py`:

- `_END_TO_END_PIPELINE_SPEC['checked_facts']` += `'center_links_form_and_solver'`
  (эпизодические pipeline-сертификаты; персистентных артефактов нет;
  Lean/registry/manifest не тронуты).
- Checker: после box-блока — сравнение нормализованного центра form-стадии
  (рациональные dyadic-строки) с центром solver-стадии (floats midpoint):
  обе стороны через `Fraction(str(v))`, одинаковая размерность, попарное
  равенство; иначе `the center differs between the form and solver stages`.
  При совпадении — `center_digest` по образцу box (`canonical_digest`
  нормализованных строк; сверка поля сертификата и inputs, обе стороны).
- `intvalpy/nonlinear/proof_pipeline.py`: поле `center_digest` в
  `ProofPipelineCertificate` + builder вычисляет из центра form-стадии
  и кладёт в inputs/поля.

Паттерн — дословно box-блок checker'а (§18690–18702). Нового wrapper API нет.

## 3. Что slice НЕ делает

- НЕ меняет Lean, registry (89), toolchain (84), manifest, status/stage,
  freeze-tag, fingerprint, поведение стадий.
- НЕ заявляет ничего про LP/FE hull и legacy enumeration (отдельный slice).
- НЕ трогает Level 3 closure-документы. НЕ открывает Windows. НЕ объявляет Level 4.

## 4. Тесты

Новый модуль `test_pipeline_center_linkage.py` (58-й в proof-матрице):

- честный pipeline: центр form == центр solver (нормализованно), digest
  сходится с пересчётом;
- spliced foreign-center form (валидный сам по себе, метаданные пересчитаны) →
  pipeline отвергает именно center-ошибкой;
- подменённый `center_digest` при честных стадиях → отвергается;
- стадия с устаревшей checker-версией → pipeline отвергает
  (`stage N checker rejected its proof`);
- solver с другим боксом (другой midpoint) → отвергается (center и/или box).

## 5. Ожидаемо

- Полный сьют зелёный (состав 89/107 не меняется).
- `git diff --stat`: 2 prod-файла (checker+builder) + 1 тест + контракт-инфра.
