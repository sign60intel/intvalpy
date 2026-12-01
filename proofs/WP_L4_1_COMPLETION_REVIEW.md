# WP-L4-1 — completion review (slices 0–22)

Дата: 2026-12-01.
Тип: сводный technical review всего цикла WP-L4-1 + WP-L4-2 начала.
Это НЕ completion audit Level 4, НЕ независимый review и НЕ объявление чего-либо.
Каждый слайс имеет собственный narrow audit (`AUDIT_CLEAN`); настоящий документ
сводит их в одну картину, фиксирует счётчики и честные границы.

## 1. Pinned snapshot

```text
HEAD              : a812df2 (slice 22, verified locally)
personal/master   : a812df2 (pushed; remote check unavailable now — нет сети)
origin/master     : cb1f73fc7b3a5b46f19edd489afad4e3ea8f2151 (не тронут)
manifest          : "stage": "stage6", "status": "scoped_only"
theorems          : 89  (было 83 на Level 3 tag; +6 новых ядер)
proof files       : 81  (без изменений: новые леммы живут в существующих файлах)
allowed claims    : 84  (было 78; +6)
fingerprints      : toolchain fingerprint сменился 04da84aa… → 98955046…
                    (ТОЛЬКО из-за +6 allowed_claims; lean-toolchain, lakefile,
                    lake-manifest, release_commit — без изменений)
live checkers     : 107 (было 101; +6 core-checker'ов)
live claims       : 107
solver cores      : 12  (было 7; +5: iterate, krawczyk-nstep, affine,
                    oettli-batch, fm-step; refinement — kernel, отдельно)
solver theorems   : 8   (без изменений: контракты перепривязаны, не размножены)
proof modules     : 53  (было 45; +8 тест-модулей слайсов)
full suite        : Ran 3360 tests — OK (skipped=4; было 3156)
  lake build IntvalpyKernel : success (18442 jobs)
  manifest --check          : current (exit 0)
  docs --check              : current (exit 0)
  git diff --check          : exit 0
Windows proof     : DEFERRED UNTIL LEVEL 4 (без изменений с D7)
Level 3           : DECLARED_SCOPED (без изменений)
Level 4           : NOT DECLARED
```

## 2. Карта слайсов и verdicts

| Slice | Содержание | Commit | Verdict |
|---|---|---|---|
| WP-L4-0 | boundary inventory (8 контрактов, legacy, CI) | 4c09dbd | inventory done |
| 1 | Collatz k-step лемма + helper + 15 тестов + CI | 230caa7 | AUDIT_CLEAN |
| 2 | регистрация k-step ядра (84-й theorem, 102-й checker) | 3f36929 | AUDIT_CLEAN |
| 3 | привязка preconditioning-контракта (canonical x=v,k=1) | 1f5ce7a | AUDIT_CLEAN |
| 4 | Krawczyk n-step лемма + helper + 13 тестов + CI | 117033a | AUDIT_CLEAN |
| 5 | регистрация n-step ядра (85-й, 103-й) | ca9de75 | AUDIT_CLEAN |
| 6 | аффинная лемма nesting + helper + 15 тестов (несводимость к линейной доказана разбором) | e76f74d | AUDIT_CLEAN |
| 7 | регистрация аффинного ядра (86-й, 104-й) | 91756ac | AUDIT_CLEAN |
| 8 | привязка Krawczyk-контракта (canonical M=0, gating) | 44bac42 | AUDIT_CLEAN |
| 9 | Oettli batch-лемма + helper + 15 тестов + CI | 5e496c2 | AUDIT_CLEAN |
| 10 | регистрация batch-ядра (87-й, 105-й) | 8dbdca5 | AUDIT_CLEAN |
| 11 | привязка Oettli-контракта (синглтон, kind-независимость доказана) | 6e043ea | AUDIT_CLEAN |
| 12 | регистрация FM step-soundness (88-й, 106-й; лемма предсуществовала) | 7248a69 | AUDIT_CLEAN |
| 13 | привязка Rohn-контракта (первый combined шаг, gating) | 697beb5 | AUDIT_CLEAN |
| 14 | refinement-монотонность hull + helper + 15 тестов + CI | c205a4d | AUDIT_CLEAN |
| 15 | регистрация refinement-ядра (89-й, 107-й, kernel-неймспейс) | b855d69 | AUDIT_CLEAN |
| 16 | привязка subdivision-контракта (history chain, slack-gating измерен) | 32e1e7b | AUDIT_CLEAN |
| 17 | привязка Jansson-контракта (batch feasible точек, без circularity) | 0d59f39 | AUDIT_CLEAN |
| 18 | привязка обоих formal AE контрактов (in-memory core-сертификат) | eca5a2c | AUDIT_CLEAN |
| 19 | WP-L4-2 hardening: missing-base тесты (8/8), linkage-data tamper-тесты, r==0 gate (найден измерением, а не умозрительно) | a0d6187 | AUDIT_CLEAN |
| 20 | legacy inventory (P1=20/P2=15/H=79) + tripwire-тест (53-й модуль) | c6b7cb2 | AUDIT_CLEAN |
| 21 | generic dispatcher `build_theorem_contract` (маппинг 1:1 механически проверен) | 3f3ce16 | AUDIT_CLEAN |
| 22 | единая точка входа `theorem_contract_for` + встройка в proof_pipeline | a812df2 | AUDIT_CLEAN |

P0/P1/P2 findings: отсутствуют во всех slice-аудитах. INFO-находки:
несводимость аффинного случая к линейному (slice 6), kind-независимость
Oettli-линковки (slice 11), skip-on-slack для history (slice 16, измерен),
r==0 gate (slice 19, измерен), subdivision claim-алиас (slice 22).

## 3. Что WP-L4-1 закрыл и чего НЕ закрыл

Закрыто (scoped, machine-checked + перепроверено):
- 6 новых ядер с checker'ами в trusted base, все narrow-аудиты чистые;
- все 8 solver-контрактов привязаны к ядрам (canonical/derived linkage);
- proof pipeline идёт через диспетчер;
- legacy-инвентарь + tripwire против тихих расширений.

НЕ закрыто (честно, по плану LEVEL4_PLAN):
- WP-L4-2 instantiation в живые API — только proof_pipeline; остальные 7
  семейств — через builders (нужно отдельное API-решение);
- WP-L4-3 (expressions/forms), WP-L4-4 (end-to-end pipeline);
- WP-L4-5 (cross-platform evidence; Windows — на финализации Level 4);
- WP-L4-6 (docs + Level 4 completion audit);
- strict GATE-3 (BLOCKER), strict GATE-4/GATE-5 (NOT PASSED) — без изменений;
- external hypotheses всех 8 контрактов — на месте, сужены только
  механические части (записано послайсно).

## 4. RAG-индекс: бэклог закрыт

MCP-сервер падал с slice 9 (connection closed, затем неймспейс убран из
каталога), переиндексация шла мимо. В рамках настоящего обзора выполнена
полная `--reset`-пересборка напрямую через `tools/rag_ingest.py`
(бэкап `.rag/chroma` → `/tmp/opencode/rag_chroma_backup`, EXIT=0):

```text
files/chunks: total_in_collection 6302, files_skipped 10
spot-check : 'affine_iteration_nsteps' и 'cell_points_batch_linkage'
             находятся (test/registry/proof_carrying)
```

## 5. Следующие шаги (по приоритету)

1. Slice 23+: встраивание контрактов в остальные живые пути — ТОЛЬКО
   отдельным API-решением (меняет возвращаемые типы).
2. WP-L4-3/4: expressions/forms, end-to-end pipeline.
3. WP-L4-5: cross-platform evidence (Windows — на финализации Level 4).
4. WP-L4-6: docs + Level 4 completion audit → только затем вопрос формулировки.

## 6. Verdict

```text
WP_L4_1_SCOPED_CORPUS_READY
AUDIT_CLEAN (все 22 slice-аудита; P0/P1/P2 отсутствуют)
Level 4 : NOT DECLARED
Windows : DEFERRED UNTIL LEVEL 4
```

Настоящий обзор — сводка, не новый аудит доказательств и не governance-решение.
Manifest, freeze-tag, `library_sha256`, Level 3 closure-документы — без изменений.
