# WP-L4-2 — completion review (instantiation + hardening)

Дата: 2026-12-01.
Тип: сводный технический review WP-L4-2 (slices 19–24 + legacy inventory).
Это НЕ Level 4 completion audit и НЕ независимый review. Каждый slice имеет
собственный narrow audit с verdict `AUDIT_CLEAN` (P0/P1/P2 отсутствуют).

## 1. Pinned snapshot

```text
baseline WP-L4-2  : 7cfcfaa (WP-L4-1 completion review, slices 0–22)
HEAD              : настоящий коммит (slice 24 + настоящий обзор)
manifest stage    : stage6 / scoped_only (без изменений за WP-L4-2)
theorems          : 89 (без изменений: новых Lean-теорем нет)
proof files       : 81 (без изменений)
allowed claims    : 84 (без изменений)
fingerprint       : без изменений
live checkers     : 107 (без изменений: новых checker'ов нет)
proof modules     : 52 → 54 (tripwire + instantiation suites)
full suite        : Ran 3371 tests — OK (skipped=4; было 3369 на slice 23)
Windows           : DEFERRED UNTIL LEVEL 4 FINALIZATION (без изменений)
```

## 2. Состав WP-L4-2 (что сделано)

| Slice | Содержание | Коммит |
|---|---|---|
| 19 | Hardening: missing-base 8/8, linkage-data tamper-тесты, r==0 gate (измерен) | a0d6187 |
| 20 | Legacy inventory (P1=20/P2=15/H=79) + tripwire-тест + аудит | c6b7cb2 |
| 21 | Generic dispatcher `build_theorem_contract` (маппинг 1:1) | 3f3ce16 |
| 22 | Единая точка `theorem_contract_for` + встройка в proof_pipeline | a812df2 |
| 23 | Живое доказательство: все 8 семейств через единую точку | caebfb0 |
| 24 | Completion gap-fillers: toolchain-tamper + Krawczyk missing-base (spec+аудит здесь же) | <коммит> |

## 3. Verdict по exit-критериям WP-L4-2

Из `LEVEL4_PLAN.md §5 WP-L4-2`:

1. **"Factories строят theorem contract из base proof"** — ДА.
   8 builders + диспетчер + единая точка; все 8 семейств инстанцируются
   из живых solver-результатов (`test_theorem_contract_instantiation`,
   9 тестов).
2. **"checker — единственная точка приёма"** — ДА.
   Все `is_certified` 8 семейств + контрактов + пайплайна — checker-backed
   properties (tripwire P1=20 пинает; конвертация в поле валит тест).
   Прямых вызовов checker'ов в обход нет (проверено перебором:
   единственная точка входа с проверкой — `check_certificate_by_trusted_base`).
3. **"solver не может выставить final flag без proof object"** — ДА.
   Missing-base тесты 8/8 (Preconditioning, Krawczyk, Oettli, Rohn, Jansson,
   Subdivision, FormalAE inner, FormalAE maximality); tampered-base rejected.
4. **Negative tests по списку плана** — ДА, все пункты:
   подмена theorem claim (8+ тестов), подмена base (tampered-base всюду),
   изменённые inputs (hash-тесты), несовместимая версия checker'а
   (`test_incompatible_base_checker_version`), несовместимый toolchain
   (`test_check_rejects_tampered_toolchain`, slice 24),
   external hypothesis за proof (tampered-external-hypotheses).
   Linkage-данные: tamper-тесты для свободных входов (slice 19, 6 шт).
5. **Legacy API compat** — ДА.
   Инвентарь P/H/N + tripwire против тихих расширений; hansen-sengupta
   явно witness-only (тест); Rohn LP-enclosure помечен вне proof;
   legacy PSS/PPS — plain returns (документировано).
6. **API-решение (открытый пункт из slice 23)** — ПРИНЯТО здесь:
   единая точка входа `theorem_contract_for` достаточна; новых
   result-полей, опциональных флагов и обёрток НЕ вводится.
   Основание: (а) все 8 семейств покрыты без смены сигнатур;
   (б) recompute-on-access в property был бы misleading и расточителен;
   (в) 7 новых wrapper-функций — это шум без новой семантики.
   Пересмотр — только при реальной потребности, отдельным slice.

## 4. Что WP-L4-2 НЕ делает (границы)

- НЕ меняет Lean/registry/toolchain/manifest/status/stage.
- НЕ встраивает контракты в вызовы остальных 7 живых семейств как
  возвращаемые значения (см. п.6: единый вход вместо этого).
- НЕ закрывает strict-гейты, НЕ возвращает Windows, НЕ объявляет Level 4.
- Поштучный data-flow аудит всех 79 H-классов — за рамками
  (критичные пути 8 семейств проверены).

## 5. Verdict

```text
WP_L4_2_SCOPED_DONE
AUDIT_CLEAN (P0/P1/P2 отсутствуют во всех slice-аудитах 19–24)
```

Следующий рубеж — WP-L4-3 (expressions/forms). Level 4 не объявляется.
