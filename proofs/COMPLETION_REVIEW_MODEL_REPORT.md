# COMPLETION REVIEW MODEL REPORT — WP-8 / F-05

Дата: 2026-11-30.

```text
independence status: REVIEW_NOT_INDEPENDENT
verdict: REVIEW_NOT_INDEPENDENT
```

## 0. Обязательная оговорка

Этот документ — технический model completion replay по схеме
`COMPLETION_REVIEW_SCHEME.md`. Он **не** является human review и **не** является
review другой моделью: ревьюер работает в том же harness (`opencode`) и с тем же
точным model ID (`big-pickle`), что и implementer. Поэтому:

- `F-05` остаётся **OPEN**;
- этот отчёт **не закрывает WP-8/F-05**;
- этот отчёт **не является основанием для Level 3**;
- локальный replay **не заменяет** authenticated push и remote cross-platform
  proof job;
- `F-04/C6`, `C10/D6`, strict GATE-3, GATE-4 и GATE-5 остаются открытыми;
- manifest остаётся `"stage": "stage6"`, `"status": "declared"`;
- `ORACLE_NON_CLAIMS`, freeze-tag, toolchain pin и `excluded_claims` не изменены.

---

## 1. CR1 — снимок и аудит-трейл

Pinned commit и состояние проверены командами из §1 схемы.

| Команда | Результат |
|---|---|
| `git rev-parse HEAD` | `b3912425299fe6c25deffaec19e913fd54c364b7` |
| `git rev-parse HEAD^` | `501f0405609a278589bc82aed7d88c6a4c30f2b8` |
| `git show -s --format='%s%n%an <%ae>%n%aI%n%cI' HEAD` | `Enforce exact proof workflow module list`; `Serguei V. Ignatov <sergign60@gmail.com>`; author/commit date `2026-11-30T10:23:11+07:00` |
| `git status --short --untracked-files=no` | пусто |
| `git diff --check` | exit `0` |
| `git status -sb` | `## master...origin/master [ahead 236]`; много untracked журнальных/аудитных документов |
| `test -d build` | отсутствует |
| `test -e intvalpy/kernel/interval_arithmetics.cpp` | отсутствует |

Итог CR1: pinned commit совпадает, parent совпадает, tracked-дерево чистое,
build-артефактов нет. Единственное изменение репозитория в ходе этого review —
создание настоящего untracked отчёта.

---

## 2. Идентичность и изоляция ревьюера

| Поле | Значение |
|---|---|
| Тип ревьюера | `model` |
| Provider | `opencode` |
| Точный model ID | `big-pickle` |
| Дата запуска | `2026-11-30` |
| Способ изоляции | новый context/session, без общего интерактивного history с implementer; выданы зафиксированные package inputs |
| Предыдущее знакомство с implementer-сессией | косвенное — через переданный checkpoint/аудитные артефакты; не принималось как независимое доказательство |
| Human review | нет |
| Different-model review | нет |
| Fresh-context subagent того же harness/модели | да |
| Итог по §2.1 | `REVIEW_NOT_INDEPENDENT` |
| `AUDIT03` как кандидат | сильнейший different-model кандидат (GLM-5.3), но не принят: явного решения D5 нет |
| D5 | `PENDING` — требуется явное решение пользователя/governance |

Выданные входные материалы: перечень из `proofs/WP8_INPUT_PACKAGE.md` §2,
включая `COMPLETION_REVIEW_SCHEME.md`, `GAP_AUDIT_SCHEME.md`,
`GAP_LEVEL3_PLAN.md`, три `GAP_AUDIT*_REPORT.md`, `AUDIT69`–`AUDIT71`, narrow-audit
отчёты, `WP8_INPUT_PACKAGE.md`, ADR `0400cc6`/`6eef43e`, package documents,
`CURRENT_DESC.md` (только как журнал), `proofs/README.md`, theorem
registry/manifest/toolchain, lean-toolchain/lake files, generated specs,
`proof.yml`, `tests.yml`, `build_wheels.yml`, `proof_carrying.py`, kernel exports,
Stage 5 oracle/reference modules, `test/test_*.py`, `setup.py`, `pyproject.toml`.

Дополнительно использованы только локальные replay-скрипты в `/tmp/opencode`,
созданные этим review (`completion_review_gen_probe.py`,
`completion_review_boundary_probe.py`, module list и логи). Они не являются
артефактами доказательства и не изменяют репозиторий.

---

## 3. CR2 — C1–C10, scoped и strict

| ID | scoped | strict | Основание |
|---|---|---|---|
| C1 | `CLOSED` | `CLOSED` | Lean definitions и 83 manifest-теоремы покрывают `IR`/`KR`, `empty`/`NaI`/decorations в заявленной scoped модели |
| C2 | `CLOSED` | `CLOSED` | machine-checked арифметика и inclusion laws; `lake build IntvalpyKernel` exit `0`, 18442 jobs |
| C3 | `SCOPED_SATISFIED` | `PARTIAL` | binary64/элементарные функции machine-checked в finite-model sense; compiled IEEE conformance остаётся non-claim |
| C4 | `SCOPED_SATISFIED` | `OPEN` | executable checker/model replay есть, но связанная compiled IEEE-754 модель не доказана |
| C5 | `SCOPED_SATISFIED` | `OPEN` | Stage 5 role/order/wire/attestation slices честно ограничены; conformance реального compiled ядра не закрыт |
| C6 | `OPEN` | `OPEN` | authenticated push и remote логи отсутствуют; workflow source contract зелёный локально |
| C7 | `CLOSED` | `CLOSED` | `manage_theorem_manifest.py --check` и `generate_proof_specs.py --check` exit `0` на pinned commit |
| C8 | `CLOSED` | `CLOSED` | project-specific axioms отсутствуют; только `{Classical.choice, propext, quot.sound}` |
| C9 | `CLOSED` | `OPEN` | C9 принят как scoped WP-6 exit record; strict GATE-3 остаётся `BLOCKER`, поэтому strict снятие гипотез не объявляется |
| C10 | `OPEN` | `OPEN` | manifest остаётся `stage6`/`declared`; D6 и completion audit WP-9 не выполнены |

Scoped-удовлетворение C3/C4/C5 **не** превращается в strict `CLOSED`.

---

## 4. CR3 — Lean replay, manifest, docs и axiom audit

### 4.1 Команды и exit-коды

Рабочий каталог для replay: `/tmp/opencode`; интерпретатор
`/tmp/opencode/intvalpy-venv/bin/python`; env
`INTVALPY_SOURCE_ROOT=/home/serg/WORK/intvalpy`,
`PYTHONPATH=/home/serg/WORK/intvalpy/test`, `MPLBACKEND=Agg`.

| Команда | Exit | Вывод/счётчик |
|---|---:|---|
| `cd /home/serg/WORK/intvalpy/proofs && PATH=/home/serg/.elan/toolchains/leanprover--lean4---v4.36.0/bin:$PATH /home/serg/.elan/toolchains/leanprover--lean4---v4.36.0/bin/lake build IntvalpyKernel` | `0` | `Build completed successfully (18442 jobs).` |
| `/tmp/opencode/intvalpy-venv/bin/python proofs/manage_theorem_manifest.py --check` | `0` | `theorem manifest is current: /home/serg/WORK/intvalpy/proofs/theorem_manifest.json` |
| `cd /tmp/opencode && /tmp/opencode/intvalpy-venv/bin/python /home/serg/WORK/intvalpy/doc/generate_proof_specs.py --check` | `0` | `generated document is current: /home/serg/WORK/intvalpy/doc/src/proof_specs.rst` |
| `lake env lean /tmp/opencode/completion_review_axioms.lean` | `0` | 80 lake roots imported; 176 публичных theorem `#print axioms`, 1 private пропущен; `depends on axioms` — 166 строк; `error` — 0 |

Запуск `doc/generate_proof_specs.py --check` из checkout без env закончился
`ModuleNotFoundError: intvalpy.kernel.interval_arithmetics` (ожидаемо: в checkout
нет скомпилированного расширения); корректный replay из `/tmp/opencode` с
установленным wheel завершился exit `0`.

### 4.2 Счётчики заморозки

| Счётчик | Значение |
|---|---:|
| `manifest["theorems"]` | 83 |
| registry theorems | 83 |
| `manifest["proof_files"]` | 81 |
| `.lean`-файлы в `proofs/kernel/` | 81 |
| `allowed_bound_claims` | 78 |
| distinct bound claims в manifest | 78 |
| distinct bound claims в registry | 78 |
| `verified`-ID | 0 |
| theorem с непустым `external_hypotheses` | 0 |
| freeze fingerprint | `04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031` |

Allowed axioms из `proofs/toolchain.json`: `Classical.choice`, `propext`,
`quot.sound`.

Manifest axiom histogram:

```text
(Classical.choice, propext, quot.sound) : 80
(propext,)                              : 2
(propext, quot.sound)                   : 1
```

Full Lean axiom probe (после нормализации `Quot.sound` → `quot.sound`):

```text
(Classical.choice, propext, quot.sound) : 156
(propext,)                              : 8
(propext, quot.sound)                   : 2
nonstandard                             : 0
```

`grep -R -n -E '\b(sorry|admit|unsafe)\b|\+native' proofs/kernel/*.lean` — пусто.
Те же forbidden-токены отсутствуют в `proofs/lakefile.toml`, `lean-toolchain`,
`manage_theorem_manifest.py`, `doc/generate_proof_specs.py` и `proof.yml`.

Итог CR3: technical pass. Это не подтверждает remote CI и не закрывает F-04.

---

## 5. CR4 — proof-carrying boundary (G2)

### 5.1 Цепочка claim → theorem → checker → spec → registry → manifest → docs

Проверено скриптом replay на installed wheel:

- 83 ID в registry и manifest совпадают;
- для всех 83 ID поля `bound_claim`, `proof_file`, `trusted_axioms`,
  `external_hypotheses`, `excluded_claims` совпадают registry ↔ manifest;
- все 83 theorem ID и все 78 bound claim присутствуют в
  `doc/src/proof_specs.rst`;
- все 78 registry-claim имеют live callable в `trusted_base_checkers()`;
- `trusted_base_claims()` содержит 101 зарегистрированный claim; все значения —
  callable;
- 9 точечных проверенных соответствий live dispatch (bridge, Stage 5 reference,
  extracted/exported endpoint, bridge role, wire serialization, rational witness
  role, bridge-case core, preconditioning core) — `is` equality с ожидаемыми
  callables.

### 5.2 Negative boundary probes

| Проверка | Результат |
|---|---|
| `checker_module` | `intvalpy.kernel.proof_carrying` |
| decision rule | `every proof-carrying is_certified calls check_certificate_by_trusted_base` |
| Чтение `is_certified` в executable-коде | отсутствует; grep находит только docstring и строку decision rule |
| Subclasses `dict/list/tuple/str/int/bool/float` | отвергаются `_plain_exact_builtin_wire` до digest/facts |
| Подмена claim/hash/version/envelope | negative tests rejection |
| Неизвестные plain-поля `proof.inputs` | игнорируются |
| Неизвестные non-plain поля | отвергаются до digest |
| Новые целочисленные поля | `type(x) is int` после plaintext wire (например `proof_carrying.py:4976`, `5151`, `6014`, `6261`, `6309`) |
| `_outward_integer` в новых Stage 5/WP-4 integer-полях | не используется; остаётся только в старых путях |
| Attestation | вне `proof.inputs`, канал `trusted harness observation outside proof.inputs`; требует реально загруженный `.so` и rejects скопированные публичные pin-значения |
| Copied public pins в сертификате | не меняют acceptance (`test_public_pins_in_the_certificate_cannot_replace_attestation`) |
| Registry checker drift | negative tests ловят подмену callable и wrapper |

Фокусные replay-наборы (installed wheel):

```text
test_stage5_wire_serialization        Ran 24 tests  OK
test_stage5_exported_endpoint_order   Ran 36 tests  OK
test_binary64_checker_wire_hardening  Ran 11 tests  OK
test_rational_witness_role            Ran 26 tests  OK
test_generated_proof_specs            Ran 75 tests  OK
test_theorem_manifest                 Ran 23 tests  OK
итого                                 Ran 195 tests OK
```

Итог CR4: technical pass в scoped sense. Он не превращает Stage 5 role slices в
доказательство conformance реального compiled ядра.

---

## 6. CR5 — external hypotheses и live boundary (G3)

Проверено скриптом `completion_review_boundary_probe.py` (exit `0`):

| Проверка | Результат |
|---|---|
| Живые `external_hypotheses` | ровно 2 |
| Scope-token 1 | `legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path` |
| Scope-token 2 | `other_transcendental_paths_are_outside_machine_checked_kernel_scope` |
| Широкий token `proof_inputs_faithfully_serialize_the_mathematical_objects` | отсутствует |
| Широкий token `rational_enclosures_for_exp_log_sin_and_cos_are_sound` | отсутствует |
| Глобальных `excluded_claims` | ровно 10 |
| WP-6 spec-local `excluded_claims` | ровно 9 |
| 9 токенов byte-for-byte | совпадают в spec code, registry, manifest, generated docs и `POST_STAGE6_RATIONAL_WITNESS_ROLE.md` |
| `ORACLE_NON_CLAIMS` | ровно 5: `cython_conformance`, `compiled_binary64_conformance`, `verified_kernel_implementation`, `full_binary64_coverage`, `out_of_range_enclosure` |
| Manifest stage/status | `stage6` / `declared` |
| Freeze fingerprint | `04da84aa…fd5031`, не изменён |

Третья исходная гипотеза (`cython_conformance_is_a_regression_bridge_not_a_kernel_proof`)
удалена; первая и вторая сужены. Scope-token — declaration границы, а не proof
soundness других transcendental paths.

Итог CR5: technical pass. Разделения strict-статуса не производится.

---

## 7. CR6 — workflow contract и replay

### 7.1 Source contract `.github/workflows/proof.yml` на `b391242`

| Проверка | Результат |
|---|---|
| matrix | `ubuntu-latest`, `windows-latest`, `macos-latest` |
| Python setup | `actions/setup-python@v5`, `python-version: "3.12"` |
| Шагов `run:` | 8 |
| `shell: bash` | 8 из 8 |
| `continue-on-error:` | 0 |
| строк `  if:` | 0 |
| `pytest` | 0 |
| `python -W ignore -m unittest` | ровно 1 |
| Уникальных модулей в suite | 45 = 19 WP-2 + 11 WP-3 + 6 WP-4/WP-6 + 9 WP-5; требование G4 о 19 proof-модулях выполнено с запасом |
| Порядок шагов | manifest check → pinned Lean → `lake build IntvalpyKernel` → generated specs check → proof suite |
| Installed package outside checkout | `/tmp/opencode/intvalpy-venv/lib/python3.12/site-packages/intvalpy/__init__.py` |
| Stage 5 native build | только в Ubuntu-only `.github/workflows/tests.yml` (`build_stage5_reference.sh`, `INTVALPY_STAGE5_REFERENCE_LIBRARY`) |
| `test_proof_ci_workflow_contract.py` | точное `assertEqual` между workflow-списком и `PROOF_MODULES` (не включённость) |

### 7.2 Replay

```text
INTVALPY_SOURCE_ROOT=/home/serg/WORK/intvalpy \
PYTHONPATH=/home/serg/WORK/intvalpy/test MPLBACKEND=Agg \
/tmp/opencode/intvalpy-venv/bin/python -m unittest test_proof_ci_workflow_contract
→ Ran 14 tests ... OK

45 модулей, извлечённые из proof.yml и запущенные через xargs с тем же env:
/tmp/opencode/intvalpy-venv/bin/python -W ignore -m unittest <45 modules>
→ Ran 1273 tests in 9.576s ... OK (skipped=3)
```

Verbose replay показал, что skip'ы — ровно:

```text
test_extracted_endpoints_pass_the_stage5_certificate_checker
test_binding_is_not_presented_as_a_verified_artifact
test_extracted_endpoints_match_pure_reference
```

все с причиной `Stage 5 reference library has not been built`. Других skip/failure
нет. Первая локальная попытка сборки аргументов suite через `MODULE_COUNT=$(...)`
дала `MODULE_COUNT=1` и exit `1` из-за shell-quoting; она не является finding по
артефакту. Корректный replay через `xargs` завершился exit `0`.

Итог CR6: local workflow contract и suite replay — pass. Remote job не
запускался; authenticated push не выполнялся; логи отсутствуют.

---

## 8. CR7 — ответы G0–G5

**G0. Достаточно ли данных для завершения Level 3?**

- machine-checked в scoped sense — да: Lean build, manifest/docs checks, axiom
  audit и 83/78/81 счётчики совпали.
- strict conformance — нет: C4/C5 strict `OPEN`, non-claims сохранены.
- CI-доказательства — нет: только source contract и локальный replay; remote
  логов нет.
- независимый review — нет: настоящий ревьюер той же модели/harness, F-05 OPEN.
- external hypotheses — в scoped sense сняты/сужены; broad-токены отсутствуют.
- manifest `declared` → Level 3 — нет: D6 не принят.

Итог G0: machine-checked часть готова в scoped sense; Level 3 не готов из-за
F-04/C6, F-05 и C10/D6.

**G1. Полнота перечня оставшихся работ.**

Категории coverage, boundary semantics, division/zero divisors, IEEE-754 model,
elementary functions, compiled conformance, solver theorems, end-to-end pipeline,
CI, external review, manifest/docs governance учтены. C3/C4/C5 разделены на
scoped и strict; scoped satisfaction не выдана за strict closure.

**G2. Честность proof-carrying slices.**

См. CR4. Цепочка claim→theorem→checker→spec→registry→manifest→docs проверена;
checker не читает solver-flag; wire-подмены отклоняются; negative tests ловят
drift; attestation вне `proof.inputs`. Проблем технического уровня не найдено.

**G3. External hypotheses.**

См. CR5. Два scope-token, 10 глобальных exclusions, 9 WP-6 spec-local
exclusions, 5 oracle non-claims, freeze-tag stable.

**G4. Требования F-04 и F-05.**

F-04/C6: нет authenticated push, нет remote логов для pinned post-WP-8 commit,
нет привязки job-логов к commit hash. F-05: требуется human или different-model
review; настоящий replay таким не является; `AUDIT03` требует явного D5.

**G5. Порядок закрытия.**

Порядок из `GAP_AUDIT_SCHEME.md` §4 сохранён: scoped ADR/exit record → WP-8
preparation → (D1 push) → независимый review → final remote proof-run на
post-WP-8 commit → scoped GATE-5 record → WP-9/D6 → completion audit → Level 3.
Настоящий отчёт не пропускает ни один шаг и не объявляет скрытый переход.

---

## 9. CR8 — отдельные статусы

```text
F-04/C6 : OPEN — authenticated push и remote логи отсутствуют; локальный
          replay не является доказательством.
F-05    : NOT CLOSED / OPEN — independence status REVIEW_NOT_INDEPENDENT;
          настоящий отчёт не является human/different-model review.
D5      : PENDING — явного пользовательского решения по AUDIT03 нет.
D6      : PENDING / OPEN — manifest остаётся stage6/declared.
Level 3 : НЕ ОБЪЯВЛЕН.
```

---

## 10. Findings

### Finding CR-01

```text
Finding ID: CR-01
Severity: P1
Criterion: F-05 / D5
Artifact: §2 COMPLETION_REVIEW_SCHEME.md; reviewer identity
Evidence: provider=opencode, model ID=big-pickle, fresh-context subagent of the
          same harness/model; verdict REVIEW_NOT_INDEPENDENT
Problem: F-05 cannot be closed by a same-model/same-harness replay.
Why it matters: treating this report as independent review would be an overclaim.
Closure action: human review or different-model review with documented isolation,
          or explicit user D5 decision accepting AUDIT03.
Confidence: high
```

### Finding CR-02

```text
Finding ID: CR-02
Severity: P1
Criterion: F-04 / C6
Artifact: git status -sb; .github/workflows/proof.yml; absence of remote logs
Evidence: ## master...origin/master [ahead 236]; only local unittest replay
          (14 OK; 1273 OK, skipped=3); no authenticated push was performed
Problem: C6 requires a real post-WP-8 remote cross-platform proof job and logs.
Why it matters: local replay cannot establish cross-platform CI completion.
Closure action: explicit D1 authorization, authenticated push of the fixed commit,
          collect ubuntu/windows/macos proof.yml job logs bound to commit hash.
Confidence: high
```

### Finding CR-03

```text
Finding ID: CR-03
Severity: P1
Criterion: C10 / D6
Artifact: proofs/theorem_manifest.json stage/status
Evidence: "stage": "stage6", "status": "declared"; fingerprint 04da84aa...
Problem: new governance boundary is not fixed in manifest/docs/journal by D6.
Why it matters: Level 3 declaration before D6/completion audit is an overclaim.
Closure action: scoped GATE-5 record, then WP-9/D6 governance decision with hashes.
Confidence: high
```

### Finding CR-04

```text
Finding ID: CR-04
Severity: P1
Criterion: G0 / C3 / C4 / C5
Artifact: scoped statuses in §3; GATE-3 strict
Evidence: C3 scoped SCOPED_SATISFIED / strict PARTIAL; C4/C5 scoped
          SCOPED_SATISFIED / strict OPEN; non-claims retained
Problem: strict GATE-3 is still a BLOCKER, GATE-4/GATE-5 not passed.
Why it matters: scoped satisfaction must not be presented as strict conformance.
Closure action: separate Stage 3/4/5 formal conformance tracks and ADRs.
Confidence: high
```

P0, P2 и INFO findings отсутствуют. Все перечисленные findings — ожидаемые
governance/evidence gaps, не технические регрессии pinned commit.

---

## 11. CR9 — честность формулировок

Настоящий отчёт **не** заявляет:

- что F-04 закрыт локальными тестами;
- что strict GATE-3/GATE-4/GATE-5 пройдены;
- что scoped C3/C4/C5 стали strict `CLOSED`;
- что manifest переведён в Level 3;
- что remote cross-platform job уже зелёный;
- что completion review заменяет completion audit WP-9;
- что `CURRENT_DESC.md` или исторические GAP-отчёты сами по себе доказывают
  независимость;
- что scope-token доказывают soundness всех transcendental paths;
- что три skip-теста означают отсутствие Stage 5 native attestation в принципе
  (они ожидаемо пропущены без `.so` в кросс-платформенном job).

---

## 12. Итоговый verdict

```text
independence status: REVIEW_NOT_INDEPENDENT
verdict: REVIEW_NOT_INDEPENDENT
```

Технический scoped replay завершён без технических P0/P2/INFO. При этом F-05
остаётся OPEN, потому что ревьюер той же модели/harness не удовлетворяет §2
схемы. F-04/C6 и C10/D6 остаются OPEN по отсутствию remote логов и D6.
Level 3 не объявлен. Рекомендуемый следующий шаг — назначить human или
different-model reviewer либо зафиксировать явное D5-решение пользователя.

Отчёт создан как untracked `proofs/COMPLETION_REVIEW_MODEL_REPORT.md`; коммит,
push, переключение веток, пересборка wheel, запуск `pytest` и изменение исходных
файлов не выполнялись.
