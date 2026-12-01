# WP-L4-1 slice 28 — narrow audit (form negative-test gap-fillers)

Дата: 2026-12-01.
Тип: технический replay + измеренные границы. Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Закрытие негативного покрытия WP-L4-3 (подмена DAG/центра/боксов).

## 1. Diff под аудитом

```text
test/test_expression_form_certificates.py      : +2 теста (second_center, use_slopes тип)
test/test_form_polynomial_core_instantiation.py : +1 тест (мост следует подмене)
test/test_expression_inclusion_core_bridge.py   : +1 тест (poly-подмена/деление)
proofs/WP_L4_1_SLICE28_SPEC.md                  : spec (new)
```

НЕТ: production-кода, Lean, registry (89), toolchain (84), manifest,
status/stage, freeze-tag, fingerprint, новых модулей (CI-матрица не тронута),
`verified`, Windows, Level 3/4.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов нет (probe-скрипты в
  `/tmp/opencode-clean/`, удалены перед коммитом).
- Одно отступление в процессе: полный сьют был сначала запущен из грязного
  cwd (`/tmp/opencode`) и упал с `ImportError` затенения модуля — это ошибка
  запуска, не регрессия; перезапуск из чистого cwd зелёный. Зафиксировано.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest/docs `--check` current без перегенерации (состав 89/107 не менялся).
- Контракт CI не менялся (новых модулей нет — тесты добавлены в существующие
  файлы по прецеденту slice 24).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
test_expression_form_certificates      : Ran 35 tests — OK (+2)
test_form_polynomial_core_instantiation : Ran 6 tests — OK (+1)
test_expression_inclusion_core_bridge   : Ran 8 tests — OK (+1)
полный unittest (installed wheel, чистый cwd) : Ran 3398 tests — OK (skipped=4)
```

Skip'ы: те же 4 Stage 5 native-attestation.

## 5. N5 — честность

- Главный кандидат в дыру проверен и отвергнут измерением: флип `use_slopes`
  checker принимает, но это observational equivalence, а не hole — checker
  mode-sensitive по построению (читает флаг, пересчитывает оба центра и обе
  оценки в указанном режиме; `bicentric_taylor.py:119` — evaluator выбирается
  по флагу). Поиск расхождения режимов (15 комбинаций выражение×бокс) ничего
  не дал — режимы совпадают везде, где builder вообще строится. Тестом
  пинится валидация типа флага (`must be a boolean`), а не флип; основание
  зафиксировано здесь, а не заметано.
- Запинены обе стороны разделения ответственности (мост — не детектор подмен):
  подменённый-but-valid центр/DAG — source checker отвергает, мост честно
  следует подменённым данным; подмена к division — мост отвергает сам.
- НЕ заявлены: покрытие division/power Lean-ядром, machine-checked
  mean-value/Baumann, Windows, Level 4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 89 / proof files 81
toolchain claims      : 84 (без изменений)
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 107 / 107 (без изменений)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 28 принят. Негативное покрытие форм по exit-bullet WP-L4-3 закрыто:
DAG/центр/бокс (включая bicentric second_center), спецификационные поля,
хэши, версии, bridge-поведение на подмене. Дальше — WP-L4-4 pipeline-связка
или completion review WP-L4-3 по решению владельца. Level 4 не объявляется.
