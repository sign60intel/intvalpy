# D8 — Strict closure of F-04/C6 on three-OS evidence

Дата: 2026-12-06.
Статус: `ACCEPTED (EXPLICIT_USER_DECISION)` (2026-12-06).

## 1. Предлагаемое решение владельца

Принять зелёный authenticated 3-ОС proof job на pinned HEAD как достаточный
для **strict** закрытия пары `F-04/C6`:

```text
D8                    : ACCEPTED (EXPLICIT_USER_DECISION)
F-04                  : OPEN → CLOSED_BY_D8
C6 strict             : CLOSED_BY_D7 (таблица) / OPEN (§10) → CLOSED_BY_D8
C6 scoped             : CLOSED_BY_D7 (история, без изменений)
D7                    : условие выполнено (Windows возвращён и зелёный);
                        2-ОС приёмка поглощена более сильным 3-ОС evidence
GATE-5 strict         : NOT PASSED (без изменений — критерий требует
                        также strict C5 и C9, они OPEN по дизайну)
GATE-5 scoped         : PASSED (без изменений)
Level 3 / Level 4     : НЕ ОБЪЯВЛЯЮТСЯ настоящей записью
```

`D8` — волевое решение владельца проекта, не результат независимого review
и не новое machine-checked доказательство. Основание — только remote логи
ниже; локальный replay как evidence не используется.

## 2. Evidence, на котором принимается D8

```text
SHA           : 0dfe4c70e4688c4b1de7f1a5bd451f9a3f104312
subject       : WP-7 F-04/C6: evidence on pinned HEAD 5993b46 with doc sync
remote        : https://github.com/sign60intel/intvalpy.git (личный fork)
origin/master : не тронут

Tests         : https://github.com/sign60intel/intvalpy/actions/runs/47610087400
                completed / success (headSha == 0dfe4c7)

Proof         : https://github.com/sign60intel/intvalpy/actions/runs/47610087399
                completed / success (headSha == 0dfe4c7)
                ubuntu-latest : job 145957532669, success
                windows-latest: job 145957532842, success
                macos-latest  : job 145957532901, success

Полная привязка: proofs/WP-7_F04_C6_EVIDENCE_5993B46.md (runs на 5993b46,
родителя 0dfe4c7) + настоящий runs на самом 0dfe4c7.
```

Оба запуска — push-события на зафиксированном коммите, не
`workflow_dispatch` без привязки. Proof job содержит: manifest `--check`,
pinned Lean toolchain, `lake build IntvalpyKernel`, docs `--check`,
65 proof-модулей в ровно 1 `unittest`-invocation, запрет
`continue-on-error`/`if:`/`pytest` (контракт зелёный в CI).

## 3. Что именно закрывается

```text
F-04    : CLOSED_BY_D8 (реальный remote 3-ОС proof job на pinned HEAD)
C6 strict: CLOSED_BY_D8 (тот же evidence; cross-platform = 3 ОС)
C6 scoped: CLOSED_BY_D7 (история двухплатформенной приёмки, не трогается)
D7      : условие «до финализации Level 4» выполнено: Windows возвращён
          в матрицу (slice 31), 3-ОС green run 2 (46776259919), deferral
          помечен SUPERSEDED; 2-ОС приёмка поглощена настоящим 3-ОС
          evidence, а не отменена задним числом
```

Настоящая запись устраняет внутреннее противоречие
`SCOPED_COMPLETION_RECORD.md`: таблица §4 (§107) значила C6 strict как
`CLOSED_BY_D7`, а §10 — как `OPEN`. После D8: scoped = `CLOSED_BY_D7`
(история), strict = `CLOSED_BY_D8` (3-ОС).

## 4. Что D8 НЕ делает

- не меняет `proofs/theorem_manifest.json`, `toolchain.json`, freeze-tag;
- не помечает ни один ID как `verified`;
- не добавляет и не расширяет allowed claims или non-claims;
- не меняет `library_sha256`, ADR или attested Stage 5 artifact;
- не закрывает C5 strict (нужен WP-9), C9 strict (scope-токены постоянны),
  C3/C4 strict;
- не переводит GATE-5 strict в PASSED (критерий `C5, C9, C6, F-04 закрыты`
  требует strict C5 и C9 — они OPEN по дизайну, см. WP-5/WP-6 reviews);
- не переводит GATE-3 strict из `BLOCKER`;
- не является completion audit;
- не объявляет Level 3 или Level 4;
- не даёт права на push без разрешения владельца (D1-политика в силе).

## 5. Правки, применяемые при акцепте (тем же коммитом)

```text
proofs/D8_F04_C6_STRICT_CLOSURE_RECORD.md : PROPOSED → ACCEPTED (настоящий файл)
proofs/SCOPED_COMPLETION_RECORD.md        : §1 строка F-04/C6 → CLOSED_BY_D8;
                                            §4 таблица C6 strict → CLOSED_BY_D8;
                                            примечание под таблицей → D8;
                                            §6/§7 формулировки → D8;
                                            новый §12 D8 amendment
GAP_LEVEL3_PLAN.md                        : WP-7 статус → DONE (F-04/C6 strict
                                            closed by D8; GATE-5 strict NOT PASSED)
GATE5_SCOPED_RECORD.md                    : не трогается (исторический scoped record)
```

Manifest stage/status/claims, Lean-код, toolchain, tests, workflow —
без изменений (governance-коммит).
