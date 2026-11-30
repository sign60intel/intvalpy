# SCOPED COMPLETION RECORD — текущая зафиксированная граница

Дата: 2026-11-30.
Файл untracked; коммит/push/переключение веток и изменение tracked-файлов не выполнялись.

Это сводный документ текущего состояния. Он не является новым аудитом, не закрывает
F-04/C6, не применяет D6, не заменяет финальный completion audit и не объявляет
Level 3. Он фиксирует то, что уже подтверждено локально, и отдельно перечисляет
то, что остаётся открытым до появления authenticated push и remote proof-логов.

---

## 1. Текущий статус

```text
D1                    : DEFERRED_NO_OWNER_AUTH
D5                    : ACCEPTED (EXPLICIT_USER_DECISION)
F-05                  : CLOSED_BY_D5
WP-8                  : ACCEPTED by D5 override
Completion dry-run    : DRYRUN_SCOPED_WITH_F04_OPEN
F-04 / C6             : OPEN
C10 / D6              : OPEN
GATE-3 strict         : BLOCKER
GATE-4 strict         : NOT PASSED
GATE-5 strict         : NOT PASSED
Level 3               : NOT DECLARED
manifest              : "stage": "stage6", "status": "declared"
origin/master         : cb1f73fc7b3a5b46f19edd489afad4e3ea8f2151
push                  : НЕ ВЫПОЛНЯЛСЯ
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
| C6 | Реальный cross-platform CI proof job | `OPEN` | `OPEN` |
| C7 | Manifest и generated docs `--check` | `CLOSED` | `CLOSED` |
| C8 | Отсутствие project-specific axioms | `CLOSED` | `CLOSED` |
| C9 | External hypotheses сняты или сужены | `CLOSED` как scoped WP-6 exit record | `OPEN` при strict GATE-3 `BLOCKER` |
| C10 | Новая граница зафиксирована в manifest/docs | `OPEN` | `OPEN` |

Scoped-удовлетворение C3/C4/C5 **не** превращается в strict `CLOSED`.
C9 `CLOSED` только в рамках scoped WP-6 exit record.

---

## 5. Подтверждённые machine-checked счётчики

```text
Lean                     : pinned 4.36.0
lake build IntvalpyKernel: exit 0, 18442 jobs
manifest --check         : exit 0
docs --check             : exit 0
theorems                 : 83
proof files              : 81
allowed bound claims     : 78
fingerprint sha256       : 04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031
axioms                   : Classical.choice, propext, quot.sound
forbidden                : нет sorry/admit/unsafe/+native
live scope tokens        : ровно 2
global excluded claims   : ровно 10
WP-6 spec-local claims   : ровно 9
ORACLE_NON_CLAIMS        : ровно 5
ID с verified            : нет
freeze-tag / toolchain   : не изменены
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
matrix OS                : ubuntu-latest, windows-latest, macos-latest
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
1. D1 — новое разрешение владельца на authenticated push
2. WP-7 — реальный remote proof-run на зафиксированном commit, логи трёх ОС
3. GATE-5 — отдельная запись после закрытия C5/C9/C6/F-04
4. WP-9 — отдельное решение D6: target status, новый freeze-tag, docs, non-claims
5. Completion audit — финальный verdict по C1–C10
6. Только после этого — формулировка «Level 3 реализован machine-checked kernel…»
```

До выполнения этих шагов:

- F-04/C6 остаётся OPEN;
- C10/D6 остаётся OPEN;
- GATE-5 strict остаётся NOT PASSED;
- manifest остаётся `"stage": "stage6"`, `"status": "declared"`;
- Level 3 не объявляется.

---

## 7. Ограничения этого документа

Настоящая запись:

- не закрывает F-04/C6;
- не считает локальный replay remote-логами;
- не применяет D6 и не меняет manifest;
- не является финальным completion audit;
- не использует D5 как доказательство независимости review;
- не даёт права на push без разрешения владельца;
- не даёт права на формулировку «Level 3 готов».

Текущая формулировка результата:

```text
machine-checked kernel подтверждён в scoped sense,
F-05 закрыта волевым решением D5,
F-04/C6 и C10/D6 остаются открытыми,
Level 3 НЕ объявлен.
```
