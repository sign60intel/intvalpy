# COMPLETION AUDIT — final C1–C10 (scoped + strict)

Дата: 2026-12-01.
Тип: финальный completion audit после WP-9/D6. Это **не** объявление Level 3
и **не** независимый human/different-model review. F-05 остаётся закрытой
волевым решением D5; настоящий аудит её не переоткрывает и не переклассифицирует.

## 1. Pinned snapshot

```text
audit HEAD        : 4545897bc484c1c7d4362f7884722520c382d735
                    Record D6 push: personal master 1171aa5 and stage6-scoped-only-freeze
audit parent      : 1171aa51319c6a1c98611a4262395477b29c351c
                    Apply D6 scoped_only boundary after scoped GATE-5
personal/master   : 1171aa5 (audit HEAD локально впереди на 1 docs-only коммит; push HEAD — отдельным решением владельца)
personal tag      : stage6-scoped-only-freeze → 1171aa5 (d996ac6, на remote есть)
origin/master     : cb1f73fc7b3a5b46f19edd489afad4e3ea8f2151 (не тронут)
audit date        : 2026-12-01
tracked tree      : clean
git diff --check  : exit 0
```

Дельта `1171aa5 → 4545897` — только boundary-docs (`D6_SCOPED_ONLY_RECORD.md`,
`SCOPED_COMPLETION_RECORD.md` фиксируют факт push). Lean-код, toolchain,
registry, manifest proof bytes не тронуты; fingerprint не менялся. Поэтому
authenticated proof-логи на `2db62bd` остаются применимыми как machine-checked
содержимое; строгое SHA-совпадение HEAD с proof-run потребовало бы нового
proof-run — отдельное решение, не часть настоящего аудита.

## 2. Identity и изоляция

```text
reviewer type     : model, тот же harness/контекст, что implementer (Muse Spark, OpenCode)
isolation         : нет fresh-context/human/different-model изоляции
independence claim : НЕ ЗАЯВЛЯЕТСЯ
F-05 basis        : CLOSED_BY_D5 (EXPLICIT_USER_DECISION), настоящий аудит её не трогает
```

По `COMPLETION_REVIEW_SCHEME.md §2.1` настоящий отчёт является техническим
replay + governance-сверкой, а не независимым review. Это не finding —
граница зафиксирована явно.

## 3. Evidence anchor (authenticated remote)

```text
SHA               : 2db62bd9f06f159739e0897cedfc0937bd5a6e09 (предок audit HEAD через 094aa6b, 1171aa5)
remote            : https://github.com/sign60intel/intvalpy.git (личный fork)

Proof run         : https://github.com/sign60intel/intvalpy/actions/runs/46552385437
                    completed / success
                    ubuntu-latest : job 142318792115, success 01:19:19Z → 01:23:21Z
                    macos-latest  : job 142318792414, success 01:19:20Z → 03:40:10Z
                    theorem manifest is current; Ran 1271 tests — OK (skipped=4);
                    Check generated proof specifications — success

Tests run         : https://github.com/sign60intel/intvalpy/actions/runs/46552380834
                    completed / success; Ran 3176 tests — OK; ITF1788 — OK
                    library-sha256 c4b4a2dddb9abd8fec158cfae37ee0f53e0fc6027832fbff2024ef7595bb5ba0

Логи              : /tmp/opencode/tests_2db62bd.log
                    /tmp/opencode/proof_ubuntu_2db62bd.log
                    /tmp/opencode/proof_macos_2db62bd.log
                    (загружены через authenticated gh api; локальный replay как evidence не используется)
```

D6-коммиты (`094aa6b` RAG tooling, `1171aa5` governance transition,
`4545897` push-record) не меняют Lean/toolchain/proof bytes, поэтому
машинно-проверенное содержимое логов применимо к audit HEAD. Fingerprint
`04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031` совпадает
в manifest, логах и реестре.

## 4. Локальный replay (технический evidence)

```text
lake build IntvalpyKernel (pinned leanprover/lean4:v4.36.0) : Build completed successfully (18442 jobs)
manage_theorem_manifest.py --check                          : theorem manifest is current (exit 0)
generate_proof_specs.py --check (installed wheel, /tmp/opencode) : generated document is current (exit 0)
test_theorem_manifest.py        : Ran 23 tests — OK
test_generated_proof_specs.py   : Ran 75 tests — OK
test_proof_ci_workflow_contract.py : Ran 16 tests — OK
полный unittest (installed wheel) : Ran 3156 tests — OK (skipped=4)
```

Skip-ы: только Stage 5 native-attestation без `.so`. Python-команды для
`generate_proof_specs` и полного suite выполнялись из `/tmp/opencode` через
`/tmp/opencode/intvalpy-venv/bin/python` против installed wheel (не `pytest`,
wheel не пересобирался).

## 5. Axiom audit и счётчики заморозки

```text
manifest stage/status : stage6 / scoped_only
manifest theorems     : 83
registry theorems     : 83 (совпадают)
manifest proof_files  : 81
.lean файлов proofs/kernel : 81
allowed bound claims  : 78 (toolchain ↔ manifest ↔ registry, совпадение в обе стороны)
freeze fingerprint    : 04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031 (без изменений)
lean-toolchain        : leanprover/lean4:v4.36.0
trusted_axioms histogram:
  (Classical.choice, propext, quot.sound) : 80
  (propext,)                              : 2
  (propext, quot.sound)                   : 1
nonstandard/project axioms : 0
theorems with nonempty external_hypotheses : 0
theorem_id containing 'verified' : 0
forbidden (sorry/admit/unsafe/+native) : 0
'axiom' declaration : 0
live checkers / claims : 101 / 101, все callable
ORACLE_NON_CLAIMS : 5 (cython_conformance, compiled_binary64_conformance,
  verified_kernel_implementation, full_binary64_coverage, out_of_range_enclosure)
live external_hypotheses : 2
  legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path
  other_transcendental_paths_are_outside_machine_checked_kernel_scope
global excluded_claims : 10
WP-6 spec-local excluded : 9, byte-identical
live scope tokens : 2
library_sha256 : c4b4a2dd... (без изменений)
```

## 6. Таблица C1–C10 (scoped / strict)

| ID | Exit criterion | scoped | strict |
|---|---|---|---|
| C1 | полная формальная модель `IR`/`KR` с `empty`/`NaI`/decorations | CLOSED | CLOSED |
| C2 | machine-checked все арифметические операции и inclusion laws | CLOSED | CLOSED |
| C3 | machine-checked outward rounding и элементарные функции | SCOPED_SATISFIED | PARTIAL |
| C4 | executable/связанная IEEE-754 модель | SCOPED_SATISFIED | OPEN |
| C5 | proof conformance реального compiled ядра | SCOPED_SATISFIED | OPEN |
| C6 | реальный cross-platform CI proof job | CLOSED_BY_D7 | OPEN (Windows deferred) |
| C7 | manifest и generated docs `--check` зелёные | CLOSED | CLOSED |
| C8 | project-specific axioms отсутствуют | CLOSED | CLOSED |
| C9 | external hypotheses сняты или явно сужены | CLOSED как scoped WP-6 exit record | OPEN при strict GATE-3 BLOCKER |
| C10 | новая граница зафиксирована в manifest/docs | CLOSED_BY_D6 | CLOSED (настоящим аудитом подтверждено) |

Основания:

- **C1/C2** — `lake build` 18442 jobs OK; 83 теоремы покрывают `IR`/`KR`,
  `empty`/`NaI`/decorations; 78 bound claims ↔ 101 live checkers.
- **C3** — directed/outward bounds, binary64 positive-normal, zero/subnormal,
  out-of-range, `fenv`-независимость и четыре rational-witness enclosure
  machine-checked (ADR `0400cc6` §1). Non-claims `IEEE_754_rounding`,
  `machine_checked_transcendental_theorems`, `machine_checked_series_remainders`,
  `full_binary64_conformance` сохранены → strict PARTIAL.
- **C4** — executable bitwise binary64-модель на `Nat`/`Bool`/`Fraction`,
  связана через exact built-in wire checker'ы. Host-`double`/LLVM/C/Cython
  conformance не заявлена → strict OPEN.
- **C5** — D4 вариант C (extracted kernel + Python binding), Stage 5
  endpoint/exported order, bridge role, wire serialization; reference library —
  regression mirror. `verified_compiled_kernel`,
  `stage5_extracted_kernel_implementation`, `extracted_c_binary_conformance`,
  `compiled_fenv_conformance`, `verified_libm_conformance` исключены →
  strict OPEN.
- **C6** — scoped CLOSED_BY_D7: Ubuntu+macOS authenticated success
  `46552385437` принят владельцем до Level 4. Strict OPEN: Windows proof
  отсутствует (`WINDOWS_PROOF_DEFERRED.md`), три ОС не заявлены. Настоящий
  аудит уточняет строку `SCOPED_COMPLETION_RECORD.md §4`, где оба столбца
  стояли `CLOSED_BY_D7`: strict-столбец следует читать как OPEN до возврата
  Windows на Level 4.
- **C7** — оба `--check` exit 0 на audit HEAD (§4).
- **C8** — только `{Classical.choice, propext, quot.sound}` (§5).
- **C9** — scoped CLOSED как WP-6 exit record (2 scope-токена, 10 global, 9
  spec-local byte-identical). Strict OPEN: GATE-3 остаётся BLOCKER.
- **C10** — scoped CLOSED_BY_D6 (`stage6`/`scoped_only`, docs
  пересгенерированы, tag `stage6-scoped-only-freeze` запушен). Strict CLOSED:
  настоящий аудит подтверждает фиксацию границы без расширения
  claims/non-claims и без `verified`.

Scoped-удовлетворение C3/C4/C5 **не** превращается в strict CLOSED.

## 7. Ответы G0–G5

**G0 — достаточно ли данных.** Machine-checked в scoped sense — да (§4–§5).
Strict conformance — нет по design (C3 PARTIAL, C4/C5 OPEN, C9 OPEN при
BLOCKER). CI — да в scoped sense D7 (Ubuntu+macOS), нет в strict three-OS
sense. Independence — нет (см. §2); F-05 держится на D5. Governance — да
(D6 применён, tag запушен). **Итог: scoped Level 3 готов к формулировке после
отдельного решения; strict Level 3 не готов.**

**G1 — полнота.** Категории formal kernel coverage, boundary semantics,
division/zero divisors, IEEE-754 model and rounding, elementary functions,
compiled conformance, solver theorems, end-to-end pipeline, CI, external review,
manifest/docs governance учтены. Scoped/strict разделены; скрытых переходов нет.

**G2 — честность proof-carrying.** Цепочка
claim→theorem→checker→spec→registry→manifest→docs проверена живыми вызовами
(§4–§5). Checker не читает `is_certified`; wire-подмены subclass отвергаются;
integer-поля — `type(x) is int` после `_plain_exact_builtin_wire`;
unknown `proof.inputs` игнорируются; attestation вне `proof.inputs`, требует
реально загруженный `.so`. Exclusion list не слабее theorem statement.

**G3 — external hypotheses.** 2 scope-токена, 10 global excluded, 9 WP-6
spec-local byte-identical, `ORACLE_NON_CLAIMS` ровно 5, fingerprint/tag-цепочка
без изменений кроме governance-статуса (§5).

**G4 — F-04/F-05.** F-04/C6 CLOSED_BY_D7 (scoped), strict OPEN (Windows
deferred). F-05 CLOSED_BY_D5 (волевое решение, не independent review).
Настоящий аудит ни то, ни другое не переоткрывает.

**G5 — порядок.** Порядок `GAP_LEVEL3_PLAN.md §4` соблюдён:
WP-5 → WP-6 → GATE-5 (scoped) → WP-8 → WP-9/D6 → completion audit (настоящий
документ). Следующий шаг — отдельное решение о формулировке Level 3.

## 8. Workflow-контракт

```text
proof.yml matrix      : ubuntu-latest, macos-latest (windows-latest deferred, WINDOWS_PROOF_DEFERRED.md)
build_wheels.yml      : ubuntu-latest, windows-latest, macos-latest (колёса Windows продолжают собираться)
unittest invocations  : ровно 1
PROOF modules         : 45 = 19 WP-2 + 11 WP-3 + 6 WP-4/WP-6 + 9 WP-5 (+ manifest/docs/contract обвязка)
contract test         : Ran 16 tests — OK (deferral tokens Level 4 / F-04 / Level 3 на месте)
proof suite (remote)  : Ran 1271 tests — OK (skipped=4) на обеих ОС
```

Деферрал оформлен явно (`DEFERRED_PROOF_OS`, `DEFERRAL_DOC`); любое другое
расхождение матриц валит контракт-тест.

## 9. Findings

```text
P0/P1/P2 : отсутствуют
INFO-01  : evidence anchor SHA (2db62bd) ≠ audit HEAD (4545897); дельта — только
           RAG tooling (094aa6b), D6 governance transition (1171aa5) и push-record
           (4545897). Lean/toolchain/proof bytes и fingerprint не менялись.
           Строгое SHA-совпадение потребовало бы нового proof-run — отдельное решение.
INFO-02  : Windows proof deferred until Level 4; strict C6 OPEN по design до возврата Windows.
INFO-03  : reviewer не независимый (тот же harness); F-05 держится на D5, настоящий
           аудит независимости не заявляет.
INFO-04  : SCOPED_COMPLETION_RECORD.md §4 столбец strict для C6 читается настоящим
           аудитом как OPEN (уточнение, не смена evidence).
```

## 10. Verdict

```text
COMPLETION_AUDIT_SCOPED_PASS
GATE-5 scoped  : PASSED (подтверждён)
GATE-5 strict  : NOT PASSED
GATE-3 strict  : BLOCKER (подтверждён)
GATE-4 strict  : NOT PASSED
C10 / D6       : CLOSED_BY_D6 (scoped), CLOSED (strict, настоящим аудитом)
Level 3 wording: NOT DECLARED настоящим аудитом; ALLOWED только отдельным явным
                 решением владельца после настоящего PASS
Windows        : DEFERRED UNTIL LEVEL 4
manifest       : "stage": "stage6", "status": "scoped_only" (без verified)
```

Настоящий аудит не меняет manifest, не добавляет `verified`, не расширяет
claims/non-claims, не трогает `library_sha256`, ADR и attested artifact, не
делает Windows проверенным, не переводит strict C3/C4/C5/C9 в пройденные.

## 11. Следующий шаг

Единственный оставшийся шаг до формулировки:

```text
отдельное явное решение владельца: разрешить формулировку
«Level 3 реализован machine-checked kernel в заявленном объёме»
```

После него — обновление `SCOPED_COMPLETION_RECORD.md`/`CURRENT_DESC.md`
без смены machine-checked содержимого. Возврат Windows — на Level 4 по
`proofs/WINDOWS_PROOF_DEFERRED.md`.
