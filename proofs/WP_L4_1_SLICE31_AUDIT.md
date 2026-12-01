# WP-L4-1 slice 31 — narrow audit (Windows return to the proof matrix)

Дата: 2026-12-01.
Тип: технический replay + триггер-контроль. Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Начало WP-L4-5 finalization.

## 1. Diff под аудитом

```text
.github/workflows/proof.yml            : матрица 2 → 3 ОС (+windows-latest, комментарий)
test/test_proof_ci_workflow_contract.py : DEFERRED_PROOF_OS пуст (константы сохранены)
proofs/WINDOWS_PROOF_DEFERRED.md        : SUPERSEDED-шапка (история сохранена)
LEVEL4_PLAN.md                          : WP-L4-5 continuous→finalization, DoD без изменений
proofs/WP_L4_1_SLICE31_SPEC.md          : spec (new)
```

НЕТ: Lean, registry (89), toolchain (84), manifest, status/stage, freeze-tag,
fingerprint, состава тестов (59 модулей), логики проверок, `verified`,
Level 3/4.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Одна правка плана шла через `sed` по номерам
  строк (edit-инструмент споткнулся о кавычки-ёлочки в соседних строках);
  удалялись только строки-дубликаты, проверено чтением результата.
  Зафиксировано как исключение.
- Триггер-контроль: exit WP-L4-4 (`WP_L4_4_SCOPED_DONE`, `5e5611b` в истории) +
  явное разрешение владельца в чате («давай finalization»). Оба условия
  выполнены ДО коммита — проверено, не предполагается.

## 3. N2/N3 — контракт и реестр

- Manifest/docs `--check` current без перегенерации (состав 89/107 не менялся).
- Контракт CI: `test_all_supported_platforms_are_covered` зелёный при пустом
  deferred (матрицы совпадают, документ не требуется). Константы
  `DEFERRED_PROOF_OS`/`DEFERRAL_DOC` сохранены для будущих deferral по той же
  процедуре.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
test_proof_ci_workflow_contract : Ran 16 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3407 tests — OK (skipped=4)
```

Skip'ы: те же 4 Stage 5 native-attestation. Локальный прогон НЕ покрывает
Windows (матрица — только CI); зелёный Windows-лог ожидается от CI после push.

## 5. N5 — честность

- DoD-пункт «3-ОС CI зелёный» НЕ закрыт настоящим slice — закроется только
  evidence-коммитом по наблюдаемым логам. Коммит возврата ≠ доказательство
  зелёности.
- Риск заявлен заранее (spec §2): исторические run 46445787181 (6h-лимит) и
  run 46548174310 (missing olean). Дополнительной оптимизации кеша нет;
  если Windows снова упадёт — evidence архивируется так же (красный лог +
  run URL), решение — отдельным slice или новым явным отложением (A6).
- Deferral-документ НЕ удалён, а помечен SUPERSEDED с датой/триггером —
  история D7 сохраняется и читается.
- НЕ заявлены: зелёность Windows, Windows proof evidence, Level 4.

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

Slice 31 принят. Дальше: push владельца → наблюдение CI на 3 ОС →
evidence-коммит (run/job/step URLs + exit codes) → при зелёных логах DoD-пункт
3-ОС закрывается, иначе — решение по красному логу. Level 4 не объявляется.
