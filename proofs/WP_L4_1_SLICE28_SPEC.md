# WP-L4-1 slice 28 — negative-test gap-fillers for forms (spec)

Дата: 2026-12-01.
Baseline: `507b807` (slice 27). Windows закрыт до финализации Level 4.
Настоящий slice — закрытие пробелов негативного покрытия по WP-L4-3 exit
bullet «negative tests на подмену DAG, центра и box-ов». Чисто тестовый
slice (прецедент — slice 24); production-код, Lean, registry, toolchain,
manifest не тронуты.

## 1. Измеренные пробелы (все подтверждены пробами, не предположениями)

1. Bicentric `second_center` ни в одном tamper-тесте не участвует
   (`RejectedFormCertificates` гоняет только centered). Подмена с
   пересчитанным хэшем отвергается (`second center does not belong to the
   box`) — приколотить тестом.
2. `use_slopes` валидируется (`must be a boolean`), но теста нет. Флип флага
   checker принимает — и это НЕ дыра: checker mode-sensitive по построению
   (читает флаг, пересчитывает центры и обе оценки в указанном режиме);
   принятие происходит ровно при observational equivalence (15 комбинаций
   выражение×бокс — режимы совпадают). Тестом пинится именно валидация типа,
   а не флип; основание зафиксировано в аудите.
3. Разделение ответственности мост/checker не запинено: подменённый (внутри
   бокса) центр с пересчитанным хэшем — source checker отвергает
   (`exact value does not match`), а мост `*_from_form` честно строит core
   подменённых данных (trusted base принимает). Мост — не детектор подмен.
4. То же для inclusion-моста: подмена DAG poly→poly с пересчитанным хэшем —
   source отвергает (несвежие поля), мост следует подменённому источнику;
   подмена к division — мост отвергает (`outside the proper rational
   polynomial fragment`).

## 2. Что меняется (только тесты, существующие файлы — нового модуля нет)

- `test_expression_form_certificates.py`: +2 теста (second_center tamper,
  non-boolean use_slopes).
- `test_form_polynomial_core_instantiation.py`: +1 тест (мост следует
  подменённому-but-valid источнику; source при этом отвергает).
- `test_expression_inclusion_core_bridge.py`: +1 тест (poly→poly подмена —
  мост следует; подмена к division — мост отвергает).

## 3. Что slice НЕ делает

- НЕ меняет production-код, Lean, registry (89), toolchain (84), manifest,
  status/stage, freeze-tag, fingerprint, docs, CI-матрицу (новых модулей нет).
- НЕ заявляет ничего нового; НЕ трогает Level 3 closure-документы.
  НЕ открывает Windows. НЕ объявляет Level 4.

## 4. Ожидаемо

- +4 теста в существующих файлах; полный сьют зелёный (состав 89/107
  не меняется).
