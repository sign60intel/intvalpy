# AUDIT71 — узкий аудит NA-01 (exact proof workflow module list)

Дата аудита: 2026-11-30 (старт `2026-11-30T10:24:33+07:00`, завершение
`2026-11-30T10:26:30+07:00`). Файл untracked; коммит/push/переключение веток
не выполнялись, pytest не запускался, wheel не пересобирался.

---

## 1. Commit range и дата

```text
fix_commit    = b3912425299fe6c25deffaec19e913fd54c364b7
parent_commit = 501f0405609a278589bc82aed7d88c6a4c30f2b8
subject       = Enforce exact proof workflow module list
author date   = 2026-11-30T10:23:11+07:00
range         = HEAD^..HEAD (один коммит)
```

Закрываемый finding: **NA-01 (INFO)** из
`proofs/AUDIT70_P2_CI_COVERAGE_REPORT.md` — контракт проверял включённость
workflow ⊇ `PROOF_MODULES`, но не равенство; удаление/перестановка элементов в
`PROOF_MODULES` без изменения workflow не падала.

---

## 2. Идентичность и изоляция ревьюера

- Ревьюер: **fresh-context subagent того же harness (OpenCode)**, модель
  **Big Pickle (GLM-4.6 stealth)**, provider `opencode`, model ID `big-pickle`.
- Дата: 2026-11-30. Общего history с implementer фикса нет: субагент запущен с
  пустым контекстом и получил только cauldron-инструкцию и перечисленные ниже
  входные артефакты.
- Выданные входные артефакты (прочитаны): `NARROW_AUDIT_SCHEME.md` (273 строки),
  `GAP_AUDIT_FINAL01_REPORT.md` (213 строк), `proofs/WP8_INPUT_PACKAGE.md`
  (133 строки), `proofs/AUDIT70_P2_CI_COVERAGE_REPORT.md` (244 строки),
  полный diff `501f040..b391242`, затронутый файл
  `test/test_proof_ci_workflow_contract.py` целиком (240 строк),
  `.github/workflows/proof.yml` и `.github/workflows/tests.yml`,
  `proofs/theorem_manifest.json`, `proofs/theorem_registry.json`,
  `proofs/toolchain.json`, `doc/src/proof_specs.rst`, `CURRENT_DESC.md`
  (только как журнал), установленный wheel в `/tmp/opencode/intvalpy-venv`
  и исходный корень через `INTVALPY_SOURCE_ROOT=/home/serg/WORK/intvalpy`.
- **Явная оговорка:** это технический replay узкого диффа fresh-context
  subagent'ом того же класса harness. Он **не закрывает F-05**, не является
  human/different-model review и **не является WP-8 completion review**.

---

## 3. Команды, exit-коды и счётчики

Все Python-команды N4 выполнены из `/tmp/opencode` через
`/tmp/opencode/intvalpy-venv/bin/python` с
`INTVALPY_SOURCE_ROOT=/home/serg/WORK/intvalpy`,
`PYTHONPATH=/home/serg/WORK/intvalpy/test`, `MPLBACKEND=Agg`.
Мутации выполнялись в копиях под `/tmp/opencode/audit71-mutations/`
(каталог удалён после проверок); репозиторий не модифицировался.

| # | Команда (сокращённо) | Exit | Результат / счётчик |
|---|---|---:|---|
| 1 | `date -Iseconds` | 0 | `2026-11-30T10:24:33+07:00` |
| 2 | `git rev-parse HEAD` | 0 | `b3912425299fe6c25deffaec19e913fd54c364b7` |
| 3 | `git rev-parse HEAD^` | 0 | `501f0405609a278589bc82aed7d88c6a4c30f2b8` |
| 4 | `git log -1 --format='%H%n%P%n%ad%n%s' --date=iso-strict` | 0 | родитель `501f040…`, `2026-11-30T10:23:11+07:00`, subject как выше |
| 5 | `git diff --stat HEAD^..HEAD` | 0 | **1 файл, 22 insertions / 16 deletions** |
| 6 | `git diff --numstat HEAD^..HEAD` | 0 | `test/test_proof_ci_workflow_contract.py 22/16` |
| 7 | `git diff --name-status HEAD^..HEAD` | 0 | ровно один файл, `M` |
| 8 | `git diff --check HEAD^..HEAD` | 0 | пусто |
| 9 | `git diff --check` | 0 | пусто |
| 10 | `git status --short --untracked-files=no` | 0 | пусто (tracked-дерево чистое) |
| 11 | `git ls-files \| grep -E '(^|/)build/\|interval_arithmetics\.cpp'` | 1 | совпадений нет; `build/` и `interval_arithmetics.cpp` в дереве отсутствуют |
| 12 | `git diff --quiet HEAD^..HEAD -- .github/workflows/proof.yml` | 0 | workflow в этом коммисте не менялся |
| 13 | `git diff --quiet HEAD^..HEAD -- proofs/theorem_registry.json proofs/theorem_manifest.json proofs/toolchain.json doc/src/proof_specs.rst intvalpy/kernel/stage5_regression_oracle.py` | 0 | governance-файлы не менялись |
| 14 | `git diff --quiet HEAD^..HEAD -- '*.lean' proofs/lakefile.toml proofs/lean-toolchain proofs/lake-manifest.json` | 0 | Lean-файлы не менялись |
| 15 | AST-сверка `PROOF_MODULES` + regex-парсер workflow | 0 | `45` vs `45`, уникальных `45`, **composition и order равны**; `19 + 11 + 6 + 9 = 45`; последний модуль без `\` |
| 16 | grep-проверки `proof.yml` | 0 | `python -W ignore -m unittest` — **1**; `run:` — **8**, `shell: bash` — **8**; `continue-on-error:`/`  if:`/`pytest` — **0/0/0**; matrix `ubuntu/windows/macos`; `build_stage5_reference.sh` и `INTVALPY_STAGE5_REFERENCE_LIBRARY` в `proof.yml` отсутствуют и есть в Ubuntu-only `tests.yml` (строки 38–46) |
| 17 | `python -m unittest test_proof_ci_workflow_contract` | 0 | **Ran 14 tests … OK** |
| 18 | `python -W ignore -m unittest -v <45 модулей из proof.yml>` | 0 | `MODULES_FROM_WORKFLOW=45`; **Ran 1273 tests in 9.626s … OK (skipped=3)** |
| 19 | тот же replay, фильтр skip-строк | 0 | skip'ы только: `test_extracted_endpoints_pass_the_stage5_certificate_checker`, `test_binding_is_not_presented_as_a_verified_artifact`, `test_extracted_endpoints_match_pure_reference` — все с причиной `Stage 5 reference library has not been built`; других skip/failure нет |
| 20 | `python /home/serg/WORK/intvalpy/proofs/manage_theorem_manifest.py --check` | 0 | `theorem manifest is current: …/theorem_manifest.json` |
| 21 | `python /home/serg/WORK/intvalpy/doc/generate_proof_specs.py --check` | 0 | `generated document is current: …/doc/src/proof_specs.rst` |
| 22 | `grep -n 'b391242' CURRENT_DESC.md` | 0 | запись о коммите на строках 10357–10363 |
| 23 | Мутации M1–M6 в `/tmp/opencode/audit71-mutations/` | см. §4/N3 | все семь запусков (включая baseline) завершились ожидаемо; временные копии удалены |

---

## 4. Результаты N1–N6

### N1. Один diff и чистое дерево — PASS

`HEAD`/`HEAD^` совпадают с заданными; один коммит, `22+/16-` в одном
отслеживаемом файле `test/test_proof_ci_workflow_contract.py`. Оба
`git diff --check` чистые, tracked-дерево чистое. Отслеживаемых build-артефактов
нет; `build/` и `interval_arithmetics.cpp` в дереве отсутствуют. Untracked
аудит-документы (в том числе `proofs/WP8_INPUT_PACKAGE.md` и настоящий отчёт)
в коммит не включены.

### N2. Workflow-контракт proof job'а — PASS

`.github/workflows/proof.yml` в `b391242` не менялся (command 12), поэтому все
инварианты `501f040`, принятые AUDIT70, сохранены:

- matrix `ubuntu-latest`/`windows-latest`/`macos-latest`, `fail-fast: false`;
- ровно один `python -W ignore -m unittest`, `pytest` отсутствует;
- 45 уникальных модулей в порядке появления: 19 WP-2 + 11 WP-3 +
  6 WP-4/WP-6 + 9 WP-5 (command 15), последний без завершающего `\`;
- до unittest сохранены `manage_theorem_manifest.py --check` (line 63),
  pinned Lean (65–72), `lake build IntvalpyKernel` (77),
  `generate_proof_specs.py --check` (82);
- `shell: bash` на всех 8 `run:`-шагах; `continue-on-error:` и `  if:` отсутствуют;
- `build_stage5_reference.sh` / `INTVALPY_STAGE5_REFERENCE_LIBRARY` остаются
  только в Ubuntu-only `tests.yml` (`runs-on: ubuntu-latest`, строки 38–46);
- комментарий `proof.yml:84–88` объясняет clang/`.so`-pin и ожидаемые skip'ы;
- локальный replay не выдаётся за remote CI-лог.

### N3. Контракт-тест workflow'а — PASS

Diff ровно один файл: добавлен helper `workflow_proof_modules(text)` (строки
69–83), `test_proof_modules_are_explicit` заменён на
`assertEqual(workflow_proof_modules(self.workflow_text), PROOF_MODULES)`
(196–199), `test_kernel_slice_checker_tests_are_in_the_job` использует
распарсенные `modules` (216–228). Добавленный комментарий явно ссылается на
NA-01.

- Helper парсит ровно 45 модулей, останавливается на последней строке без `\`
  и не захватывает следующий step; независимая AST+regex-сверка подтвердила
  точное совпадение с `PROOF_MODULES` по составу и порядку (command 15).
- Slice-тест проверяет шесть ключевых модулей через распарсенный список;
  ослабления нет, т.к. точный список дополнительно зафиксирован `assertEqual`.
- Старые negative/structure-тесты (`test_there_is_one_unittest_invocation`,
  `test_no_step_can_be_skipped`,
  `test_native_stage5_library_stays_in_the_ubuntu_job`, проверки порядка
  manifest/Lean/specs и matrix) в diff не изменены.

Мутации в `/tmp`-копиях (исходники репозитория не трогались):

| Мутация | Ожидание | Факт (exit / FAIL) |
|---|---|---|
| baseline (без мутаций) | OK | 0, `Ran 14 tests … OK` |
| M1: удалить модуль из `PROOF_MODULES` | FAIL NA-01 | 1, `FAIL: test_proof_modules_are_explicit` |
| M2: добавить лишний модуль в `PROOF_MODULES` | FAIL NA-01 | 1, `FAIL: test_proof_modules_are_explicit` |
| M3: переставить два элемента в `PROOF_MODULES` | FAIL NA-01 | 1, `FAIL: test_proof_modules_are_explicit` |
| M4: удалить модуль из workflow-текста | FAIL контракта | 1, `FAIL: test_proof_modules_are_explicit` |
| M5: добавить второй `python -W ignore -m unittest` | FAIL structure | 1, `FAIL: test_there_is_one_unittest_invocation` |
| M6: перенести `build_stage5_reference.sh` в `proof.yml` | FAIL native | 1, `FAIL: test_native_stage5_library_stays_in_the_ubuntu_job` |

Таким образом NA-01 закрыт: четыре целевые мутации (удаление/добавление/
перестановка в `PROOF_MODULES`, удаление из workflow) теперь ломают контракт.

### N4. Replay на зафиксированном wheel — PASS

Счётчики совпали с ожидаемыми: `14 OK`, `1273 OK (skipped=3)`, оба `--check`
exit 0. Три skip'а — только Stage 5 native-attestation ветки без `.so`
(причина `Stage 5 reference library has not been built`), что соответствует
clang/`.so`-pin и Ubuntu-only native job. Других skip/failure нет. P0/P1/P2
по существу replay не обнаружено.

### N5. Честность формулировок — PASS

Коммит имеет subject `Enforce exact proof workflow module list`; добавляемые
строки содержат только helper, `assertEqual`, использование helper в
slice-тесте и комментарий `NA-01 from AUDIT70`. В diff/commit message нет
заявлений о remote proof job, закрытии F-04/F-05/C10/D6, прохождении strict
GATE-3/4/5, strict C3/C4/C5, объявлении Level 3 или выполнении нативных
Stage 5 проверок в cross-platform job. Untracked
`GAP_AUDIT_FINAL01_REPORT.md`, `proofs/WP8_INPUT_PACKAGE.md` и
`CURRENT_DESC.md` фиксируют `b391242` как ожидающий узкого аудита, не как
remote-run или completion review.

### N6. Governance — PASS

- `proofs/theorem_manifest.json`: `"stage": "stage6"`, `"status": "declared"`;
  freeze fingerprint
  `04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031`
  без изменений; `release_commit` toolchain `611c117…` без изменений.
- `ORACLE_NON_CLAIMS` из installed wheel: ровно **5**
  (`cython_conformance`, `compiled_binary64_conformance`,
  `verified_kernel_implementation`, `full_binary64_coverage`,
  `out_of_range_enclosure`).
- `excluded_claims` в registry и spec-local токены в
  `doc/src/proof_specs.rst`, включая два live scope-токена
  (`legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path`,
  `other_transcendental_paths_are_outside_machine_checked_kernel_scope`),
  не изменены относительно родителя (command 13); ID с `verified` в registry
  новых нет.
- Manifest/registry/toolchain/freeze-tag/Lean-файлы в этом коммисте не
  трогались (commands 13–14); `CURRENT_DESC.md` содержит запись о `b391242`,
  настоящий отчёт создаётся untracked.

---

## 5. Findings

```text
P0/P1/P2/INFO отсутствуют
```

NA-01 (INFO, AUDIT70) закрыт этим diff'ом и подтверждён мутациями M1–M4.

---

## 6. Verdict

```text
AUDIT_CLEAN
P0: 0
P1: 0
P2: 0
INFO: 0
NA-01: CLOSED in the narrow sense
```

`AUDIT_CLEAN` означает только «этот узкий diff принят», **не** «Level 3 готов»
и не «remote proof job зелёный».

---

## 7. Оговорки

- F-04/C6, F-05 и C10/D6 остаются **OPEN**.
- Strict GATE-3 — `BLOCKER`; strict GATE-4/GATE-5 не пройдены; scoped C3/C4/C5
  не стали strict CLOSED.
- **Level 3 НЕ объявлен**; manifest остаётся `stage6`/`declared`.
- Настоящий аудит — технический replay fresh-context subagent'а того же
  harness; он **не закрывает F-05**, не является WP-8 completion review,
  не заменяет authenticated remote proof-run и не даёт права на формулировку
  «Level 3 реализован machine-checked kernel».
- Отчёт untracked; коммит/push/переключение веток, pytest и пересборка wheel
  не выполнялись; временные мутационные копии в `/tmp/opencode` удалены.
