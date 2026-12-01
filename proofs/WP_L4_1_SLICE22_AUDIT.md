# WP-L4-1 slice 22 — narrow audit (uniform theorem-contract entry point)

Дата: 2026-12-01.
Тип: технический replay + механическая проверка отображения 1:1.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), WP-L4-2 шаг 4 (встраивание, ч.1).

## 1. Diff под аудитом

```text
intvalpy/kernel/solver_theorem_certificates.py : импорты 7 base-claim'ов;
                                                  _BASE_CLAIM_THEOREM_BUILDERS (8 записей,
                                                  прямые ссылки на функции);
                                                  build_theorem_contract (диспетчер slice 21);
                                                  theorem_contract_for (единая точка входа:
                                                  base напрямую / .certificate /
                                                  .guarantee / reject; isinstance-guard
                                                  против контрактов — закрывает коллизию
                                                  subdivision claim-алиаса);
                                                  __all__ += 2 имени
intvalpy/kernel/__init__.py                     : 2 экспорта
                                                  (build_theorem_contract,
                                                  theorem_contract_for)
intvalpy/nonlinear/proof_pipeline.py            : прямой вызов krawczyk-builder'а
                                                  заменён build_theorem_contract
test/test_solver_theorem_contracts.py           : exports +2; новый класс из 6 тестов
                                                  (3 живых диспетча, покрытие всех 8,
                                                  unknown/missing/unhashable/contract reject)
proofs/WP_L4_1_SLICE22_SPEC.md                   : spec (new)
```

НЕТ: Lean, registry (89), toolchain (84), manifest, status/stage, freeze-tag,
fingerprint, `library_sha256`, новых claim ID, `verified`, Windows, Level 3/4.
Поведение builders/checkers НЕ менялось: диспетчер и единая точка только выбирают.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов нет.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest/docs `--check` current без перегенерации (состав 89/107 не менялся).
- Отображение проверено механически: 8 registry base_claim ↔ 8 записей
  маппинга, 1:1.
- Контракт CI: без изменений (53 модуля — новые тесты внутри существующего).

## 4. N4 — replay

```text
lake build IntvalpyKernel                          : success (без изменений Lean)
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_solver_theorem_contracts                       : Ran 51 tests — OK (было 45)
test_end_to_end_proof_pipeline                      : Ran 35 tests — OK
  (покрывает живую встройку: pipeline идёт через диспетчер)
полный unittest (installed wheel, чистый cwd)      : Ran 3360 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`.

## 5. N5 — честность встраивания

- Найдено и закрыто при ревью: контракт subdivision совпадает строкой с base
  claim (алиас); без явного `isinstance`-guard'а контракт можно было бы
  завернуть в самого себя. Guard добавлен ДО проверки маппинга; покрыт тестом.
- Диспетчер и единая точка НЕ выбирают контракт и НЕ доверяют результату:
  выбор — по claim из проверенного маппинга; всё остальное проверяет checker
  при последующем `.check()`. Поддельный claim не проходит рекомпутацию.
- Живые вызовы builders напрямую НЕ переписаны (работают как раньше);
  proof_pipeline — единственное изменённое живое место, поведение
  идентично (тот же builder для того же claim; доказано тестом попарным
  сравнением claim+inputs_hash, а не словами).
- НЕ заявлены: новые точки встраивания в остальные живые пути (только
  отдельным API-решением — меняются возвращаемые типы), Level 3/4 статусы,
  Windows, verified, conformance.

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

Slice 22 принят. RAG-переиндексация пропущена (MCP-процесс недоступен) —
наверстать пакетно при восстановлении. Дальше по WP-L4-2: встраивание
контрактов в остальные живые пути — только отдельным API-решением;
либо переход к WP-L3-завершению/Level 4 планированию. Level 4 не объявляется.
