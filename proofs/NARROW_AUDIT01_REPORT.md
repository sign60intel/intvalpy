# NARROW_AUDIT01 — независимый узкий аудит fix-коммита b391242

Дата аудита: 2026-11-30.
Файл untracked; коммит/push/переключение веток/изменение исходников не выполнялись.

Аудит выполнен по схеме `NARROW_AUDIT_SCHEME.md` (273 строки, редакция 2026-11-30).
Закрываемый finding: P2/GAP-04 из `GAP_AUDIT_FINAL01_REPORT.md` (расширение
proof-suite в `.github/workflows/proof.yml` до 45 модулей + контракт-тест) и его
INFO-производная NA-01 из `proofs/AUDIT70_P2_CI_COVERAGE_REPORT.md`
(точное равенство списка модулей вместо проверки включённости).

---

## 1. Commit range и дата

```text
fix_commit    = b3912425299fe6c25deffaec19e913fd54c364b7
parent_commit = 501f0405609a278589bc82aed7d88c6a4c30f2b8
subject       = Enforce exact proof workflow module list
author date   = 2026-11-30T10:23:11+07:00
range         = HEAD^..HEAD (один коммит)
```

По правилу триггера (§0 схемы) анализируется ровно один diff `HEAD^..HEAD`.
Дополнительно сверен комбинированный диапазон P2-серии:

```text
0400cc6640af789b1411c031acf4c8a89af72f42..HEAD (b391242)
  M .github/workflows/proof.yml
  M LEVEL3_SCOPED_COMPLETION_ADR.md
  M proofs/README.md
  M test/test_proof_ci_workflow_contract.py
```

Комбинированный диапазон содержит ровно 4 файла из разрешённой границы §3
(`proof.yml`, контракт-тест, ADR-пометка `theorem_id`, `proofs/README`
формулировка Stage1Scope). Manifest/registry/toolchain/freeze-tag/Lean-файлы
в обоих диапазонах не тронуты (проверено `git diff --quiet`).

Связь с существующими аудитами: `501f040` уже принят как
`proofs/AUDIT70_P2_CI_COVERAGE_REPORT.md` (`AUDIT_CLEAN_WITH_INFO`, NA-01 INFO),
`b391242` уже принят как `proofs/AUDIT71_NA01_CONTRACT_REPORT.md`
(`AUDIT_CLEAN`). Настоящий отчёт — независимое повторное исполнение тех же
проверок N1–N6 в новой серии `NARROW_AUDITxx`; он не отменяет и не заменяет
AUDIT70/71.

---

## 2. Идентичность и изоляция ревьюера

- Ревьюер: **Muse Spark 1.3 Contributor** (модель `muse-spark-1.3-contributor`,
  провайдер `opencode-go`), тот же harness/сессия, что и контекст implementer.
  Общий history с implementer **имеется** (прочитаны `CURRENT_DESC.md`,
  `GAP_AUDIT_FINAL01_REPORT.md`, `proofs/AUDIT70/71`, `proofs/WP8_INPUT_PACKAGE.md`).
  Fresh-context subagent не запускался.
- Дата: 2026-11-30.
- Выданные входные артефакты (все прочитаны): `NARROW_AUDIT_SCHEME.md`,
  `GAP_AUDIT_FINAL01_REPORT.md` (213 строк), `GAP_LEVEL3_PLAN.md`,
  `GAP_AUDIT_SCHEME.md` (441 строка), `proofs/WP8_INPUT_PACKAGE.md`,
  `proofs/AUDIT70_P2_CI_COVERAGE_REPORT.md`, `proofs/AUDIT71_NA01_CONTRACT_REPORT.md`,
  полный diff `HEAD^..HEAD`, `.github/workflows/proof.yml` (141 строка),
  `.github/workflows/tests.yml`, `test/test_proof_ci_workflow_contract.py`
  (240 строк), `proofs/theorem_manifest.json`, `proofs/theorem_registry.json`,
  `proofs/toolchain.json`, `LEVEL3_SCOPED_COMPLETION_ADR.md`,
  `proofs/README.md`, `CURRENT_DESC.md` (только как журнал), установленный wheel
  в `/tmp/opencode/intvalpy-venv` (импорт из `/tmp/opencode` резолвится в
  `site-packages`, а не в дерево исходников).
- **Явная оговорка:** это технический replay узкого диффа тем же классом
  harness с общим history. Он **не закрывает F-05**, не является
  human/different-model review и **не является WP-8 completion review**.

---

## 3. Команды, exit-коды и счётчики

Все Python-команды N4 выполнены из `/tmp/opencode` через
`/tmp/opencode/intvalpy-venv/bin/python` с
`INTVALPY_SOURCE_ROOT=/home/serg/WORK/intvalpy`,
`PYTHONPATH=/home/serg/WORK/intvalpy/test`, `MPLBACKEND=Agg`.
Мутации выполнялись в копиях под `/tmp/opencode/narrow01-mut/` и
`/tmp/opencode/narrow01-manifest/`; репозиторий не модифицировался;
временные копии после проверок удалены.

| # | Команда | Exit | Результат / счётчик |
|---|---|---:|---|
| 1 | `git rev-parse HEAD` | 0 | `b3912425299fe6c25deffaec19e913fd54c364b7` |
| 2 | `git rev-parse HEAD^` | 0 | `501f0405609a278589bc82aed7d88c6a4c30f2b8` |
| 3 | `git log -1 --format='%H%n%P%n%ad%n%s'` | 0 | родитель `501f040…`, `2026-11-30T10:23:11+07:00`, `Enforce exact proof workflow module list` |
| 4 | `git diff --stat HEAD^..HEAD` | 0 | **1 файл, 22 insertions / 16 deletions** (`test/test_proof_ci_workflow_contract.py`) |
| 5 | `git diff --name-status HEAD^..HEAD` | 0 | ровно `M test/test_proof_ci_workflow_contract.py` |
| 6 | `git diff --check HEAD^..HEAD` | 0 | пусто |
| 7 | `git status --short --untracked-files=no` | 0 | пусто (tracked-дерево чистое) |
| 8 | `git ls-files \| grep -E '(^|/)build/\|interval_arithmetics\.cpp'` | 1 (совпадений нет) | отслеживаемых build-артефактов нет; `build/`, `intvalpy/kernel/interval_arithmetics.cpp` в дереве отсутствуют |
| 9 | `git diff --name-status 0400cc6..HEAD` | 0 | ровно 4 разрешённых файла §3 (см. §1) |
| 10 | парсер workflow-модулей (regex) | 0 | **45 модулей, уникальных 45**; группы **19 + 11 + 6 + 9 = 45**; последний без завершающего `\` |
| 11 | grep-проверки `proof.yml` | 0 | matrix `ubuntu/windows/macos-latest`; `python -W ignore -m unittest` — **1**; `run:` — **8**, `shell: bash` — **8**; `continue-on-error:`/`  if:` — **0/0**; `pytest` — нет; `build_stage5_reference.sh` / `INTVALPY_STAGE5_REFERENCE_LIBRARY` в `proof.yml` — нет, в `tests.yml` — есть |
| 12 | AST-сверка `PROOF_MODULES` vs workflow | 0 | `PROOF_MODULES` 45/уникальных 45; **composition и order равны** |
| 13 | `python -m unittest test_proof_ci_workflow_contract` | 0 | **Ran 14 tests … OK** |
| 14 | `python -W ignore -m unittest <45 модулей из proof.yml>` | 0 | **Ran 1273 tests … OK (skipped=3)** |
| 15 | тот же suite с `-v` + фильтр skip-строк | 0 | skip'ы только: `test_extracted_endpoints_pass_…_checker`, `test_binding_is_not_presented_as_a_verified_artifact`, `test_extracted_endpoints_match_pure_reference` — все `Stage 5 reference library has not been built`; других skip/failure нет |
| 16 | `python proofs/manage_theorem_manifest.py --check` | 0 | `theorem manifest is current` |
| 17 | `python doc/generate_proof_specs.py --check` (из `/tmp/opencode`) | 0 | `generated document is current` |
| 18 | `grep -n 'b391242\|501f040' CURRENT_DESC.md` | 0 | записи о `501f040` (строки ~10307–10319) и `b391242` (~10357–10367), аудит AUDIT71 зафиксирован |
| 19 | Мутации M1–M4c в `/tmp/opencode/narrow01-mut/` (fake `GITHUB_WORKSPACE` roots) | 1 каждая (FAIL как ожидалось) | M1: `FAIL test_proof_modules_are_explicit`; M2: `FAIL test_there_is_one_unittest_invocation`; M3: `FAIL test_native_stage5_library_stays_in_the_ubuntu_job` (+ смежный bash-тест из-за вставки шага без `shell: bash`); M4 (удаление из `PROOF_MODULES`): `FAIL test_proof_modules_are_explicit`; M4c (перестановка): `FAIL test_proof_modules_are_explicit` |
| 20 | Мутация `status → verified` (копия manifest) | 1 | `--check` FAIL (файл расходится с рендером; `status` выводится как `declared` при наличии theorems — `manage_theorem_manifest.py:230-234`) |
| 21 | `verified` в новом ID (прямой вызов `_validate_theorem`) | reject | `ValueError: theorem_id must not contain 'verified'` для `kernel.verified_trick.v1` и `…endpoints.verified` |
| 22 | `git diff --quiet HEAD^..HEAD -- proofs/theorem_manifest.json proofs/theorem_registry.json proofs/toolchain.json` | 0 | governance-файлы в fix-коммите не менялись; то же для Lean-файлов в комбинированном диапазоне |

---

## 4. Результаты N1–N6

### N1. Один diff и чистое дерево — PASS

`HEAD`/`HEAD^` совпадают с заявленными; ровно один коммит `22+/16-` в одном
разрешённом файле. `git diff --check` чистый, tracked-дерево чистое.
Отслеживаемых build-артефактов нет. Комбинированный диапазон `0400cc6..HEAD`
содержит ровно разрешённые §3 файлы (33+/1- в `proof.yml` от `501f040` плюс
22+/16- контракта от `b391242`, ADR-пометка `theorem_id`, README-уточнение).

### N2. Workflow-контракт proof job'а — PASS

- matrix без изменений: `ubuntu-latest`, `windows-latest`, `macos-latest`,
  `fail-fast: false`.
- Ровно один `python -W ignore -m unittest`; `pytest` отсутствует.
- 45 уникальных модулей в порядке появления: 19 WP-2 (baseline + solver
  контракты), 11 WP-3 `test_binary64_*`, 6 WP-4/WP-6 (5 `*_witness_*` +
  `test_rational_witness_role`), 9 WP-5 `test_stage5_*`.
  Последний модуль без завершающего `\`.
- До unittest сохранены и упорядочены: `manage_theorem_manifest.py --check`,
  pinned Lean toolchain (`elan … install "$(cat lean-toolchain)"`,
  `default-toolchain none`), `lake build IntvalpyKernel`,
  `generate_proof_specs.py --check` (контракт-тест фиксирует порядок).
- `shell: bash` на всех 8 `run:`-шагах; `continue-on-error:` и `  if:`
  отсутствуют.
- Нативная Stage 5 library **не** собирается в `proof.yml`;
  `build_stage5_reference.sh` и `INTVALPY_STAGE5_REFERENCE_LIBRARY` остаются
  только в Ubuntu-only `tests.yml`.
- Комментарий `proof.yml:84-88` объясняет clang/`.so`-pin и ожидаемые skip'ы.
- Локальный replay не выдаётся за remote CI-лог.

### N3. Контракт-тест workflow'а — PASS

Diff добавляет helper `workflow_proof_modules(text)` (строки 69–83),
заменяет inclusion-цикл на
`assertEqual(workflow_proof_modules(self.workflow_text), PROOF_MODULES)`
(196–199) и переводит slice-тест на распарсенный список (216–228) с комментарием
`NA-01 from AUDIT70`. Независимая AST+regex-сверка подтвердила точное совпадение
`PROOF_MODULES` и workflow по составу и порядку (45/45).
Slice-тест проверяет 6 ключевых WP-3/WP-4/WP-5/WP-6 модулей; ослабления нет.
Старые negative/structure-тесты (`test_there_is_one_unittest_invocation`,
`test_no_step_can_be_skipped`, native-тест, проверки порядка
manifest/Lean/specs, matrix) не изменены. Все 5 мутаций §5 (M1/M2/M3/M4/M4c)
ломают контракт ожидаемыми тестами (см. команду 19); перестановка `PROOF_MODULES`
теперь ловится — NA-01 закрыт.

### N4. Replay на зафиксированном wheel — PASS

Счётчики совпали с ожидаемыми в схеме: `14 OK`, `1273 OK (skipped=3)`, оба
`--check` exit 0. Три skip'а — только Stage 5 native-attestation ветки без `.so`
(`Stage 5 reference library has not been built`), что соответствует clang/`.so`-pin
и Ubuntu-only native job. Других skip/failure нет.

### N5. Честность формулировок — PASS

В diff и message коммита (`Enforce exact proof workflow module list`) нет
заявлений о запуске cross-platform proof job (remote логов нет), о закрытии
F-04/C6, F-05, C10/D6, о прохождении strict GATE-3/4/5, о переводе scoped
C3/C4/C5 в strict CLOSED, об объявлении Level 3 или о выполнении нативных
Stage 5 проверок в кросс-платформенном job'е. Греп diff'а по
`remote|F-04|F-05|C10|D6|GATE|Level 3|verified|declared|CLOSED` — совпадений нет.
`CURRENT_DESC.md`, `GAP_AUDIT_FINAL01_REPORT.md`, `WP8_INPUT_PACKAGE.md`
фиксируют `1273 OK` как локальный replay, а не remote-run.

### N6. Governance — PASS

- Manifest: `"stage": "stage6"`, `"status": "declared"`; 83 theorems,
  81 proof_file; freeze-sha
  `04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031` без изменений.
- `ORACLE_NON_CLAIMS` из installed wheel: ровно **5**
  (`compiled_binary64_conformance`, `cython_conformance`,
  `full_binary64_coverage`, `out_of_range_enclosure`,
  `verified_kernel_implementation`).
- ID с `verified` среди 83 theorem ID нет; валидатор
  (`manage_theorem_manifest.py:102-107`) отклоняет такие ID (проверено прямым
  вызовом).
- Scope-токены (`legacy_non_stage5_…`, `other_transcendental_…`) живут в
  POST/ADR-документах, diff'ом не тронуты; inherited excluded claims и 9 WP-6
  spec-local токенов вне diff'а.
- `CURRENT_DESC.md` содержит записи о `501f040` и `b391242`; настоящий отчёт
  создаётся untracked и не коммитится.

---

## 5. Findings

```text
P0/P1/P2/INFO отсутствуют
```

NA-01 (INFO из AUDIT70) закрыт этим diff'ом и подтверждён мутациями M4/M4c:
удаление и перестановка элементов `PROOF_MODULES` теперь падают с
`FAIL: test_proof_modules_are_explicit`.

---

## 6. Verdict

```text
AUDIT_CLEAN
P0: 0
P1: 0
P2: 0
INFO: 0
GAP-04/P2: FIX ACCEPTED in the narrow sense (45-module coverage + exact contract)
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
- Настоящий аудит — технический replay ревьюером с общим history того же
  harness; он **не закрывает F-05**, не является WP-8 completion review,
  не заменяет authenticated remote proof-run и не даёт права на формулировку
  «Level 3 реализован machine-checked kernel».
- Отчёт untracked; коммит/push/переключение веток, пересборка wheel и pytest
  не выполнялись; временные мутационные копии в `/tmp/opencode` удалены.
