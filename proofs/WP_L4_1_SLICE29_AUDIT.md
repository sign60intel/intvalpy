# WP-L4-1 slice 29 — narrow audit (pipeline center linkage)

Дата: 2026-12-01.
Тип: технический replay + измеренная дыра и её закрытие.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6). Первый шаг WP-L4-4.

## 1. Diff под аудитом

```text
intvalpy/kernel/proof_carrying.py : pipeline spec +1 checked_fact +
                                     center-linkage блок checker'а
intvalpy/nonlinear/proof_pipeline.py : поле center_digest + builder + helper
test/test_pipeline_center_linkage.py : new, 5 тестов (58-й модуль suite)
doc/src/proof_specs.rst              : +1 строка (регенерация из живых спек)
.github/workflows/proof.yml         : +1 модуль (было 57, стало 58)
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1
proofs/WP_L4_1_SLICE29_SPEC.md       : spec (new)
```

НЕТ: Lean, registry (89), toolchain (84), manifest, status/stage, freeze-tag,
fingerprint, `library_sha256`, новых claim ID, `verified`, Windows, Level 3/4.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов нет (probe-скрипты в
  `/tmp/opencode-clean/`, удалены перед коммитом).
- Dev-venv переустановлен из исходника (`--no-deps`) после всех prod-правок
  и до тестовых прогонов; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest `--check` current без перегенерации (состав 89/107 не менялся).
- Docs `--check` сначала УПАЛ (2 теста: generated page stale) — и это
  корректное срабатывание стража из плана WP-L4-4 («генерировать
  proof_specs.rst из живых spec-фактов + --check»): смена checked_facts
  обязана отражаться в документе. Документ регенерирован штатным
  генератором (+1 строка), `--check` зелёный. Ручных правок в rst нет.
- Контракт CI — точное равенство (58 модулей, один unittest-вызов, матрица
  2 ОС, Windows deferred).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current после регенерации (exit 0)
test_pipeline_center_linkage    : Ran 5 tests — OK
test_end_to_end_proof_pipeline  : Ran 35 tests — OK (регрессии нет)
test_proof_ci_workflow_contract : Ran 16 tests — OK
test_generated_proof_specs      : OK после регенерации
полный unittest (installed wheel, чистый cwd) : Ran 3403 tests — OK (skipped=4)
```

Skip'ы: те же 4 Stage 5 native-attestation.

## 5. N5 — честность

- Дыра доказана измерением ДО правки: spliced foreign-center pipeline
  (валидные стадии, пересчитанные метаданные) принимался (`valid: True`);
  Jacobian-линковка не ловила (form Jacobian от центра не зависит —
  совпал побайтово). После правки — `the center differs between the form
  and solver stages`. Подмена безвредна для истинности заключения, но
  нарушала явный пункт плана; зафиксировано как plan-compliance, не как
  soundness-hole.
- Сравнение — в float-пространстве с exact-равенством, а НЕ tolerance:
  обоснование correct-rounding (nearest(float-sum)/2 == nearest(exact-mid)
  побитово). Strict rational equality отвергнута осознанно: давала бы
  ложные отклонения честных крайних боксов (пример `[1e16, 1e16+2]`
  разобран в коде комментарием). Атака (1.1 vs 1.5) ловится; коллизия
  возможна лишь в пределах полу-ulp (наблюдательно эквивалентно для
  float-оператора solver'а).
- Checker fail-closed на враждебных центрах: `float()` от гигантской дроби
  давал бы `OverflowError` (краш вместо отказа) — обёрнуто в try/except →
  ошибка связки. NaN/пустые/разноразмерные центры → та же ошибка, не краш.
- Stale-версия стадии уже отвергалась (`stage 1 checker rejected its proof`) —
  запинено тестом без prod-изменений, не выдано за новое.
- НЕ заявлены: LP/FE hull excluded-маркировка (отдельный slice), Windows,
  Level 4.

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

Slice 29 принят. Дальше по WP-L4-4: excluded-маркировка LP/FE hull и legacy
enumeration в pipeline spec (отдельным узким slice) либо продолжение связки.
Level 4 не объявляется.
