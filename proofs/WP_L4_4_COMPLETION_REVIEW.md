# WP-L4-4 — completion review (end-to-end pipeline)

Дата: 2026-12-01.
Тип: сводный технический review WP-L4-4 (slices 29–30; цепочка существовала,
slices закрыли недоказанные связки).
Это НЕ Level 4 completion audit и НЕ независимый review. Каждый slice имеет
собственный narrow audit с verdict `AUDIT_CLEAN` (P0/P1/P2 отсутствуют).

## 1. Pinned snapshot

```text
baseline WP-L4-4  : f5f0de2 (WP-L4-3 completion review)
HEAD              : настоящий коммит (настоящий обзор + DoD-отметка)
manifest stage    : stage6 / scoped_only (без изменений за WP-L4-4)
theorems          : 89 (без изменений: новых Lean-теорем нет)
proof files       : 81 (без изменений)
allowed claims    : 84 (без изменений)
fingerprint       : без изменений
live checkers     : 107 (без изменений: новых checker'ов нет)
proof modules     : 57 → 59 (center linkage + excluded families)
full suite        : Ran 3407 tests — OK (skipped=4; было 3398 на WP-L4-3)
Windows           : DEFERRED UNTIL LEVEL 4 FINALIZATION (без изменений)
```

## 2. Состав WP-L4-4 (что сделано)

Цепочка inclusion → centered form → Krawczyk existence → theorem contract →
final certificate (builder `end_to_end_pipeline_certificate` + checker
`check_end_to_end_pipeline_proof`) существовала до WP-L4-4. Slices закрыли
два недоказанных места и оформили excluded-границу:

| Slice | Содержание | Коммит |
|---|---|---|
| 29 | Center linkage: центр form-стадии vs центр solver-стадии (дыра доказана пробой: spliced foreign-center принимался); stale-версия стадии запинена | 94a7d52 |
| 30 | Excluded-маркировка legacy-семейств тремя устоявшимися токенами + fail-closed доступ к полям стадий (дыра: чужеродная стадия роняла checker с KeyError вместо отказа) | 9125108 |

## 3. Verdict по exit-критериям WP-L4-4

Из `LEVEL4_PLAN.md §5 WP-L4-4`:

1. **"Соединить цепочку expression inclusion → DAG form → Krawczyk/solver
   theorem → theorem contract → final certificate"** — ДА.
   Builder + независимый checker; каждая стадия перепроверяется своим
   checker'ом; контракт привязан к solver-стадии base-полями
   (`test_four_stages_are_linked_in_order`,
   `test_tampered_contract_base_link_is_rejected`).
2. **"Перепроверять согласованность DAG/box/centers/Jacobian"** — ДА, все четыре:
   DAG-digest (stages 0–1), box-digest (stages 0–1–2), center-linkage
   form↔solver (slice 29, exact-равенство во float-пространстве с
   correct-rounding обоснованием), Jacobian enclosure form ⊆ solver.
   Подмены каждого ловятся поименно
   (`test_swapped_form_stage_is_rejected_by_dag_digest`,
   `test_tampered_box_digest_is_rejected`,
   `test_foreign_center_stage_is_rejected`, enclosure-тесты).
3. **"Запретить устаревшее или foreign звено, даже если локальный checker
   проходит"** — ДА. Claim-mismatch + перепрогон всех стадий + digest-связки +
   center + fail-closed доступ (slice 30: чужеродная форма сертификата
   вместо отказа роняла checker — исправлено). Stale checker-version и
   stale inputs-hash/digest запинены на уровне pipeline.
4. **"Явно разметить LP/FE hull, floating-point LP, legacy PSS/PPS и heuristic
   enumeration как excluded"** — ДА в честном объёме: три устоявшихся токена
   дословно (`lp_solver_verification`, `correctness_of_lp_fe_solver`,
   `correctness_of_the_legacy_pss_pps_implementation`) в pipeline
   excluded_claims; живых Rohn/Hansen-объектов как стадий pipeline —
   отказ (тесты на реальных объектах); plain legacy-вектора — вне dispatch.
   Отдельного токена «heuristic enumeration» в базе нет и не выдуман:
   у heuristic-перебора нет claim-поверхности (инвентарь WP-L4-2 §5 N).
5. **"Сгенерировать proof_specs.rst из живых spec-фактов + --check"** — ДА,
   доказано делом дважды: смена спеки в slices 29 и 30 роняла generated-docs
   тесты, документ регенерирован штатным генератором (+1 и +4/−1 строк),
   `--check` зелёный.

## 4. Что WP-L4-4 НЕ делает (границы)

- Композиция pipeline — НЕ Lean-теорема (registry ID нет; это checker-enforced
  связка Lean-backed и checker-backed стадий). Стадии опираются на ядра
  WP-L4-1/3; сам факт связки machine-checked Lean-доказательства не имеет
  и не заявляет.
- Стадии фиксированы: только centered form (slope/bicentric — не звенья),
  только Krawczyk existence (Newton — не звено; Hansen-Sengupta — явно
  witness-only и отвергается как звено тестом).
- НЕ меняет Lean/registry/toolchain/manifest/status/stage; НЕ закрывает
  strict-гейты, НЕ возвращает Windows, НЕ объявляет Level 4.
- Legacy-нумерика (PSS/PPS) не запускалась (в репо нет исполняющих вызовов);
  граница — на уровне типа + токены, честно зафиксировано в аудите slice 30.

## 5. Verdict

```text
WP_L4_4_SCOPED_DONE
AUDIT_CLEAN (P0/P1/P2 отсутствуют во всех slice-аудитах 29–30)
```

Следующий рубеж по плану — WP-L4-5 finalization (Windows-возврат + 3-ОС
evidence на финальном SHA; триггер: exit WP-L4-4 + явное разрешение
владельца) и WP-L4-6 completion audit. Level 4 не объявляется.
