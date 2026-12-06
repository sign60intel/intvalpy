# SCOPED COMPLETION RECORD — текущая зафиксированная граница

Дата: 2026-11-30, дополнено 2026-12-01 (D7, GATE-5, D6),
дополнено 2026-12-06 (D8: strict F-04/C6 на 3-ОС evidence).
D6-коммит 1171aa5 и тег stage6-scoped-only-freeze запушены владельцем в personal.

Это сводный документ текущего состояния. Он не является новым аудитом и не
заменяет финальный completion audit. F-04/C6 закрыт отдельным решением D8
на трёхплатформенном authenticated evidence (§12; scoped history — D7, §8);
D6 применён отдельным решением (§9). Level 3 не объявляется. Остальные
открытые пункты перечислены ниже.

---

## 1. Текущий статус

```text
D1                    : DEFERRED_NO_OWNER_AUTH
D5                    : ACCEPTED (EXPLICIT_USER_DECISION)
F-05                  : CLOSED_BY_D5
WP-8                  : ACCEPTED by D5 override
Completion dry-run    : DRYRUN_SCOPED_WITH_F04_OPEN
D7                    : ACCEPTED (EXPLICIT_USER_DECISION)
F-04 / C6             : CLOSED_BY_D8 (3-OS strict; scoped history: CLOSED_BY_D7, §8; D8: §12)
D6                    : ACCEPTED (EXPLICIT_USER_DECISION)
C10 / D6              : CLOSED_BY_D6
GATE-3 strict         : BLOCKER
GATE-4 strict         : NOT PASSED
GATE-5 scoped         : PASSED (proofs/GATE5_SCOPED_RECORD.md)
GATE-5 strict         : NOT PASSED
Completion audit      : SCOPED_PASS (proofs/COMPLETION_AUDIT_C1_C10_FINAL.md)
Level 3 wording       : DECLARED_SCOPED (proofs/LEVEL3_SCOPED_WORDING_DECISION.md)
Level 3 strict        : NOT CLAIMED
manifest              : "stage": "stage6", "status": "scoped_only"
origin/master         : cb1f73fc7b3a5b46f19edd489afad4e3ea8f2151
personal/master       : de62a13 (tag stage6-scoped-only-freeze → 1171aa5, без изменений)
```

D5 закрывает только F-05/WP-8 как явное пользовательское решение. Это не
human/different-model review и не переклассификация старых отчётов в независимые.

Dry-run другой модели, но того же harness (`opencode-go/deepseek-v4-pro`) —
технический replay. Он не переоткрывает F-05 и не закрывает F-04.

---

## 2. Pinned snapshot

```text
HEAD        : b3912425299fe6c25deffaec19e913fd54c364b7
subject     : Enforce exact proof workflow module list
parent      : 501f0405609a278589bc82aed7d88c6a4c30f2b8
grandparent : 0400cc6640af789b1411c031acf4c8a89af72f42
tracked tree: clean
build artifacts: absent
```

Все WP-8/D5/dry-run артефакты остаются untracked. План требует финальный
proof-run на коммите, зафиксированном **после WP-8**; если эти артефакты будут
когда-либо закоммичены, потребуется отдельное решение о re-pin и повтор локальных
проверок на новом commit hash.

---

## 3. Входные артефакты

Ключевые документы, на которых основана запись:

```text
GAP_AUDIT_SCHEME.md
GAP_LEVEL3_PLAN.md
COMPLETION_REVIEW_SCHEME.md
GAP_AUDIT_FINAL01_REPORT.md
proofs/AUDIT69_SCOPED_READINESS_REVIEW.md
proofs/AUDIT70_P2_CI_COVERAGE_REPORT.md
proofs/AUDIT71_NA01_CONTRACT_REPORT.md
proofs/NARROW_AUDIT01_REPORT.md
proofs/NARROW_AUDIT02_REPORT.md
proofs/NARROW_AUDIT_FINAL01.md
proofs/COMPLETION_REVIEW_MODEL_REPORT.md          (same-model replay)
proofs/COMPLETION_AUDIT_DRYRUN_F04_OPEN.md        (DeepSeek V4 Pro / OpenCode Go)
proofs/D5_F05_CLOSURE_RECORD.md
proofs/WP7_PENDING_REMOTE_RUN.md
proofs/WP9_D6_DRAFT.md
proofs/WP8_INPUT_PACKAGE.md
LEVEL3_SCOPED_COMPLETION_ADR.md
LEVEL3_WP6_EXTERNAL_HYPOTHESES_ADR.md
proofs/theorem_manifest.json
proofs/theorem_registry.json
proofs/toolchain.json
.github/workflows/proof.yml
.github/workflows/tests.yml
test/test_proof_ci_workflow_contract.py
intvalpy/kernel/proof_carrying.py
CURRENT_DESC.md                                   (журнал, не доказательство)
```

---

## 4. C1–C10: scoped и strict

| ID | Краткое содержание | scoped | strict |
|---|---|---|---|
| C1 | Формальная модель `IR`/`KR`, `empty`/`NaI`/decorations | `CLOSED` | `CLOSED` |
| C2 | Machine-checked арифметика и inclusion laws | `CLOSED` | `CLOSED` |
| C3 | Outward rounding и элементарные функции | `SCOPED_SATISFIED` | `PARTIAL` |
| C4 | Executable binary64/IEEE-754 модель | `SCOPED_SATISFIED` | `OPEN` |
| C5 | Conformance реального compiled ядра | `SCOPED_SATISFIED` | `OPEN` |
| C6 | Реальный cross-platform CI proof job | `CLOSED_BY_D7` | `CLOSED_BY_D8` |
| C7 | Manifest и generated docs `--check` | `CLOSED` | `CLOSED` |
| C8 | Отсутствие project-specific axioms | `CLOSED` | `CLOSED` |
| C9 | External hypotheses сняты или сужены | `CLOSED` как scoped WP-6 exit record | `OPEN` при strict GATE-3 `BLOCKER` |
| C10 | Новая граница зафиксирована в manifest/docs | `CLOSED_BY_D9` | `CLOSED` (delta-аудит §13 на границе D9) |

Scoped-удовлетворение C3/C4/C5 **не** превращается в strict `CLOSED`.
C9 `CLOSED` только в рамках scoped WP-6 exit record.
C6 `CLOSED_BY_D7` scoped — двухплатформенная приёмка (Ubuntu+macOS) до финализации
Level 4; это не утверждение о трёх ОС и не проверенность Windows. C6 strict —
`CLOSED_BY_D8` (§12, 3-ОС evidence на pinned HEAD).

---

## 5. Подтверждённые machine-checked счётчики

```text
Lean                     : pinned 4.36.0 (rev без изменений)
lake build IntvalpyKernel: exit 0 (Proof CI, 3 ОС, run 47620541994);
                           локальный lake недоступен
manifest --check         : exit 0
docs --check             : exit 0
theorems                 : 94
proof files              : 87
allowed bound claims     : 89
fingerprint sha256       : 8ffc50899155793d46c4374e52bb286bf518f33295a4b9e90fe2f0a817ebb60d
axioms                   : Classical.choice, propext, quot.sound
forbidden                : нет sorry/admit/unsafe/+native
live scope tokens        : ровно 2
global excluded claims   : ровно 10
WP-6 spec-local claims   : ровно 9
ORACLE_NON_CLAIMS        : ровно 5
ID с verified            : нет
toolchain / fingerprint  : изменены D9 (новые roots/claims; mathlib rev тот же)
governance freeze-tag    : stage6-scoped-only-freeze → 3df9087 (запушен в personal)
live checkers / claims   : 112 / 112
```

Boundary/probes, подтверждённые dry-run:

```text
subclass-подмены dict/list/tuple/str/int/bool/float : отвергнуты до digest/facts
новые integer-поля                                  : type(x) is int
unknown proof.inputs поля                           : игнорируются
is_certified                                        : не влияет на решение checker'а
attestation                                         : вне proof.inputs и требует реально загруженный .so
```

Workflow contract:

```text
matrix OS                : ubuntu-latest, macos-latest
                           (windows-latest deferred until Level 4, D7)
уникальных модулей       : 45 = 19 WP-2 + 11 WP-3 + 6 WP-4/WP-6 + 9 WP-5
unittest invocation      : ровно 1
contract test            : Ran 14 tests … OK
suite                    : Ran 1273 tests … OK (skipped=3)
skip cause               : только Stage 5 native-attestation без .so
native Stage 5 library   : только в Ubuntu-only tests.yml
запрещённые continue-on-error / "  if:" / pytest : отсутствуют
```

Локальный replay является техническим evidence. Он **не** заменяет authenticated
push и remote cross-platform proof-логи для F-04.

---

## 6. Что остаётся открытым и в каком порядке закрывается

```text
1. D1 — authenticated push выполнен владельцем (personal/master 1171aa5, tag запушен)
2. WP-7 — реальный remote proof-run на зафиксированном commit, логи Ubuntu+macOS (D7)
3. GATE-5 — scoped record выполнен: proofs/GATE5_SCOPED_RECORD.md
4. WP-9 / D6 — применён: `stage6` / `scoped_only`, proofs/D6_SCOPED_ONLY_RECORD.md
5. Completion audit — выполнен: proofs/COMPLETION_AUDIT_C1_C10_FINAL.md (SCOPED_PASS)
6. Level 3 scoped wording — разрешена: proofs/LEVEL3_SCOPED_WORDING_DECISION.md
```

Текущее состояние:

- F-04/C6 закрыт D8 (3-ОС strict; scoped history: D7, две платформы, до Level 4);
- C10/D6 закрыт D6 как scoped/governance переход;
- GATE-5 scoped PASSED, GATE-5 strict остаётся NOT PASSED;
- Completion audit SCOPED_PASS;
- Level 3 scoped wording DECLARED (strict NOT CLAIMED, Windows deferred);
- manifest: `"stage": "stage6"`, `"status": "scoped_only"`.

---

## 7. Ограничения этого документа

Настоящая запись:

- GATE-5 scoped записан отдельным отчётом, не этим документом;
- не считает локальный replay remote-логами;
- F-04/C6 закрыт отдельным решением D8 (§12; scoped history — D7, §8), не этим документом;
- D6 применён отдельной записью (§9), не этим документом;
- completion audit выполнен отдельным отчётом (§10), не этим документом;
- Level 3 wording разрешена отдельной записью (§11), не этим документом;
- не использует D5 как доказательство независимости review;
- не даёт права на push без разрешения владельца.

Текущая формулировка результата:

```text
machine-checked kernel подтверждён в scoped sense,
F-05 закрыта волевым решением D5,
F-04/C6 закрыт волевым решением D8 (3-ОС strict; scoped history — D7),
GATE-5 scoped PASSED,
C10/D6 закрыт волевым решением D6 (scoped_only, stage6),
Completion audit SCOPED_PASS,
Level 3 scoped wording DECLARED (strict NOT CLAIMED).
```

---

## 8. D7 amendment (2026-12-01)

Полная запись: `proofs/D7_TWO_PLATFORM_EVIDENCE.md`.

Пользователь явно принял двухплатформенный authenticated proof как достаточный
для `F-04/C6` вплоть до финализации Level 4. Этот раздел имеет приоритет над
более ранними формулировками «логи трёх ОС» в §§1, 4, 5, 6.

```text
D7                    : ACCEPTED (EXPLICIT_USER_DECISION)
F-04 / C6             : CLOSED_BY_D7
SHA                   : 2db62bd9f06f159739e0897cedfc0937bd5a6e09
Proof run             : 46552385437 (ubuntu-latest + macos-latest, success)
Tests run             : 46552380834 (3176 OK, library c4b4a2dd...)
Windows proof         : DEFERRED UNTIL LEVEL 4
GATE-5 scoped         : PASSED (proofs/GATE5_SCOPED_RECORD.md)
GATE-5 strict         : NOT PASSED
C10 / D6              : было OPEN на момент D7; закрыто D6 (§9)
Level 3               : NOT DECLARED
manifest              : было "stage6"/"declared"; после D6 — "stage6"/"scoped_only"
```

D7 не является completion audit, не меняет manifest, не помечает ID как
`verified`, не расширяет claims/non-claims и не объявляет Level 3. D6 принят
отдельно (§9). `library_sha256`, toolchain и proof-диджесты остаются замороженными.

---

## 9. D6 amendment (2026-12-01)

Полная запись: `proofs/D6_SCOPED_ONLY_RECORD.md`.

Пользователь явно выбрал `SCOPED_ONLY` и уточнил точные значения:

```text
D6                    : ACCEPTED (EXPLICIT_USER_DECISION)
stage                 : stage6 (без изменений)
status                : declared → scoped_only
freeze-tag            : stage6-rational-boundary-freeze → stage6-scoped-only-freeze
fingerprint           : 04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031 (без изменений)
C10 / D6              : CLOSED_BY_D6
claim scope delta     : none
verified IDs added    : нет
GATE-5 scoped         : PASSED
GATE-5 strict         : NOT PASSED
Completion audit      : SCOPED_PASS (proofs/COMPLETION_AUDIT_C1_C10_FINAL.md)
Level 3               : NOT DECLARED (формулировка — отдельным решением)
```

D6 меняет только governance-статус и локальный freeze-tag. Он не добавляет
`verified`, не расширяет claims/non-claims, не трогает Lean-код, toolchain,
proof-диджесты, `library_sha256`, ADR и attested Stage 5 artifact. Manifest
остаётся `stage6`; `scoped_only` **не** означает «Level 3 завершён».

---

## 10. Completion audit (2026-12-01)

Полная запись: `proofs/COMPLETION_AUDIT_C1_C10_FINAL.md`.

```text
Verdict               : COMPLETION_AUDIT_SCOPED_PASS
GATE-5 scoped         : PASSED (подтверждён)
GATE-5 strict         : NOT PASSED
GATE-3 strict         : BLOCKER
C6 scoped             : CLOSED_BY_D7
C6 strict             : OPEN (Windows deferred until Level 4)
C10 scoped            : CLOSED_BY_D6
C10 strict            : CLOSED (подтверждено настоящим аудитом)
P0/P1/P2              : отсутствуют (INFO-01…INFO-04 — трассируемость)
Level 3               : NOT DECLARED (wording — отдельным решением владельца)
manifest              : "stage": "stage6", "status": "scoped_only"
```

Аудит не меняет manifest, не добавляет `verified`, не расширяет
claims/non-claims, не трогает Lean/toolchain/`library_sha256`, не делает
Windows проверенным.

---

## 11. Level 3 wording (2026-12-01)

Полная запись: `proofs/LEVEL3_SCOPED_WORDING_DECISION.md`.

```text
decision          : ACCEPTED (EXPLICIT_USER_DECISION)
wording           : «Level 3 реализован machine-checked kernel в заявленном объёме»
scope             : SCOPED ONLY
Level 3 status    : DECLARED_SCOPED
strict Level 3    : NOT CLAIMED
manifest          : "stage": "stage6", "status": "scoped_only" (без изменений)
```

Разрешена только scoped-формулировка в заявленном объёме (§§2–3 решения).
Strict conformance, три ОС, Windows, снятие GATE-3 BLOCKER и Level 4 —
не заявлены и остаются отдельными работами.

---

## 12. D8 amendment (2026-12-06)

Полная запись: `proofs/D8_F04_C6_STRICT_CLOSURE_RECORD.md`.

Пользователь явно принял зелёный authenticated 3-ОС proof job на pinned HEAD
как достаточный для strict закрытия пары `F-04/C6`:

```text
D8                    : ACCEPTED (EXPLICIT_USER_DECISION)
F-04                  : CLOSED_BY_D8
C6 scoped             : CLOSED_BY_D7 (история, без изменений)
C6 strict             : CLOSED_BY_D8
SHA                   : 0dfe4c70e4688c4b1de7f1a5bd451f9a3f104312
Proof run             : 47610087399 (ubuntu + windows + macos, success)
Tests run             : 47610087400 (success)
D7                    : условие выполнено (Windows возвращён и зелёный);
                        2-ОС приёмка поглощена 3-ОС evidence
GATE-5 scoped         : PASSED (без изменений)
GATE-5 strict         : NOT PASSED (критерий требует также strict C5 и C9)
Level 3 / Level 4     : НЕ ОБЪЯВЛЯЮТСЯ
manifest              : "stage6"/"scoped_only" (без изменений)
```

Настоящий раздел устраняет противоречие между таблицей §4 (C6 strict как
`CLOSED_BY_D7`) и §10 (C6 strict `OPEN`): scoped остаётся `CLOSED_BY_D7`,
strict становится `CLOSED_BY_D8`. D8 не меняет manifest, не добавляет
`verified`, не расширяет claims/non-claims, не закрывает C5/C9 strict,
не переводит GATE-5 strict в PASSED и не является completion audit.

---

## 13. D9 amendment + delta completion audit (2026-12-06)

Полные записи: `proofs/D9_NEW_FROZEN_BOUNDARY_RECORD.md`,
`proofs/COMPLETION_AUDIT_C1_C10_DELTA_D9.md`.

Граница уплыла от freeze `1171aa5` (+11 теорем, claims 78 → 89, fingerprint
`04da84aa… → 8ffc5089…`). Владелец явно принял новую frozen границу (D9):
тег `stage6-scoped-only-freeze` перенесён на `3df9087` и запушен в personal.
Delta-аудит новой границы:

```text
D9                    : ACCEPTED (EXPLICIT_USER_DECISION)
scope delta           : +11 теорем / +11 claims / 0 removed (проверено по diff)
manifest/docs --check : current (exit 0)
полный unittest       : Ran 3517 tests — OK (skipped=4)
proof-suite (65)      : Ran 1632 tests — OK (skipped=4), локальный cross-check
Proof CI (3df9087)    : success × 3 ОС (runs 47620542022 / 47620541994)
новые файлы: запрет  : нет sorry/admit/unsafe/axiom (grep)
новые теоремы         : только allowed axioms, external_hypotheses == []
C10 scoped            : CLOSED_BY_D9
C10 strict            : CLOSED (настоящим delta-аудитом на границе D9)
Level 3 / Level 4     : НЕ ОБЪЯВЛЯЮТСЯ; re-подтверждение scoped Level 3
                        wording на новой границе — отдельным решением
```
