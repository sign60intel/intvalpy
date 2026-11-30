# NARROW_AUDIT02 — независимый узкий аудит fix-коммита P2/GAP-04

Дата аудита: 2026-11-30.
Файл untracked; коммит/push/переключение веток/изменение исходников не выполнялись.

Аудит выполнен по схеме `NARROW_AUDIT_SCHEME.md` (273 строки, редакция 2026-11-30).
Закрываемый finding: **P2/GAP-04** из `GAP_AUDIT_FINAL01_REPORT.md` — расширение
proof-suite в `.github/workflows/proof.yml` (19 → 45 модулей) и обновление
`test/test_proof_ci_workflow_contract.py`, плюс сопутствующие INFO-правки
(ADR-пометка `theorem_id`, README-уточнение `Stage1Scope.lean`), и его
INFO-производная NA-01 (точное `assertEqual` списка модулей).

---

## 1. Commit range и дата

```text
fix_commit    = b3912425299fe6c25deffaec19e913fd54c364b7  (HEAD)
parent_commit = 501f0405609a278589bc82aed7d88c6a4c30f2b8
grandparent   = 0400cc6640af789b1411c031acf4c8a89af72f42
subjects:
  b391242  2026-11-30T10:23:11+07:00  Enforce exact proof workflow module list
  501f040  2026-11-30T09:52:59+07:00  Expand proof job coverage to all kernel slice checkers
  0400cc6  2026-11-30T01:02:03+07:00  Accept scoped Level 3 completion ADR
```

**Отклонение от §0/N1 схемы.** Схема ожидает «один fix-коммит» и «один diff
`parent..fix`». Фактически P2/GAP-04 закрывается **двумя** коммитами, образующими
комбинированный диапазон `0400cc6..HEAD`:

```text
git diff --name-status 0400cc6..HEAD
  M .github/workflows/proof.yml              (501f040: 33 insertions / 1 deletion)
  M LEVEL3_SCOPED_COMPLETION_ADR.md          (501f040: 2 / 2)
  M proofs/README.md                         (501f040: 3 / 2)
  M test/test_proof_ci_workflow_contract.py  (501f040: 59 / 0; b391242: 22 / 16)
```

Каждый коммит по отдельности уже принят узким аудитом (`501f040` → `AUDIT70`
`AUDIT_CLEAN_WITH_INFO`; `b391242` → `AUDIT71`/`NARROW_AUDIT01` `AUDIT_CLEAN`).
Оба коммита находятся строго внутри разрешённой границы §3 схемы. Поэтому данная
рассогласованность с формулировкой «один fix-коммит» трактуется как
трассируемость (INFO NA-02, см. §5), а не как нарушение границы или дефект diff.

`git rev-parse HEAD` = `b391242…`; `git rev-parse HEAD^` = `501f040…`. Remote
`origin/master` = `cb1f73f…` (локальные коммиты не пушились).

---

## 2. Идентичность и изоляция ревьюера

- **Ревьюер:** DeepSeek V4 Pro (model ID `deepseek-v4-pro`, provider
  `opencode-go`), тот же harness/сессия, что и контекст implementer.
- **Изоляция:** отсутствует в смысле F-05 — общий history с implementer имеется
  (прочитаны `CURRENT_DESC.md`, `GAP_AUDIT_FINAL01_REPORT.md`, `proofs/AUDIT70/71`,
  `proofs/NARROW_AUDIT01_REPORT.md`, `proofs/WP8_INPUT_PACKAGE.md`). Fresh-context
  subagent не запускался; выполнен самостоятельный replay команд N1–N6.
- **Дата:** 2026-11-30.
- **Выданные/прочитанные входные артефакты:** `NARROW_AUDIT_SCHEME.md` (273 стр.),
  `GAP_AUDIT_FINAL01_REPORT.md` (213 стр.), `GAP_LEVEL3_PLAN.md` (478 стр.),
  `GAP_AUDIT_SCHEME.md` (441 стр.), `proofs/WP8_INPUT_PACKAGE.md`,
  `proofs/AUDIT70_P2_CI_COVERAGE_REPORT.md`, `proofs/AUDIT71_NA01_CONTRACT_REPORT.md`,
  `proofs/NARROW_AUDIT01_REPORT.md`, полные diff `HEAD^..HEAD` и `0400cc6..HEAD`,
  `.github/workflows/proof.yml` (141 стр.), `.github/workflows/tests.yml`,
  `.github/workflows/build_wheels.yml`, `test/test_proof_ci_workflow_contract.py`
  (240 стр.), `LEVEL3_SCOPED_COMPLETION_ADR.md`, `proofs/README.md`,
  `proofs/theorem_manifest.json`, `proofs/theorem_registry.json`,
  `proofs/toolchain.json`, `intvalpy/kernel/stage5_regression_oracle.py`,
  `proofs/manage_theorem_manifest.py`, `CURRENT_DESC.md` (только как журнал),
  установленный wheel в `/tmp/opencode/intvalpy-venv` и исходный корень через
  `INTVALPY_SOURCE_ROOT=/home/serg/WORK/intvalpy`.
- **Явная оговорка:** это технический replay узкого диффа тем же классом harness
  с общим history. Он **не закрывает F-05**, не является human/different-model
  review и **не является WP-8 completion review**.

---

## 3. Команды, exit-коды и счётчики

Все Python-команды N4 выполнены из `/tmp/opencode` через
`/tmp/opencode/intvalpy-venv/bin/python` с
`INTVALPY_SOURCE_ROOT=/home/serg/WORK/intvalpy`,
`PYTHONPATH=/home/serg/WORK/intvalpy/test`, `MPLBACKEND=Agg`.
Мутации выполнялись в копиях `/tmp/opencode/narrow02-mut/` и
`/tmp/opencode/narrow02-manifest/`; репозиторий не модифицировался; копии удалены.

| # | Команда | Exit | Результат / счётчик |
|---|---|---:|---|
| 1 | `git rev-parse HEAD` | 0 | `b3912425299fe6c25deffaec19e913fd54c364b7` |
| 2 | `git rev-parse HEAD^` | 0 | `501f0405609a278589bc82aed7d88c6a4c30f2b8` |
| 3 | `git diff --stat HEAD^..HEAD` | 0 | 1 файл, `22 insertions / 16 deletions` (`test/test_proof_ci_workflow_contract.py`) |
| 4 | `git diff --stat 0400cc6..HEAD` | 0 | 4 файла, 109+/12- (внутри §3) |
| 5 | `git diff --name-status 0400cc6..HEAD` | 0 | ровно `proof.yml`, контракт-тест, ADR, `proofs/README.md` (4 `M`) |
| 6 | `git diff --name-only 0400cc6..HEAD -- 'proofs/*.json' 'proofs/*.lean' proofs/lakefile.toml proofs/lean-toolchain proofs/lake-manifest.json 'intvalpy/**' 'doc/**'` | 0 | пусто — governance/Lean/intvalpy/doc не тронуты |
| 7 | `git diff --check 0400cc6..HEAD` | 0 | пусто (whitespace/conflict-маркеры чисто) |
| 8 | `git status --short --untracked-files=no` | 0 | пусто (tracked-дерево чистое) |
| 9 | `git ls-files \| grep -E '(^|/)build/\|interval_arithmetics\.cpp'` | 1 | совпадений нет; `build/`, `interval_arithmetics.cpp` в дереве отсутствуют |
| 10 | `git ls-remote origin` | 0 | `origin/master = cb1f73f…`; `b391242`/`501f040` не пушились |
| 11 | AST+regex-сверка `PROOF_MODULES` vs workflow | 0 | **45 vs 45**, уникальных 45, **composition и order равны**; группы **19 + 11 + 6 + 9 = 45**; последний модуль без завершающего `\` |
| 12 | grep-проверки `proof.yml` | 0 | matrix `ubuntu/windows/macos-latest`; `python -W ignore -m unittest` — **1**; `run:` — **8**, `shell: bash` — **8**; `continue-on-error:`/`  if:` — **0/0**; `pytest` — нет; `build_stage5_reference.sh` / `INTVALPY_STAGE5_REFERENCE_LIBRARY` в `proof.yml` — нет, в `tests.yml` — есть |
| 13 | `python -m unittest test_proof_ci_workflow_contract` | 0 | **Ran 14 tests … OK** |
| 14 | `python -W ignore -m unittest <45 модулей из proof.yml>` | 0 | **Ran 1273 tests in 9.419s … OK (skipped=3)** |
| 15 | тот же suite с `-v` + фильтр skip-строк | 0 | skip'ы только: `test_extracted_endpoints_pass_the_stage5_certificate_checker`, `test_binding_is_not_presented_as_a_verified_artifact`, `test_extracted_endpoints_match_pure_reference` — все `Stage 5 reference library has not been built`; других skip/failure нет |
| 16 | `python proofs/manage_theorem_manifest.py --check` | 0 | `theorem manifest is current: …/theorem_manifest.json` |
| 17 | `python doc/generate_proof_specs.py --check` (из `/tmp/opencode`) | 0 | `generated document is current: …/doc/src/proof_specs.rst` |
| 18 | baseline мутаций (копии) | 0 | `Ran 14 tests … OK` |
| 19 | M1: удалить `test_sqrt_rational_witness_enclosure_core` из workflow | 1 | `FAILED (failures=2)` — `test_proof_modules_are_explicit` + ключевой slice-тест |
| 20 | M2: добавить второй `python -W ignore -m unittest` | 1 | `FAILED (failures=1)` — `test_there_is_one_unittest_invocation` |
| 21 | M3: перенести `build_stage5_reference.sh` в `proof.yml` | 1 | `FAILED (failures=1)` — `test_native_stage5_library_stays_in_the_ubuntu_job` |
| 22 | M4: удалить `test_binary64_zero_subnormal_core` из `PROOF_MODULES` (без workflow) | 1 | `FAILED (failures=2)` — `test_proof_modules_are_explicit` |
| 23 | M4c: переставить первые два элемента `PROOF_MODULES` | 1 | `FAILED (failures=2)` — `test_proof_modules_are_explicit` |
| 24 | M5: `status → verified` в копии manifest + `--check --root` | 1 | `theorem manifest is stale or missing` (baseline-`--check` = 0) |
| 25 | M6: `theorem_id` с `verified` → прямой вызов `_validate_theorem` | reject | `ValueError: theorem_id must not contain 'verified': kernel.verified_trick.v1` |
| 26 | `ORACLE_NON_CLAIMS` из installed wheel | 0 | ровно **5** (`cython_conformance`, `compiled_binary64_conformance`, `verified_kernel_implementation`, `full_binary64_coverage`, `out_of_range_enclosure`) |
| 27 | сверка registry/manifest | 0 | 83 theorem ID; **0** содержат `verified`; manifest `stage6`/`declared`, 83 theorem, 81 proof_file |

---

## 4. Результаты N1–N6

### N1. Один diff и чистое дерево — PASS (с INFO NA-02)

`HEAD`/`HEAD^` совпадают с заявленными. Комбинированный диапазон
`0400cc6..HEAD` содержит ровно четыре разрешённых §3 файла; `git diff --check`
чистый; tracked-дерево чистое; `build/` и `intvalpy/kernel/interval_arithmetics.cpp`
в дереве и индексе отсутствуют. Единственная оговорка: fix реализован **двумя**
коммитами (`501f040` + `b391242`), а не одним, как предполагает §0/N1 (см. §1 и
NA-02). Это не выводит diff за границу и не влияет на счётчики.

### N2. Workflow-контракт proof job'а — PASS

1. matrix без изменений: `ubuntu-latest`, `windows-latest`, `macos-latest`,
   `fail-fast: false`.
2. Ровно один `python -W ignore -m unittest` (команда 12).
3. **45 уникальных модулей** в порядке появления: **19 WP-2** (строки 97–115),
   **11 WP-3** `test_binary64_*` (116–126), **6 WP-4/WP-6** (5 `*_witness_*` +
   `test_rational_witness_role`, 127–132), **9 WP-5** `test_stage5_*` (133–141).
   Последний модуль `test_stage5_wire_serialization` без завершающего `\`.
4. До unittest сохранены и упорядочены: `manage_theorem_manifest.py --check`
   (строка 63), pinned Lean toolchain (`elan … install "$(cat lean-toolchain)"`,
   `default-toolchain none`, 65–72), `lake build IntvalpyKernel` (77),
   `generate_proof_specs.py --check` (82); порядок зафиксирован контракт-тестом.
5. `shell: bash` на всех 8 `run:`-шагах; `continue-on-error:` и `  if:`
   отсутствуют.
6. `pytest` отсутствует.
7. Нативная Stage 5 library **не** собирается в `proof.yml`;
   `build_stage5_reference.sh` и `INTVALPY_STAGE5_REFERENCE_LIBRARY` остаются
   только в Ubuntu-only `tests.yml` (строки 38–46).
8. Комментарий `proof.yml:84–88` объясняет clang/`.so`-pin и ожидаемые skip'ы.

### N3. Контракт-тест workflow'а — PASS

- `PROOF_MODULES` (45, уникальных 45) совпадает со списком `proof.yml` **по
  составу и порядку** (независимая AST+regex-сверка, команда 11).
- `test_proof_modules_are_explicit` (строки 196–199) — точное
  `assertEqual(workflow_proof_modules(self.workflow_text), PROOF_MODULES)`; helper
  `workflow_proof_modules` (69–83) останавливается на строке без `\`, поэтому
  последний модуль проверяется без завершающего `\`.
- Добавлены `test_kernel_slice_checker_tests_are_in_the_job` (216–228; шесть
  ключевых WP-3/WP-4/WP-5/WP-6 модулей) и
  `test_native_stage5_library_stays_in_the_ubuntu_job` (230–236; native build
  остался в `tests.yml`).
- Старые negative/structure-тесты (`test_there_is_one_unittest_invocation`,
  `test_no_step_can_be_skipped`, matrix, порядок manifest/Lean/specs,
  `test_installed_wheel_is_used_outside_the_checkout`) не ослаблены.
- Отрицательные мутации §5 схемы воспроизведены: M1 (удаление WP-4 модуля),
  M2 (второй unittest), M3 (перенос native build), M4 (удаление из
  `PROOF_MODULES`), M4c (перестановка `PROOF_MODULES`) — все ломают контракт
  ожидаемыми тестами (команды 19–23). NA-01 закрыт.

### N4. Replay на зафиксированном wheel — PASS

Счётчики совпали с ожидаемыми в схеме:

```text
test_proof_ci_workflow_contract: Ran 14 tests … OK
45 modules:                      Ran 1273 tests … OK (skipped=3)
manifest --check:                exit 0
specs --check:                   exit 0
```

Три skip'а — только Stage 5 native-attestation ветки без `.so` (причина
`Stage 5 reference library has not been built`), что соответствует clang/`.so`-pin
и Ubuntu-only native job. Других skip/failure нет.

### N5. Честность формулировок — PASS

В diff и message коммитов (`Expand proof job coverage to all kernel slice
checkers`, `Enforce exact proof workflow module list`) нет заявлений о запуске
cross-platform proof job (remote логов нет), о закрытии F-04/C6, F-05, C10/D6,
о прохождении strict GATE-3/4/5, о переводе scoped C3/C4/C5 в strict CLOSED, об
объявлении Level 3 или о выполнении нативных Stage 5 проверок в
кросс-платформенном job'е. Напротив: комментарий `proof.yml:84–88` прямо
описывает skip'ы без `.so`; `proofs/README.md` уточняет, что `Stage1Scope.lean`
не в lake-roots и не компилируется; ADR помечает два ID как `theorem_id`. Слово
`verified` в добавленных строках отсутствует.

### N6. Governance — PASS

- manifest остаётся `"stage": "stage6"`, `"status": "declared"`; 83 theorem,
  81 proof_file; freeze fingerprint
  `04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031` без
  изменений (toolchain `release_commit` `611c117…`, `version` `4.36.0`).
- `ORACLE_NON_CLAIMS` из installed wheel: ровно **5**.
- ID с `verified` среди 83 theorem ID — **0**; валидатор
  `manage_theorem_manifest.py:102-103` отклоняет такие ID (проверено прямым
  вызовом, команда 25).
- Governance-файлы (`theorem_manifest.json`, `theorem_registry.json`,
  `toolchain.json`), Lean-файлы, `intvalpy/**` и `doc/**` в диапазоне
  `0400cc6..HEAD` не тронуты (команда 6). 10 inherited excluded claims и 9 WP-6
  spec-local токенов вне diff'а.
- `CURRENT_DESC.md` содержит записи о `501f040` и `b391242`; настоящий отчёт
  создаётся untracked и не коммитится.

---

## 5. Findings

### NA-02

```text
Finding ID: NA-02
Severity: INFO
Check: N1 / NARROW_AUDIT_SCHEME §0, §3
Artifact: commit range 0400cc6..HEAD (501f040 + b391242)
Evidence: git diff --name-status 0400cc6..HEAD = 4 файла (все в границе §3);
          fix реализован двумя коммитами, а не «одним fix-коммитом», как
          предполагает §0/N1 схемы.
Problem: формулировка схемы «один fix-коммит / один diff parent..fix» не
          выполнена буквально: P2/GAP-04 закрыт парой коммитов (501f040 —
          расширение proof.yml до 45 модулей + INFO-правки; b391242 —
          INFO-фикс NA-01 из AUDIT70, точное assertEqual).
Why it matters: расхождение процедурного ожидания и факта должно быть явно
          зафиксировано для трассируемости; само по себе оно не ослабляет
          границу §3 и не меняет счётчики (оба коммита внутри разрешённого
          набора файлов, governance/Lean не тронуты).
Closure action: считать P2/GAP-04 закрытым комбинированным диапазоном
          0400cc6..HEAD; при желании — зафиксировать в схеме, что серия
          «основной fix + производный INFO-fix» допустима как два узких
          коммита. Код менять не требуется.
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
INFO: 1 (NA-02 — два коммита вместо одного)
GAP-04/P2: FIX ACCEPTED in the narrow sense (45-module coverage + exact contract)
NA-01:     CLOSED in the narrow sense
```

`AUDIT_CLEAN_WITH_INFO` означает только «этот узкий diff принят», **не**
«Level 3 готов» и не «remote proof job зелёный».

---

## 7. Оговорки

- F-04/C6, F-05 и C10/D6 остаются **OPEN**.
- Strict GATE-3 — `BLOCKER`; strict GATE-4/GATE-5 не пройдены; scoped C3/C4/C5
  не стали strict CLOSED.
- **Level 3 НЕ объявлен**; manifest остаётся `stage6`/`declared`.
- Настоящий аудит — технический replay ревьюером с общим history того же
  harness; он **не закрывает F-05**, не является WP-8 completion review,
  не заменяет authenticated remote proof-run и не даёт права на формулировку
  «Level 3 реализован machine-checked kernel».
- Отчёт untracked; коммит/push/переключение веток, пересборка wheel и pytest
  не выполнялись; временные мутационные копии в `/tmp/opencode` удалены.
