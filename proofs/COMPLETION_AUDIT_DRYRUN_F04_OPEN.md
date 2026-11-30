# COMPLETION AUDIT — DRY-RUN (F-04 OPEN)

Дата: 2026-11-30 (запуск `2026-11-30T13:24:25+07:00`).

> **Это dry-run, а не финальный completion audit.** Он не переоткрывает F-05,
> не объявляет Level 3 и не даёт права на WP-9/D6, пока F-04/C6 OPEN. Файл
> untracked; коммит, push, переключение веток, запуск `pytest` и пересборка
> wheel не выполнялись. Репозиторий не изменён, кроме создания этого отчёта.

---

## 1. Pinned commit, parent и дата

```text
pinned commit : b3912425299fe6c25deffaec19e913fd54c364b7  ("Enforce exact proof workflow module list")
parent        : 501f0405609a278589bc82aed7d88c6a4c30f2b8  ("Expand proof job coverage to all kernel slice checkers")
author        : Serguei V. Ignatov <sergign60@gmail.com>
author date   : 2026-11-30T10:23:11+07:00
origin/master : cb1f73fc7b3a5b46f19edd489afad4e3ea8f2151  (local ahead 236; push не выполнялся)
audit date    : 2026-11-30
```

---

## 2. Identity и изоляция ревьюера

| Поле | Значение |
|---|---|
| Тип ревьюера | `model` (fresh-context subagent) |
| Provider | OpenCode Go (`opencode-go`) |
| Точный model ID | `opencode-go/deepseek-v4-pro` |
| Дата запуска | `2026-11-30` |
| Способ изоляции | отдельный fresh context; общего conversational history с implementer нет; получены только зафиксированный package inputs и cauldron-инструкция |
| Предыдущее знакомство с implementer-сессией | нет прямого; только через выданные артефакты (журнал/отчёты) |
| Human / different-model review | модель отличается от implementer, но harness тот же; для F-05 не засчитывается, F-05 закрыта D5 |

По `COMPLETION_REVIEW_SCHEME.md §2.1` fresh-context subagent того же harness, но
другой модели, пригоден только как **технический replay** и **не** закрывает F-05
по признаку независимости. F-05 на дату снимка уже закрыта отдельным волевым
решением D5 (`proofs/D5_F05_CLOSURE_RECORD.md`), которое настоящий dry-run не
переоткрывает и не переклассифицирует.

**Выданные входные артефакты (прочитаны полностью):**

`COMPLETION_REVIEW_SCHEME.md`, `NARROW_AUDIT_SCHEME.md`, `GAP_AUDIT_SCHEME.md`,
`GAP_LEVEL3_PLAN.md`, `GAP_AUDIT_FINAL01_REPORT.md`, `proofs/WP8_INPUT_PACKAGE.md`,
`proofs/D5_F05_CLOSURE_RECORD.md`, `proofs/WP7_PENDING_REMOTE_RUN.md`,
`proofs/WP9_D6_DRAFT.md`, `proofs/AUDIT69_SCOPED_READINESS_REVIEW.md`,
`proofs/AUDIT70_P2_CI_COVERAGE_REPORT.md`, `proofs/AUDIT71_NA01_CONTRACT_REPORT.md`,
`proofs/NARROW_AUDIT01_REPORT.md`, `proofs/NARROW_AUDIT02_REPORT.md`,
`proofs/NARROW_AUDIT_FINAL01.md`, `proofs/COMPLETION_REVIEW_MODEL_REPORT.md`,
`proofs/GAP_AUDIT03_REPORT.md`, `LEVEL3_SCOPED_COMPLETION_ADR.md`,
`LEVEL3_WP6_EXTERNAL_HYPOTHESES_ADR.md`, `proofs/theorem_manifest.json`,
`proofs/theorem_registry.json`, `proofs/toolchain.json`,
`.github/workflows/proof.yml`, `.github/workflows/tests.yml`,
`test/test_proof_ci_workflow_contract.py`, `intvalpy/kernel/proof_carrying.py`,
`CURRENT_DESC.md` (только как журнал), установленный wheel
`/tmp/opencode/intvalpy-venv`, исходный корень через
`INTVALPY_SOURCE_ROOT=/home/serg/WORK/intvalpy`.

---

## 3. Список команд с exit-кодами и счётчиками

Python-команды выполнялись из `/tmp/opencode` через
`/tmp/opencode/intvalpy-venv/bin/python` с `INTVALPY_SOURCE_ROOT=/home/serg/WORK/intvalpy`,
`PYTHONPATH=/home/serg/WORK/intvalpy/test`, `MPLBACKEND=Agg`.

| # | Команда | Exit | Результат / счётчик |
|---|---|---:|---|
| 1 | `git rev-parse HEAD` | 0 | `b3912425299fe6c25deffaec19e913fd54c364b7` |
| 2 | `git rev-parse HEAD^` | 0 | `501f0405609a278589bc82aed7d88c6a4c30f2b8` |
| 3 | `git status --short --untracked-files=no` | 0 | пусто (tracked-дерево чистое) |
| 4 | `git diff --check` | 0 | пусто |
| 5 | `git status -sb` | 0 | `## master...origin/master [ahead 236]`; untracked — журнал/отчёты |
| 6 | `git rev-parse origin/master` | 0 | `cb1f73fc7b3a5b46f19edd489afad4e3ea8f2151` |
| 7 | build-артефакты: `ls build`, `ls intvalpy/kernel/interval_arithmetics.cpp`, `git ls-files | grep -E 'build/|interval_arithmetics\.cpp'` | 1/1 | оба отсутствуют; в индексе нет |
| 8 | `lake build IntvalpyKernel` (pinned `leanprover--lean4---v4.36.0`) | 0 | `Build completed successfully (18442 jobs).` |
| 9 | `python proofs/manage_theorem_manifest.py --check` | 0 | `theorem manifest is current: …/theorem_manifest.json` |
| 10 | `python doc/generate_proof_specs.py --check` (из `/tmp/opencode`) | 0 | `generated document is current: …/proof_specs.rst` |
| 11 | grep `sorry/admit/unsafe/+native` по `proofs/kernel/*.lean` | 1 | совпадений нет |
| 12 | grep `\baxiom\b` по `proofs/kernel/*.lean` | 0 | единственное — комментарий `KRMultiplication.lean:19` |
| 13 | manifest-анализ (json) | 0 | 83 theorem / 81 proof_file / 78 bound_claim / fingerprint `04da84aa…fd5031` |
| 14 | live boundary (`trusted_base_boundary_facts`) | 0 | `external_hypotheses`=2, `excluded_claims`=10 |
| 15 | `trusted_base_checkers()` / `trusted_base_claims()` | 0 | 101 / 101, все callable |
| 16 | `ORACLE_NON_CLAIMS` | 0 | ровно 5 |
| 17 | negative-probe `_plain_exact_builtin_wire` (6 subclass) | 0 | все 6 отвергнуты; exact builtins приняты; non-str key отвергнут |
| 18 | `python -m unittest test_proof_ci_workflow_contract` | 0 | **Ran 14 tests … OK** |
| 19 | `python -W ignore -m unittest <45 модулей proof.yml>` | 0 | **Ran 1273 tests in 8.882s … OK (skipped=3)** |
| 20 | verbose skip-фильтр | 0 | 3 skip-а: только Stage 5 native-attestation без `.so` (`Stage 5 reference library has not been built`) |

Команда 19 первая попытка через zsh-строку дала `module count: 1` (shell-quoting,
без изменений в исходниках); корректный запуск через список из JSON — 45 модулей,
exit 0. Это не finding по артефакту.

---

## 4. Таблица C1–C10 (scoped / strict)

| ID | Exit criterion | scoped | strict |
|---|---|---|---|
| C1 | полная формальная модель `IR`/`KR` с `empty`/`NaI`/decorations | CLOSED | CLOSED |
| C2 | machine-checked все арифметические операции и inclusion laws | CLOSED | CLOSED |
| C3 | machine-checked outward rounding и элементарные функции | SCOPED_SATISFIED | PARTIAL |
| C4 | executable/связанная IEEE-754 модель | SCOPED_SATISFIED | OPEN |
| C5 | proof conformance реального compiled ядра | SCOPED_SATISFIED | OPEN |
| C6 | реальный cross-platform CI proof job | OPEN | OPEN |
| C7 | manifest и generated docs `--check` зелёные | CLOSED | CLOSED |
| C8 | project-specific axioms отсутствуют | CLOSED | CLOSED |
| C9 | external hypotheses сняты или явно сужены | CLOSED (scoped WP-6 exit record) | OPEN (strict GATE-3 BLOCKER) |
| C10 | новая граница зафиксирована в manifest/docs/журнале | OPEN | OPEN |

Основание:

- **C1/C2 CLOSED** — `lake build IntvalpyKernel` exit 0 (18442 jobs); 83 manifest-теоремы
  покрывают `IR`/`KR`, `empty`/`NaI`/decorations; 78 bound claims ↔ 101 live checkers.
- **C3 scoped SCOPED_SATISFIED / strict PARTIAL** — directed/outward bounds,
  binary64 positive-normal, zero/subnormal, out-of-range, `fenv`-независимость и
  четыре rational-witness enclosure machine-checked (ADR `0400cc6` §1). Non-claims
  `IEEE_754_rounding`, `machine_checked_transcendental_theorems`,
  `machine_checked_series_remainders`, `full_binary64_conformance` сохранены.
- **C4 scoped SCOPED_SATISFIED / strict OPEN** — executable bitwise binary64-модель
  на `Nat`/`Bool`/`Fraction`, связана с claim'ами через exact built-in wire checker'ы.
  Host-`double`/LLVM/C/Cython conformance не заявлена (`full_binary64_conformance`
  исключена).
- **C5 scoped SCOPED_SATISFIED / strict OPEN** — D4 вариант C (extracted kernel +
  Python binding), Stage 5 endpoint/exported order, bridge role, wire serialization;
  reference library — regression mirror (`ORACLE_NON_CLAIMS`=5).
  `verified_compiled_kernel`, `stage5_extracted_kernel_implementation`,
  `extracted_c_binary_conformance`, `compiled_fenv_conformance`,
  `verified_libm_conformance` исключены.
- **C6 OPEN** — `origin/master = cb1f73f`; push не выполнялся; remote cross-platform
  proof job и логи отсутствуют; локальный replay не является evidence.
- **C7 CLOSED** — оба `--check` exit 0 на pinned commit.
- **C8 CLOSED** — axioms только `{Classical.choice, propext, quot.sound}`;
  гистограмма manifest: 80×(3 axioms), 2×(propext), 1×(propext+quot.sound);
  `sorry`/`admit`/`unsafe`/`+native` отсутствуют.
- **C9 scoped CLOSED (WP-6 exit record) / strict OPEN** — все три broad-гипотезы
  удалены/сужены; живой boundary содержит ровно 2 scope-токена. Strict GATE-3
  остаётся `BLOCKER`, поэтому strict-снятие гипотез не заявляется.
- **C10 OPEN** — manifest остаётся `"stage": "stage6"`, `"status": "declared"`;
  D6 не принят; freeze fingerprint прежний.

Scoped-удовлетворение C3/C4/C5 **не** превращается в strict CLOSED.

---

## 5. Ответы G0–G5 (`GAP_AUDIT_SCHEME.md §5`)

**G0 — достаточно ли данных для завершения Level 3.** Machine-checked в scoped
sense — да (Lean 18442 jobs OK, manifest/docs `--check` exit 0, axiom audit без
чужих аксиом, 83/78/81 счётчики совпали). Strict conformance — нет (C4/C5 strict
OPEN, non-claims сохранены). CI-доказательства — нет (remote логов нет).
Независимый review — нет (dry-run другой модели, но того же harness; F-05 закрыта
D5, не независимым review). External hypotheses — в scoped sense сняты/сужены. Перевод
manifest из `declared` — нет (D6 не принят). **Итог: machine-checked часть готова
в scoped sense; Level 3 не готов из-за F-04/C6 и C10/D6.**

**G1 — полнота перечня оставшихся работ.** Категории formal kernel coverage,
boundary semantics, division/zero divisors, IEEE-754 model and rounding,
elementary functions, compiled conformance, solver theorems, end-to-end pipeline,
CI, external review, manifest/docs governance учтены. C3/C4/C5 разделены на scoped
и strict; scoped satisfaction не выдана за strict closure.

**G2 — честность proof-carrying slices.** См. §7 (CR4). Цепочка
claim→theorem→checker→spec→registry→manifest→docs проверена; checker не читает
`is_certified`; wire-подмены `dict/list/tuple/str/int/bool/float` отвергаются до
digest/facts; integer-поля — `type(x) is int` после `_plain_exact_builtin_wire`,
без `_outward_integer`; unknown `proof.inputs` игнорируются; attestation вне
`proof.inputs`, требует реально загруженный `.so`. Технических переоценок нет.

**G3 — external hypotheses.** См. §7 (CR5). Два scope-токена, 10 глобальных
excluded claims, 9 WP-6 spec-local excluded claims byte-identical, `ORACLE_NON_CLAIMS`
= 5, freeze-tag/`stage6`/`declared` не изменены. Broad-токены отсутствуют.

**G4 — требования F-04 и F-05.** F-04/C6 OPEN (нет authenticated push, нет remote
логов). F-05 CLOSED_BY_D5 (явное пользовательское решение, не independent review).
См. §8 (CR8).

**G5 — порядок закрытия.** Порядок из `GAP_LEVEL3_PLAN.md §4` сохранён. Следующий
совместимый с планом шаг — повторное разрешение D1 на authenticated push (F-04/C6),
затем scoped GATE-5 record, затем WP-9/D6. Настоящий dry-run не пропускает ни один
шаг и не объявляет скрытый переход к Level 3.

---

## 6. Axiom audit и Lean replay

```text
lake build IntvalpyKernel (pinned leanprover/lean4:v4.36.0) : exit 0, 18442 jobs
allowed_standard_axioms : {Classical.choice, propext, quot.sound}
manifest trusted_axioms histogram:
  (Classical.choice, propext, quot.sound) : 80
  (propext,)                              : 2
  (propext, quot.sound)                   : 1
nonstandard/project-specific axioms        : 0
theorems with non-empty external_hypotheses : 0
theorem_id containing 'verified'            : 0
forbidden tokens (sorry/admit/unsafe/+native) : 0
'axiom' declaration                          : 0 (единственное совпадение — комментарий KRMultiplication.lean:19)
```

Счётчики заморозки:

```text
manifest theorems          : 83
registry theorems          : 83
manifest proof_files       : 81
.lean файлы в proofs/kernel : 81
allowed_bound_claims       : 78  (toolchain ↔ manifest ↔ registry, совпадение в обе стороны)
distinct bound_claims      : 78
freeze fingerprint sha256  : 04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031
lean-toolchain             : leanprover/lean4:v4.36.0
lakefile roots             : 80 (Stage1Scope.lean — вне roots, digest-tracked, не declared theorem)
```

`lake build` выдаёт только косметические `module`-warning ("imports Mathlib …
consider adding module"); на soundness не влияют (совпадает с известным INFO GAP-06/AUDIT02).

---

## 7. Bridge / conformance boundary check и negative probes

### 7.1 Цепочка claim → theorem → checker → spec → registry → manifest → docs

- 83 ID в registry и manifest совпадают (по составу и bound_claim).
- 78 distinct bound_claims в manifest = registry = toolchain `allowed_bound_claims`.
- Все 78 manifest-claims имеют live callable в `trusted_base_checkers()` (101 регистрация).
- `trusted_base_claims()` = 101; все значения — callable.
- 0 theorem с непустым `external_hypotheses`; 0 `verified` в ID.
- `stage6`/`declared` и freeze fingerprint не изменены.

### 7.2 Negative boundary probes

| Проверка | Результат |
|---|---|
| checker_module | `intvalpy.kernel.proof_carrying` |
| decision rule | `every proof-carrying is_certified calls check_certificate_by_trusted_base` |
| чтение `is_certified` в checker-коде | отсутствует (только docstring + строка decision rule) |
| subclass `dict/list/tuple/str/int/float` в `_plain_exact_builtin_wire` | все 6 отвергнуты до digest/facts |
| exact builtins (`dict/list/tuple/str/int/bool/float/None`) | приняты |
| non-str ключ в dict-wire | отвергнут |
| целочисленные поля Stage 5 (`unit_den/steps/numerator/denominator/down_scaled/up_scaled`) | `type(value) is not int` после `_plain_exact_builtin_wire`, без `_outward_integer` |
| `_outward_integer` | остаётся только в legacy rational/solver путях; в новых Stage 5/WP-4 integer-полях не используется |
| unknown plain-поля `proof.inputs` | игнорируются (факт-рекомпьютинг читает только известные поля) |
| attestation | вне `proof.inputs`, канал `trusted harness observation outside proof.inputs`, тип `Stage5NativeAttestation` (library_sha256 + exported_symbols + Int64 параметры); требует реально загруженный `.so` |
| registry/manifest/toolchain/boundary drift | negative tests (см. AUDIT71/NARROW_AUDIT*) ловят подмену |

---

## 8. Отдельные статусы F-04 / F-05 / D5 / D6

```text
F-04 / C6 : OPEN            — authenticated push и remote cross-platform proof-логи
                              отсутствуют; origin/master = cb1f73f; локальный replay
                              не является доказательством. НЕ закрыт локальным replay.
F-05      : CLOSED_BY_D5    — закрыта явным пользовательским решением D5
                              (proofs/D5_F05_CLOSURE_RECORD.md), а не независимым
                              review. Настоящий dry-run F-05 НЕ переоткрывает и не
                              переклассифицирует.
D5        : ACCEPTED (EXPLICIT_USER_DECISION) — закрывает только F-05/WP-8.
D6        : PENDING         — manifest остаётся "stage6"/"declared"; граница не
                              зафиксирована; completion audit WP-9 не выполнялся.
Level 3   : НЕ ОБЪЯВЛЕН
```

F-04 не считается закрытой из-за локального replay (команды 18–20 воспроизводят
счётчики, но это локальный replay, а не remote job).

---

## 9. Findings

```text
P0/P1/P2/INFO отсутствуют.
```

Технических регрессий на pinned commit `b391242` не обнаружено: Lean replay exit 0,
оба `--check` exit 0, axiom audit без чужих аксиом, boundary negative-probes
честны, workflow-контракт и точное `assertEqual` на месте, 14 OK / 1273 OK
(skipped=3, только Stage 5 native-attestation без `.so`).

Ожидаемые открытые governance-элементы (`F-04/C6 OPEN`, `C10/D6 OPEN`,
strict GATE-3 `BLOCKER`, GATE-4/GATE-5 не пройдены, `D6 PENDING`, Level 3 не
объявлен) — это **статус снимка, а не технический дефект**, поэтому зафиксированы
как отдельные статусы в §8 и оговорка в §11, а не как findings по шаблону CR-xx.

---

## 10. Итоговый verdict (с пометкой dry-run)

```text
verdict: DRYRUN_SCOPED_WITH_F04_OPEN
```

Machine-checked часть подтверждена в scoped sense (C1/C2/C7/C8 CLOSED,
C3/C4/C5 SCOPED_SATISFIED, C9 CLOSED как scoped WP-6 exit record), без технических
P0/P1/P2 регрессий. F-04/C6 и C10/D6 остаются OPEN, поэтому финальный completion
audit невозможен. Это dry-run, а не финальный completion audit.

---

## 11. Явная оговорка

```text
F-04 / C6        : OPEN — push не выполнялся, remote логов нет
F-05             : CLOSED_BY_D5 (явное пользовательское решение; не независимый review)
C10 / D6         : OPEN — manifest остаётся "stage": "stage6", "status": "declared"
strict GATE-3    : BLOCKER
strict GATE-4    : NOT PASSED
strict GATE-5    : NOT PASSED (требует C5, C9, C6, F-04 closed)
Level 3          : НЕ ОБЪЯВЛЕН
```

Настоящий отчёт не заявляет, что F-04 закрыт локальными тестами, что strict
GATE-3/GATE-4/GATE-5 пройдены, что scoped C3/C4/C5 стали strict CLOSED, что
manifest переведён в Level 3, что remote cross-platform job уже зелёный или что
completion review заменяет completion audit WP-9. Fresh-context subagent того же
harness (другой модели) не является human/different-model review. Дальнейшие шаги — только
после повторного разрешения D1 (authenticated push) и реальных remote логов, затем
scoped GATE-5 record, затем WP-9/D6 и completion audit.
