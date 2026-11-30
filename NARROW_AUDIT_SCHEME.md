# NARROW_AUDIT_SCHEME — схема узкого аудита после fix-коммита

Дата: 2026-11-30.

Эта схема задаёт порядок **узкого аудита** одного подготовленного fix-коммита.
Она применяется к правкам P2/GAP-04 из `GAP_AUDIT_FINAL01_REPORT.md`:
расширение proof-suite в `.github/workflows/proof.yml`, обновление
`test/test_proof_ci_workflow_contract.py` и сопутствующие INFO-правки.

Узкий аудит — не Gap audit (`GAP_AUDIT_SCHEME.md`), не WP-8 completion review
(`proofs/WP8_INPUT_PACKAGE.md`) и не completion audit. Он отвечает только на
вопрос: **можно ли принять этот конкретный diff как корректное закрытие
конкретного finding'а**.

Документ untracked; коммит и push аудитор не выполняет.

---

## 0. Триггер

Узкий аудит начинается **только после отдельного fix-коммита**. Подготовленные,
но не закоммиченные правки входом аудита не являются: auditor фиксирует
`git rev-parse HEAD` и `git rev-parse HEAD^`, проверяет, что рабочее дерево по
отслеживаемым файлам чисто, и анализирует один diff.

Текущее состояние на дату схемы: P2-фикс подготовлен, но **не закоммичен**;
поэтому узкий аудит ещё не запускался.

---

## 1. Входные материалы

Аудитор получает:

1. `fix_commit` и `parent_commit`, один `git diff parent..fix`;
2. `GAP_AUDIT_FINAL01_REPORT.md` — finding, который закрывается;
3. `GAP_LEVEL3_PLAN.md` и `GAP_AUDIT_SCHEME.md` — план и общие правила;
4. `proofs/WP8_INPUT_PACKAGE.md` — текущий package inputs;
5. затронутые файлы целиком: workflow, контракт-тест, docs/plan/ADR;
6. установленный wheel в `/tmp/opencode/intvalpy-venv` и исходный корень
   через `INTVALPY_SOURCE_ROOT`;
7. journal `CURRENT_DESC.md` — как журнал, не как доказательство.

Все команды и счётчики в отчёте привязываются к `fix_commit`.

---

## 2. Изоляция аудитора

Fresh-context subagent того же harness допустим как **технический replay** узкого
диффа. Он не считается human/different-model review и не закрывает F-05.

В отчёте фиксируются:

- модель/человек, дата, способ изоляции;
- перечень выданных входных артефактов;
- явная оговорка: «этот аудит не закрывает F-05 и не является WP-8 review».

---

## 3. Разрешённая граница diff'а

Для текущего P2/GAP-04 фикса разрешены только:

```text
.github/workflows/proof.yml
test/test_proof_ci_workflow_contract.py
GAP_LEVEL3_PLAN.md                       (только INFO/счётчики/ссылки)
LEVEL3_SCOPED_COMPLETION_ADR.md          (только пометка theorem_id)
proofs/README.md                         (только формулировка Stage1Scope)
```

Запрещено без отдельного ADR и отдельного решения пользователя:

- менять `proofs/theorem_registry.json`, `theorem_manifest.json`,
  `toolchain.json`, `proofs/kernel/*.lean`;
- добавлять claim/theorem/checker, особенно с `verified` в ID;
- трогать freeze-tag, `ORACLE_NON_CLAIMS`, `excluded_claims`, non-claims;
- менять `status`/`stage` manifest;
- добавлять pushed/remote-артефакты или выдавать локальный replay за CI-лог.

Если diff выходит за границу — verdict `AUDIT_FAILED`, даже если тесты зелёные.

---

## 4. Обязательные проверки

### N1. Один diff и чистое дерево

```text
git rev-parse HEAD
git rev-parse HEAD^
git diff --stat HEAD^..HEAD
git diff --check
git status --short --untracked-files=no
```

Ожидается: один fix-коммит, `diff --check` чистый, tracked-дерево чистое,
build-артефактов (`build/`, `interval_arithmetics.cpp`) нет.

### N2. Workflow-контракт proof job'а

Проверить в `.github/workflows/proof.yml`:

1. matrix `ubuntu-latest`/`windows-latest`/`macos-latest` без изменений;
2. ровно один `python -W ignore -m unittest`;
3. 45 уникальных модулей в порядке появления в workflow:
   19 WP-2 + 11 WP-3 + 6 WP-4/WP-6 + 9 WP-5;
4. до unittest сохранены: `manage_theorem_manifest.py --check`, pinned Lean,
   `lake build IntvalpyKernel`, `generate_proof_specs.py --check`;
5. `shell: bash` на всех `run:`-шагах; нет `continue-on-error:` и `  if:`;
6. нет `pytest`;
7. нативная Stage 5 library **не** собирается в `proof.yml`;
   `proofs/build_stage5_reference.sh` и `INTVALPY_STAGE5_REFERENCE_LIBRARY`
   остаются только в Ubuntu-only `tests.yml`;
8. в workflow есть комментарий, объясняющий clang/`.so`-pin и ожидаемые skip'ы.

### N3. Контракт-тест workflow'а

В `test/test_proof_ci_workflow_contract.py` проверить:

- `PROOF_MODULES` совпадает со списком в `proof.yml` по составу и порядку;
- последний модуль проверяется без завершающего `\`;
- добавлены проверки наличия ключевых WP-3/WP-4/WP-5/WP-6 slice-модулей;
- добавлена проверка, что native build остался в `tests.yml`;
- старые negative/structure-тесты не ослаблены;
- тест падает при удалении модуля, добавлении второго unittest-вызова или
  переносе `build_stage5_reference.sh` в `proof.yml`.

### N4. Replay на зафиксированном wheel

Из `/tmp/opencode` против installed wheel:

```text
python -m unittest test_proof_ci_workflow_contract
python -m unittest <45 модулей из proof.yml>
python proofs/manage_theorem_manifest.py --check
python doc/generate_proof_specs.py --check
```

Ожидаемые счётчики для текущего фикса:

```text
test_proof_ci_workflow_contract: Ran 14 tests … OK
45 modules:                      Ran 1273 tests … OK (skipped=3)
manifest --check:                exit 0
specs --check:                   exit 0
```

Три skip-а допустимы только для Stage 5 native-attestation веток без `.so`.
Любой другой skip или failure — `AUDIT_FAILED`.

### N5. Честность формулировок

Проверить, что в diff'е и отчёте нет заявлений:

- что cross-platform proof job уже запускался (remote логов нет);
- что F-04/C6, F-05, C10/D6 закрыты;
- что strict GATE-3/GATE-4/GATE-5 пройдены;
- что scoped C3/C4/C5 стали strict CLOSED;
- что Level 3 объявлен;
- что нативные Stage 5 проверки выполнены в кросс-платформенном job'е.

### N6. Governance

- manifest остаётся `"stage": "stage6"`, `"status": "declared"`;
- freeze fingerprint прежний `04da84aa…`;
- `ORACLE_NON_CLAIMS` ровно пять;
- 10 inherited excluded claims и 9 WP-6 spec-local токенов не изменены;
- `CURRENT_DESC.md` содержит запись о fix-коммите, а audit-отчёт остаётся
  untracked.

---

## 5. Отрицательные тесты схемы

Аудитор обязан либо запустить, либо аргументированно воспроизвести мутации:

| Мутация | Ожидаемый результат |
|---|---|
| удалить один WP-3/WP-4/WP-5/WP-6 модуль из `proof.yml` | `test_proof_modules_are_explicit` FAIL |
| добавить второй `python -W ignore -m unittest` | `test_there_is_one_unittest_invocation` FAIL |
| перенести `build_stage5_reference.sh` в `proof.yml` | `test_native_stage5_library_stays_in_the_ubuntu_job` FAIL |
| изменить `PROOF_MODULES` без workflow | `test_proof_modules_are_explicit` FAIL |
| поменять `status` manifest | `--check` FAIL, N6 FAIL |
| добавить `verified` в новый ID | N3/N6 FAIL |

---

## 6. Severity и verdict

Severity те же, что в `GAP_AUDIT_SCHEME.md`:

- **P0** — overclaim или прямое нарушение границы: level 3 объявлен, checker
  доверяет solver-флагу, manifest/freeze/non-claims изменены скрыто;
- **P1** — fix не закрывает finding: тесты не воспроизводятся, контракт не
  ловит регрессию, workflow не покрывает slice;
- **P2** — методологическая неточность, способная стать overclaim;
- **INFO** — косметика/трассируемость.

Итоговый verdict только один из:

```text
AUDIT_CLEAN
AUDIT_CLEAN_WITH_INFO
AUDIT_FAILED
```

`AUDIT_CLEAN` означает не «Level 3 готов», а «этот узкий diff принят».
`AUDIT_FAILED` требует отдельного fix-коммита и повторного узкого аудита.

---

## 7. Формат finding

```text
Finding ID: NA-xx
Severity: P0 / P1 / P2 / INFO
Check: N1..N6
Artifact: path:line / workflow step / test / commit range
Evidence: exact command output or diff quote
Problem: почему fix не закрывает narrowing
Why it matters: какой overclaim или регрессия возникает
Closure action: минимальное действие
Confidence: high / medium / low
```

Если findings нет: `P0/P1/P2/INFO отсутствуют`.

---

## 8. Минимальный отчёт

Отчёт сохраняется untracked, например
`proofs/AUDIT70_P2_CI_COVERAGE_REPORT.md`, и содержит:

1. commit range и дату;
2. идентичность/изоляцию аудитора;
3. список команд с exit-кодами и счётчиками;
4. результаты N1–N6;
5. все findings;
6. verdict;
7. явную оговорку, что F-04/F-05/C10/D6 остаются OPEN, а Level 3 не объявлен.

---

## 9. Чего аудитор НЕ делает

- не коммитит, не переключает ветки, не делает push;
- не меняет исходники, тесты, docs и manifest;
- не запускает и не цитирует remote job как доказательство;
- не считает локальный replay закрытием F-04;
- не считает себя или fresh-context subagent'а WP-8 review;
- не переоткрывает scoped C3/C4/C5 и не переводит их в strict;
- не принимает D5/D6 за аудитора;
- не требует полного 3156-тестного suite вместо узких проверок.

---

## 10. Exit

После `AUDIT_CLEAN` или `AUDIT_CLEAN_WITH_INFO`:

1. fix-коммит считается принятым в узком смысле;
2. `GAP_AUDIT_FINAL01_REPORT.md` и `proofs/WP8_INPUT_PACKAGE.md` обновляются
   статусом `FIX ACCEPTED`;
3. F-04, F-05 и C10/D6 остаются OPEN;
4. WP-8 package остаётся подготовленным до явного D5/human review;
5. финальный remote proof-run выполняется только после WP-8 и только при новой
   авторизации D1.

Level 3 не объявляется до D6 manifest transition, закрытия F-04/F-05 и
положительного completion audit.
