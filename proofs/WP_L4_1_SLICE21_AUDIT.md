# WP-L4-1 slice 21 — narrow audit (theorem-contract dispatcher)

Дата: 2026-12-01.
Тип: технический replay + механическая проверка отображения 1:1.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), WP-L4-2 шаг 3 (встраивание, ч.1).

## 1. Diff под аудитом

```text
intvalpy/kernel/solver_theorem_certificates.py : импорты 7 base-claim'ов;
                                                  _BASE_CLAIM_THEOREM_BUILDERS (8 записей,
                                                  прямые ссылки на функции);
                                                  build_theorem_contract (диспетчер,
                                                  1:1, ValueError на неизвестном)
intvalpy/kernel/__init__.py                    : 1 экспорт
intvalpy/nonlinear/proof_pipeline.py           : прямой вызов krawczyk-builder'а
                                                  заменён диспетчером
test/test_solver_theorem_contracts.py           : exports +1; новый класс из 6 тестов
                                                  (3 живых диспетча, покрытие всех 8,
                                                  unknown, missing)
proofs/WP_L4_1_SLICE21_SPEC.md                  : spec (new)
```

НЕТ: Lean, registry (89), toolchain (84), manifest, status/stage, freeze-tag,
fingerprint, `library_sha256`, новых claim ID, `verified`, Windows, Level 3/4.
Поведение builders/checkers НЕ менялось: диспетчер только выбирает.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов нет (отказ от `cat >>`
  в пользу edit-инструмента зафиксирован как норма; единственное нарушение —
  append маппинга в конец файла — проверено `ast.parse` + полным сьютестом).
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest/docs `--check` current без перегенерации (состав 89/107 не менялся).
- Отображение проверено механически: 8 registry-записей base_claim ↔
  8 записей маппинга, 1:1 (скрипт сверки в аудите §1).
- Контракт CI: без изменений (53 модуля — новый тест внутри существующего).

## 4. N4 — replay

```text
lake build IntvalpyKernel                          : success (без изменений Lean)
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_solver_theorem_contracts                       : Ran 45 tests — OK (было 39)
test_end_to_end_proof_pipeline                      : Ran 35 tests — OK
  (покрывает живую встройку: pipeline идёт через диспетчер)
полный unittest (installed wheel, чистый cwd)      : Ran 3354 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`.

## 5. N5 — честность встраивания

- Диспетчер НЕ выбирает контракт: выбор — по `base_certificate.claim`
  (доверенные данные base proof, уже проверенные base checker'ом при
  последующем `check()`). Неизвестный claim → ValueError до checker'а,
  а не молчаливый fallback.
- `proof_pipeline.py` вызывает ту же builder-функцию через диспетчер
  (проверено попарным сравнением claim+inputs_hash в тесте, не только словами).
- НЕ заявлены: новые точки встраивания (остальные 7 семейств по-прежнему
  строят контракты только в тестах — отдельное API-решение),
  Level 3/4 статусы, Windows, verified, conformance.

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

Slice 21 принят. RAG-переиндексация пропущена (MCP-процесс недоступен) —
наверстать пакетно при восстановлении. Следующие шаги WP-L4-2: встраивание
контрактов в остальные живые пути (только отдельным API-решением),
completion-обзор WP-L4-1. Level 4 не объявляется.
