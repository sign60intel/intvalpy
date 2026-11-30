# AUDIT70 — узкий аудит P2/GAP-04 (CI coverage proof job)

Дата аудита: 2026-11-30 (старт `2026-11-30T09:57:56+07:00`).
Файл untracked; коммит/push/переключение веток не выполнялись.

---

## 1. Commit range и дата

```text
fix_commit   = 501f0405609a278589bc82aed7d88c6a4c30f2b8
parent_commit = 0400cc6640af789b1411c031acf4c8a89af72f42
subject      = Expand proof job coverage to all kernel slice checkers
author date  = 2026-11-30T09:52:59+07:00
range        = HEAD^..HEAD (один коммит)
```

Закрываемый finding: P2/GAP-04 из `GAP_AUDIT_FINAL01_REPORT.md` —
`.github/workflows/proof.yml` гонял только 19 модулей WP-2 и не запускал
checker-тесты срезов WP-3…WP-6.

---

## 2. Идентичность и изоляция ревьюера

- Ревьюер: **fresh-context subagent того же harness (OpenCode)**, модель
  **Big Pickle (GLM-4.6 stealth)**, provider `opencode`, model ID `big-pickle`.
- Дата: 2026-11-30; общий history с implementer фикса отсутствует
  (субагент запущен с пустым контекстом, получил только cauldron-инструкцию
  и перечисленные ниже артефакты).
- Выданные входные артефакты: `NARROW_AUDIT_SCHEME.md` (прочитан полностью,
  273 строки), `GAP_AUDIT_FINAL01_REPORT.md` (207 строк),
  `proofs/WP8_INPUT_PACKAGE.md` (125 строк), сам diff `HEAD^..HEAD`,
  `.github/workflows/proof.yml`, `.github/workflows/tests.yml`,
  `test/test_proof_ci_workflow_contract.py`, `LEVEL3_SCOPED_COMPLETION_ADR.md`,
  `proofs/README.md`, `proofs/manage_theorem_manifest.py`,
  `proofs/theorem_manifest.json`, `proofs/theorem_registry.json`,
  `proofs/toolchain.json`, `CURRENT_DESC.md` (только как журнал),
  установленный wheel в `/tmp/opencode/intvalpy-venv`, исходный корень через
  `INTVALPY_SOURCE_ROOT=/home/serg/WORK/intvalpy`.
- **Явная оговорка:** это технический replay узкого диффа тем же классом
  harness. Он **не закрывает F-05**, не является human/different-model review
  и **не является WP-8 completion review**.

---

## 3. Команды, exit-коды и счётчики

Все Python-команды выполнены из `/tmp/opencode` через
`/tmp/opencode/intvalpy-venv/bin/python` с
`INTVALPY_SOURCE_ROOT=/home/serg/WORK/intvalpy`,
`PYTHONPATH=/home/serg/WORK/intvalpy/test`, `MPLBACKEND=Agg`
(кроме `--check` с `--root` на временной копии и мутаций).

| # | Команда (сокращённо) | Exit | Результат / счётчик |
|---|---|---:|---|
| 1 | `date -Iseconds` | 0 | `2026-11-30T09:57:56+07:00` |
| 2 | `git rev-parse HEAD` | 0 | `501f0405609a278589bc82aed7d88c6a4c30f2b8` |
| 3 | `git rev-parse HEAD^` | 0 | `0400cc6640af789b1411c031acf4c8a89af72f42` |
| 4 | `git log -1 --format='%H%n%P%n%ad%n%s' --date=iso-strict` | 0 | родитель `0400cc6…`, `2026-11-30T09:52:59+07:00`, subject как выше |
| 5 | `git diff --stat HEAD^..HEAD` | 0 | 4 файла, **96 insertions / 5 deletions** |
| 6 | `git diff --numstat HEAD^..HEAD` | 0 | `proof.yml 32/1`, `ADR 2/2`, `README 3/2`, `contract test 59/0` |
| 7 | `git diff --name-status HEAD^..HEAD` | 0 | ровно 4 файла, все `M`, без добавлений/удалений |
| 8 | `git diff --check HEAD^..HEAD` | 0 | пусто |
| 9 | `git status --short --untracked-files=no` | 0 | пусто (tracked-дерево чистое) |
| 10 | `git ls-files \| grep -E '(^|/)build/\|interval_arithmetics\.cpp' \|\| true` | 0 | совпадений нет (grep вернул 1), отслеживаемых build-артефактов нет |
| 11 | `ls -ld build interval_arithmetics.cpp` | 1 | оба отсутствуют; `proofs/.lake/build` — ignored-кэш от `2026-11-27`, в diff не входит |
| 12 | AST/regex-сверка `PROOF_MODULES` и workflow | 0 | `45` vs `45`, уникальных `45`, **composition и order равны**; группы `19 + 11 + 6 + 9 = 45` |
| 13 | grep-проверки `proof.yml` | 0 | matrix `ubuntu/windows/macos`; `python -W ignore -m unittest` — **1**; `run:` — **8**, `shell: bash` — **8**; `continue-on-error:`/`  if:`/`pytest` — **0/0/0**; `build_stage5_reference.sh` и `INTVALPY_STAGE5_REFERENCE_LIBRARY` — в `proof.yml` **нет**, в `tests.yml` **есть** |
| 14 | `python -m unittest test_proof_ci_workflow_contract` | 0 | **Ran 14 tests … OK** |
| 15 | `python -W ignore -m unittest <45 модулей из proof.yml>` (первая попытка, без array expansion в zsh) | 1 | аудиторская опечатка: zsh не разбил строку, импортировано одно составное имя; в исходниках изменений нет |
| 16 | та же команда с `MODS=(…)` / `"${MODS[@]}"` | 0 | `MODS_COUNT=45`; **Ran 1273 tests in 9.355s — OK (skipped=3)** |
| 17 | тот же suite с `-v` + `grep -i skipped` | 0 | skip'ы: `test_extracted_endpoints_pass_the_stage5_certificate_checker`, `test_binding_is_not_presented_as_a_verified_artifact`, `test_extracted_endpoints_match_pure_reference` — все с причиной `Stage 5 reference library has not been built`; других skip/failure нет |
| 18 | `python /home/serg/WORK/intvalpy/proofs/manage_theorem_manifest.py --check` | 0 | `theorem manifest is current: …/theorem_manifest.json` |
| 19 | `python /home/serg/WORK/intvalpy/doc/generate_proof_specs.py --check` | 0 | `generated document is current: …/doc/src/proof_specs.rst` |
| 20 | `grep -n '501f040' CURRENT_DESC.md` | 0 | запись о коммите на строках 10307–10319 |
| 21 | Мутации M1–M6 (+M4b/M4c) в `/tmp/opencode/audit70-mutations/` | см. §4/N4 | M1/M2/M3/M4b/M5/M6 — ожидаемые отказы; M4/M4c — INFO NA-01 |

---

## 4. Результаты N1–N6

### N1. Один diff и чистое дерево — PASS

`HEAD` и `HEAD^` совпадают с заданными; ровно один коммит, `96+/5-`,
`git diff --check` чистый, tracked-Working tree чистый. В коммит вошли только
четыре разрешённых файла. `build/` и `interval_arithmetics.cpp` в дереве/индексе
отсутствуют. `proofs/.lake/build/` — давний ignored Lean-кэш (2026-11-27), не
результат этого коммита и не артефакт аудита. Untracked документы
(`GAP_LEVEL3_PLAN.md`, `NARROW_AUDIT_SCHEME.md`,
`GAP_AUDIT_FINAL01_REPORT.md`, `proofs/WP8_INPUT_PACKAGE.md`,
`CURRENT_DESC.md`) в коммит не включены, не изменялись.

### N2. Workflow-контракт proof job'а — PASS

- matrix без изменений: `ubuntu-latest`, `windows-latest`, `macos-latest`,
  `fail-fast: false`.
- Ровно один `python -W ignore -m unittest` (command 13), `pytest` отсутствует.
- 45 уникальных модулей в порядке появления: 19 WP-2 (строки 97–115),
  11 WP-3 `test_binary64_*` (116–126), 6 WP-4/WP-6 (5 `*_witness_*` +
  `test_rational_witness_role`, 127–132), 9 WP-5 `test_stage5_*` (133–141).
  Последний модуль без завершающего `\`.
- До unittest сохранены: `manage_theorem_manifest.py --check` (line 63),
  pinned Lean toolchain (65–72), `lake build IntvalpyKernel` (77),
  `generate_proof_specs.py --check` (82); порядок зафиксирован контракт-тестом.
- `shell: bash` на всех 8 `run:`-шагах; `continue-on-error:` и `  if:` отсутствуют.
- `build_stage5_reference.sh` / `INTVALPY_STAGE5_REFERENCE_LIBRARY` в `proof.yml`
  отсутствуют и остаются в Ubuntu-only `tests.yml` (проверено контракт-тестом
  и отдельным grep).
- Комментарий `proof.yml:84–88` объясняет clang/`.so`-pin и ожидаемые skip'ы.
- Локальный replay не выдаётся за remote CI-лог.

### N3. Контракт-тест workflow'а — PASS с INFO (NA-01)

- `PROOF_MODULES` (45, уникальных 45) совпадает со списком workflow **по составу
  и порядку** (независимая сверка AST + regex, command 12).
- `test_proof_modules_are_explicit:183–186` проверяет все модули с `\` и последний
  без `\`.
- Добавлены `test_kernel_slice_checker_tests_are_in_the_job` (шесть ключевых
  WP-3/WP-4/WP-5/WP-6 модулей) и
  `test_native_stage5_library_stays_in_the_ubuntu_job` (native build остался в
  `tests.yml`).
- Старые тесты не ослаблены: в контракт-тесте **0 deletions**, только 59 insertions
  и один комментарий; все 14 тестов зелёные.
- Негативные мутации: удаление модуля из workflow, второй unittest и перенос
  native build в `proof.yml` ломают контракт (M1/M2/M3). Уточнение по мутации
  `PROOF_MODULES` — см. NA-01.

### N4. Replay на зафиксированном wheel — PASS

Все счётчики совпали с ожидаемыми: `14 OK`, `1273 OK (skipped=3)`, оба `--check`
exit 0. Три skip'а — только Stage 5 native-attestation ветки без `.so`
(причина `Stage 5 reference library has not been built`). Никаких других
skip/failure. Any P0/P1/P2 по существу replay не обнаружено.

Отрицательные мутации запускались **только в `/tmp/opencode/audit70-mutations/`**
(копии `proof.yml`, `tests.yml`, `build_wheels.yml` и контракт-теста; для
manifest — минимальная копия `proofs/` без `.lake`):

| Мутация | Ожидание | Факт |
|---|---|---|
| M1: удалить `test_sqrt_rational_witness_enclosure_core` из workflow | FAIL `test_proof_modules_are_explicit` | `Ran 14 … FAILED (failures=2)`, exit 1 (доп. FAIL ключевого slice-теста) |
| M2: добавить второй `python -W ignore -m unittest` | FAIL `test_there_is_one_unittest_invocation` | `2 != 1`, `FAILED (failures=1)`, exit 1 |
| M3: перенести `bash proofs/build_stage5_reference.sh` в `proof.yml` | FAIL native-тест | `build_stage5_reference.sh unexpectedly found`, `FAILED (failures=1)`, exit 1 |
| M4: удалить модуль из `PROOF_MODULES` без workflow | по §5 FAIL | **OK** — см. NA-01 |
| M4b: добавить модуль в `PROOF_MODULES` без workflow | FAIL | `FAILED (failures=3)`, exit 1 |
| M4c: переставить два элемента в `PROOF_MODULES` | (строгость порядка) **OK** — см. NA-01 |
| M5: `status` manifest → `verified` | `--check` FAIL | `theorem manifest is stale or missing`, exit 1 |
| M6: добавить `verified` в `theorem_id` registry | `--check` FAIL | exit 1 (валидатор `_validate_theorem` запрещает `verified` в ID) |

Исходные файлы репозитория при мутациях не менялись.

### N5. Честность формулировок — PASS

В diff нет заявлений, что cross-platform proof job уже запускался (remote логов
нет), что F-04/C6, F-05, C10/D6 закрыты, что strict GATE-3/4/5 пройдены, что
scoped C3/C4/C5 стали strict CLOSED, что Level 3 объявлен или что нативные
Stage 5 проверки выполнены в кросс-платформенном job'е. Наоборот: комментарий
`proof.yml:84–88` прямо говорит про skip'ы без `.so`; `proofs/README.md`
уточняет, что `Stage1Scope.lean` не в lake-roots и не компилируется; ADR
помечает два ID как `theorem_id`. В добавленных строках diff'а нет слова
`verified`. Untracked `GAP_AUDIT_FINAL01_REPORT.md` и `WP8_INPUT_PACKAGE.md`
фиксируют 1273 OK как локальный replay и ожидают узкий аудит, а не remote-run.

### N6. Governance — PASS

- manifest остаётся `"stage": "stage6"`, `"status": "declared"` (83 theorem,
  81 proof_file); freeze fingerprint
  `04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031` без
  изменений; `release_commit` toolchain `611c117…` без изменений.
- `ORACLE_NON_CLAIMS` из installed wheel: ровно **5**
  (`cython_conformance`, `compiled_binary64_conformance`,
  `verified_kernel_implementation`, `full_binary64_coverage`,
  `out_of_range_enclosure`).
- Живая граница: 10 inherited excluded claims и 2 scope-токена
  (`legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path`,
  `other_transcendental_paths_are_outside_machine_checked_kernel_scope`);
  девять WP-6 spec-local токенов в незатронутых diff'ом файлах.
- ID с `verified` в registry/manifest нет; `git diff --name-status` подтверждает,
  что manifest/registry/toolchain/freeze-tag/Lean-файлы вообще не трогались.
- `CURRENT_DESC.md` содержит запись о fix-коммите (10306–10319); настоящий
  отчёт создаётся untracked, не коммитится.

---

## 5. Findings

### NA-01

```text
Finding ID: NA-01
Severity: INFO
Check: N3 / NARROW_AUDIT_SCHEME §5
Artifact: test/test_proof_ci_workflow_contract.py:179-186; /tmp-копии m4 и m4c
Evidence: мутация удаления 'test_binary64_zero_subnormal_core' из PROOF_MODULES
          → "Ran 14 tests … OK", exit 0; перестановка первых двух элементов
          → "Ran 14 tests … OK", exit 0; добавление модуля (m4b)
          → "FAILED (failures=3)", exit 1. Независимая сверка AST+regex
          подтверждает, что на зафиксированном коммите PROOF_MODULES
          совпадает с workflow по составу и порядку (45/45).
Problem: контракт проверяет только включённость workflow ⊇ PROOF_MODULES,
         а не равенство списков; §5 схемы ожидает FAIL при любом изменении
         PROOF_MODULES без workflow, но удаление/перестановка проходит.
Why it matters: будущая правка может одновременно сузить workflow и список
         ожидания, т.е. тихо уменьшить покрытие без падения контракта.
         На текущем коммите GAP-04 закрыт: все 45 модулей запускаются,
         опасные мутации workflow ловятся (M1/M2/M3).
Closure action: отдельным последующим коммитом заменить цикл inclusions
         на явное `assertEqual(tuple(parsed_workflow_modules), PROOF_MODULES)`;
         в рамках этого узкого аудита исправление не требуется.
Confidence: high
```

Иных P0/P1/P2/INFO-находок по существу диффа нет.

---

## 6. Verdict

```text
AUDIT_CLEAN_WITH_INFO
P0: 0
P1: 0
P2: 0
INFO: 1 (NA-01)
GAP-04/P2: FIX ACCEPTED in the narrow sense (45 module coverage in proof.yml)
```

`AUDIT_CLEAN_WITH_INFO` означает только «этот узкий diff принят», **не**
«Level 3 готов» и не «remote proof job зелёный».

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
- Отчёт untracked; push и коммит не выполнялись.
