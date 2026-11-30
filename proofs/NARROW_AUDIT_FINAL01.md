# NARROW_AUDIT_FINAL01 — сводка двух узких аудитов P2/NA-01

Дата: 2026-11-30.

Файл untracked; коммит/push/переключение веток и изменение исходников не
выполнялись. Это **сводка** уже существующих отчётов, а не новый аудит:

- `proofs/NARROW_AUDIT01_REPORT.md` — Muse Spark 1.3 Contributor;
- `proofs/NARROW_AUDIT02_REPORT.md` — DeepSeek V4 Pro.

Оба отчёта проверяли одну и ту же серию fix-коммитов `501f040` / `b391242` по
схеме `NARROW_AUDIT_SCHEME.md` (273 строки, редакция 2026-11-30).

---

## 1. Что проверялось

```text
0400cc6  Accept scoped Level 3 completion ADR
501f040  Expand proof job coverage to all kernel slice checkers
b391242  Enforce exact proof workflow module list   (HEAD)
```

Закрываемые finding'и:

1. **P2/GAP-04** из `GAP_AUDIT_FINAL01_REPORT.md`: `proof.yml` гонял только
   19 старых модулей WP-2 и не запускал checker-тесты WP-3…WP-6;
2. **NA-01 (INFO)** из `proofs/AUDIT70_P2_CI_COVERAGE_REPORT.md`: контракт
   проверял включённость `workflow ⊇ PROOF_MODULES`, но не равенство;
3. сопутствующие INFO-правки: пометка `theorem_id` в
   `LEVEL3_SCOPED_COMPLETION_ADR.md` и уточнение `Stage1Scope.lean` в
   `proofs/README.md`.

Разрешённая граница `NARROW_AUDIT_SCHEME.md §3` соблюдена обоими аудиторами:

```text
.github/workflows/proof.yml
test/test_proof_ci_workflow_contract.py
LEVEL3_SCOPED_COMPLETION_ADR.md
proofs/README.md
```

Governance/Lean/`intvalpy/**`/`doc/**`, freeze-tag, toolchain pin,
`ORACLE_NON_CLAIMS`, `excluded_claims`, non-claims и ID с `verified` не тронуты.

---

## 2. Ревьюеры и изоляция

| Отчёт | Модель | Provider | Изоляция | Статус для F-05 |
|---|---|---|---|---|
| `NARROW_AUDIT01_REPORT.md` | Muse Spark 1.3 Contributor (`muse-spark-1.3-contributor`) | `opencode-go` | тот же harness/сессия, общий history с implementer, fresh-context subagent не запускался | технический replay; F-05 не закрывает |
| `NARROW_AUDIT02_REPORT.md` | DeepSeek V4 Pro (`deepseek-v4-pro`) | `opencode-go` | тот же harness/сессия, общий history с implementer, fresh-context subagent не запускался | технический replay; F-05 не закрывает |

Оба отчёта прямо зафиксировали: они **не** human/different-model review в смысле
F-05, **не** WP-8 completion review и не заменяют authenticated remote proof-run.

Тот факт, что использованы две разные модели, повышает ценность независимой
перепроверки диффа, но не меняет обязательного условия F-05: нужен review без
общего контекста с implementer либо явное решение D5.

---

## 3. Совпадающие результаты N1–N6

| Проверка | NARROW_AUDIT01 | NARROW_AUDIT02 | Сводка |
|---|---|---|---|
| N1 — один diff / чистое дерево | PASS | PASS с INFO NA-02 | `HEAD=b391242`, `HEAD^=501f040`, tracked-дерево чисто, `git diff --check` чистый, build-артефактов нет |
| N2 — workflow-контракт proof job | PASS | PASS | matrix 3 ОС, один unittest, 45 уникальных модулей, pinned Lean/`--check`/`lake build` до suite, `shell: bash`, нет `continue-on-error:`/`  if:`/`pytest`, native build только в `tests.yml` |
| N3 — контракт-тест | PASS | PASS | `PROOF_MODULES` совпадает с workflow по составу и порядку; точное `assertEqual`; slice-тест и native-тест на месте; старые negative-тесты не ослаблены |
| N4 — replay на installed wheel | PASS | PASS | `14 OK`, `1273 OK (skipped=3)`, оба `--check` exit 0; skip-ы только Stage 5 native-attestation без `.so` |
| N5 — честность формулировок | PASS | PASS | нет заявлений о remote job, закрытии F-04/F-05/C10/D6, strict GATE, Level 3 или native-проверках в cross-platform job |
| N6 — governance | PASS | PASS | manifest `stage6`/`declared`, fingerprint `04da84aa…`, `ORACLE_NON_CLAIMS` = 5, 83 theorem ID без `verified`, excluded claims не изменены |

Оба аудитора независимо воспроизвели мутации:

- удаление модуля из workflow → `test_proof_modules_are_explicit` FAIL;
- второй `python -W ignore -m unittest` → `test_there_is_one_unittest_invocation` FAIL;
- перенос `build_stage5_reference.sh` в `proof.yml` →
  `test_native_stage5_library_stays_in_the_ubuntu_job` FAIL;
- удаление или перестановка элемента `PROOF_MODULES` →
  `test_proof_modules_are_explicit` FAIL (NA-01 закрыт);
- смена `status` на `verified` → `--check` FAIL;
- `theorem_id` с `verified` → validator reject.

Временные мутационные копии создавались только под `/tmp/opencode` и удалялись;
репозиторий не модифицировался.

---

## 4. Ключевые счётчики

```text
HEAD                         : b3912425299fe6c25deffaec19e913fd54c364b7
parent                       : 501f0405609a278589bc82aed7d88c6a4c30f2b8
комбинированный диапазон     : 0400cc6..HEAD, ровно 4 разрешённых файла
fix-дифф HEAD^..HEAD         : 1 файл, 22 insertions / 16 deletions
уникальных модулей в proof   : 45 = 19 WP-2 + 11 WP-3 + 6 WP-4/WP-6 + 9 WP-5
unittest invocation          : ровно 1
run:/shell: bash             : 8/8
test_proof_ci_workflow_contract : Ran 14 tests … OK
45 модулей                   : Ran 1273 tests … OK (skipped=3)
manifest --check             : exit 0
specs --check                : exit 0
origin/master                : cb1f73f… (b391242/501f040 не пушились)
```

Три skip-а имеют одну и ту же причину у обоих аудиторов:

```text
Stage 5 reference library has not been built
```

Это ожидаемые Stage 5 native-attestation ветки; cross-platform proof job
намеренно не собирает `.so`, привязанную к Ubuntu clang.

---

## 5. Расхождение между отчётами: NA-02

Единственное расхождение — процедурная формулировка N1.

- `NARROW_AUDIT01_REPORT.md`: счёл диапазон `0400cc6..HEAD` набором
  разрешённых файлов и не заносит finding; verdict `AUDIT_CLEAN`, INFO = 0.
- `NARROW_AUDIT02_REPORT.md`: обратил внимание, что схема говорит «один
  fix-коммит / один diff parent..fix», а фактически P2/GAP-04 закрыт **двумя**
  коммитами (`501f040` и `b391242`); занёс **NA-02 (INFO)** и вынес verdict
  `AUDIT_CLEAN_WITH_INFO`.

`NA-02` не является дефектом diff'а: оба коммита находятся внутри разрешённой
границы, каждый уже принят своим узким аудитом (`AUDIT70` и `AUDIT71`), а
счётчики и governance-проверки совпадают. Рекомендуемое закрытие — зафиксировать
в трассируемости, что серия «основной fix + производный INFO-fix» допустима как
два узких коммита. Изменять код не требуется.

---

## 6. Итоговый вердикт

```text
CONSOLIDATED_NARROW_AUDIT_RESULT: ACCEPTED_IN_NARROW_SENSE
P0: 0
P1: 0
P2: 0
INFO: 0 в NARROW_AUDIT01; 1 в NARROW_AUDIT02 (NA-02, трассируемость)
GAP-04/P2: FIX ACCEPTED (501f040 + b391242)
NA-01:     CLOSED (b391242)
F-04/C6:   OPEN
F-05:      OPEN (оба отчёта — технический replay с общим history)
C10/D6:    OPEN
Strict GATE-3: BLOCKER
Strict GATE-4/GATE-5: NOT PASSED
Level 3:   NOT DECLARED
```

Оба аудитора подтвердили корректность узкого diff'а. Ни один из них не даёт
права формулировать «Level 3 готов», считать remote proof job зелёным или
закрывать F-05.

---

## 7. Использование в WP-8

Этот файл добавляется в package inputs как сводное подтверждение технической
корректности P2/NA-01. Для F-05 по-прежнему требуется отдельный review:

- human-ревьюер, либо
- модель с другим model ID/version и отсутствием общего history с implementer,
  либо
- явное решение D5 по уже задокументированному `AUDIT03`.

Настоящая сводка не проводит completion review и не заменяет
`COMPLETION_REVIEW_SCHEME.md` / `proofs/COMPLETION_REVIEW_MODEL_REPORT.md`.
