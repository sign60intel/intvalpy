# COMPLETION_REVIEW_SCHEME — схема model completion review (WP-8 / F-05)

Дата: 2026-11-30.

Эта схема описывает, как провести **независимый completion review** WP-8 и
какой отчёт должен получиться. Она не является самим review, не закрывает F-05
автоматически, не меняет manifest и не объявляет Level 3.

Документ untracked; коммит и push аудитор/reviewer не выполняет.

---

## 0. Что это и чем не является

Completion review отвечает на один вопрос:

> Можно ли считать F-05 закрытым на основании задокументированного
> независимого review входного пакета по C1–C10?

Он отличается от:

- **GAP audit** (`GAP_AUDIT_SCHEME.md`) — поиск расхождений в трёх отчётах;
- **узкого аудита** (`NARROW_AUDIT_SCHEME.md`) — проверки одного fix-диффа;
- **completion audit WP-9/C10** — финальная governance-процедура после D6;
- **remote proof-run** — реальные cross-platform логи для F-04/C6.

Даже положительный completion review **не** закрывает F-04/C6, **не** меняет
manifest `stage6`/`declared` и **не** даёт права формулировать «Level 3
реализован».

Текущее состояние на дату схемы:

```text
pinned commit      : b3912425299fe6c25deffaec19e913fd54c364b7
GAP-04/P2          : FIX ACCEPTED (501f040, AUDIT70)
NA-01 INFO         : FIX ACCEPTED (b391242, AUDIT71)
F-04/C6            : OPEN — push отменён, remote логов нет
F-05               : OPEN — независимый review ещё не принят
C10/D6             : OPEN — manifest остаётся stage6/declared
Level 3            : НЕ ОБЪЯВЛЕН
```

---

## 1. Триггер и входной снимок

Review начинается только после:

1. явного запроса пользователя на model/human completion review;
2. фиксации pinned commit и package inputs;
3. завершения технических узких аудитов `AUDIT70` и `AUDIT71`.

Reviewer обязан зафиксировать:

```text
git rev-parse HEAD
git rev-parse HEAD^
git status --short --untracked-files=no
git diff --check
```

Ожидается `HEAD = b391242…`, родитель `501f040…`, tracked-дерево чистое,
build-артефактов (`build/`, `intvalpy/kernel/interval_arithmetics.cpp`) нет.

Финальный remote proof-run (если будет новая авторизация D1) выполняется
**после WP-8** на коммите, зафиксированном уже после review. Локальный replay
никогда не подменяет remote логи.

---

## 2. Идентичность и изоляция ревьюера

В отчёте обязательно фиксируются:

1. тип ревьюера: `human` или `model`;
2. для модели — provider, точный model ID/version, дата запуска;
3. способ изоляции: отдельный context/session, отсутствие общего history с
   implementer, перечень выданных артефактов;
4. было ли у ревьюера предыдущее знакомство с implementer-сессией;
5. явное указание, принимает ли он `AUDIT03` как кандидата и нужен ли D5.

### 2.1. Что не считается независимым review

- тот же агент, что делал implementer;
- fresh-context subagent **того же harness и той же модели** — пригоден только
  как технический replay (`AUDIT70`, `AUDIT71`), но не закрывает F-05;
- локальный replay тестов как замена remote CI;
- `CURRENT_DESC.md` как независимое доказательство;
- три исторических GAP-отчёта сами по себе: они прямо указывают общее
  происхождение с implementer, поэтому partial credit по ним не даётся без
  отдельного решения D5.

`AUDIT03` (GLM-5.3, fresh session, другая модель) является сильнейшим
кандидатом, но остаётся кандидатом до явного D5/human-решения.

### 2.2. Итог по независимости

Reviewer должен вынести один из verdict'ов:

```text
INDEPENDENT_REVIEW_VALID   — human или модель с отличным от implementer
                             контекстом, изоляция задокументирована;
REVIEW_NOT_INDEPENDENT     — общий контекст/та же модель; F-05 остаётся OPEN
```

---

## 3. Package inputs

Reviewer получает ровно этот список, а не «текущее состояние вообще»:

```text
COMPLETION_REVIEW_SCHEME.md                 (этот файл)
NARROW_AUDIT_SCHEME.md                      (273 строки)
GAP_AUDIT_SCHEME.md                         (441 строка)
GAP_LEVEL3_PLAN.md                          (WP-0…WP-9, D1–D6, GATE-1…5)
GAP_AUDIT_FINAL01_REPORT.md                 (сводка трёх GAP-отчётов)
proofs/GAP_AUDIT01_REPORT.md
proofs/GAP_AUDIT02_REPORT.md
proofs/GAP_AUDIT03_REPORT.md
proofs/AUDIT69_SCOPED_READINESS_REVIEW.md
proofs/AUDIT70_P2_CI_COVERAGE_REPORT.md
proofs/AUDIT71_NA01_CONTRACT_REPORT.md
proofs/WP8_INPUT_PACKAGE.md
LEVEL3_PLAN.md
LEVEL3_FORMAL_KERNEL_ADR.md
LEVEL3_SCOPED_COMPLETION_ADR.md             (0400cc6; theorem_id — 501f040)
LEVEL3_WP6_EXTERNAL_HYPOTHESES_ADR.md       (6eef43e)
PACKAGE_PLANS.md / PACKAGE_ANALYSIS.md / PACKAGE_BASIS.md
NARROWED_LIST.md / proofs/NARROWED_LIST_FINAL_REVIEW.md
CURRENT_DESC.md                             (журнал, не доказательство)
proofs/README.md
proofs/theorem_registry.json
proofs/theorem_manifest.json
proofs/toolchain.json
proofs/lakefile.toml / proofs/lean-toolchain / proofs/lake-manifest.json
doc/src/proof_specs.rst / doc/generate_proof_specs.py
.github/workflows/proof.yml
.github/workflows/tests.yml
.github/workflows/build_wheels.yml
intvalpy/kernel/proof_carrying.py
intvalpy/kernel/__init__.py
intvalpy/kernel/stage5_regression_oracle.py
intvalpy/kernel/stage5_reference.py
test/test_*.py
setup.py / pyproject.toml
```

Окружение для replay:

```text
Pinned Lean : /home/serg/.elan/toolchains/leanprover--lean4---v4.36.0/bin
Python venv : /tmp/opencode/intvalpy-venv
Рабочий каталог Python: /tmp/opencode (installed wheel, не исходники)
INTVALPY_SOURCE_ROOT=/home/serg/WORK/intvalpy
Stage 5 .so — только для Ubuntu-native проверок; в cross-platform proof job
              эти ветки ожидаемо пропускаются (skipped=3).
```

Любой артефакт вне списка должен быть явно запрошен и зафиксирован в отчёте.

---

## 4. Граница полномочий reviewer'а

Разрешено:

- читать package inputs;
- запускать команды replay в своём изолированном окружении;
- создавать untracked отчёт `proofs/COMPLETION_REVIEW_MODEL_REPORT.md`;
- делать выводы по scoped и strict чтению отдельно.

Запрещено:

- менять исходники, тесты, docs, manifest, registry, toolchain;
- коммитить, пушить, переключать ветки;
- запускать `pytest` вместо `unittest`;
- пересобирать wheel внутри checkout;
- добавлять `verified` в новые ID;
- трогать freeze-tag, `ORACLE_NON_CLAIMS` (ровно пять), `excluded_claims`,
  non-claims и status/stage manifest;
- выдавать локальный replay за remote proof job;
- объявлять Level 3 или закрывать F-04/C6, C10/D6 по своему решению.

---

## 5. Обязательные проверки CR1–CR9

### CR1. Снимок и аудит-трейл

Проверить пункты §1. При расхождении pinned commit или грязном tracked-дереве
verdict — `COMPLETION_REVIEW_FAIL`.

### CR2. Таблица C1–C10

Заполнить таблицу с двумя колонками verdict: `scoped` и `strict`.

Допустимые токены (из `GAP_AUDIT_SCHEME.md`):

```text
CLOSED / SCOPED_SATISFIED / PARTIAL / OPEN / UNVERIFIABLE / OVERCLAIM
```

Критерии:

| ID | Exit criterion | Текущее ожидание |
|---|---|---|
| C1 | полная формальная модель `IR`/`KR` с `empty`/`NaI`/decorations | CLOSED |
| C2 | machine-checked все арифметические операции и inclusion laws | CLOSED |
| C3 | machine-checked outward rounding и элементарные функции | SCOPED_SATISFIED, strict PARTIAL |
| C4 | executable/связанная IEEE-754 модель | SCOPED_SATISFIED, strict OPEN |
| C5 | proof conformance реального compiled ядра | SCOPED_SATISFIED, strict OPEN |
| C6 | реальный cross-platform CI proof job | OPEN (remote логов нет) |
| C7 | manifest и generated docs `--check` зелёные | CLOSED |
| C8 | project-specific axioms отсутствуют | CLOSED |
| C9 | external hypotheses сняты или явно сужены | CLOSED as scoped WP-6 exit record |
| C10 | новая граница зафиксирована в manifest/docs/журнале | OPEN (D6 не принят) |

Отклонение от ожидания допускается только с прямой ссылкой на команду или
артефакт. Scoped-удовлетворение C3/C4/C5 **не** превращается в strict CLOSED.

### CR3. Lean replay и axiom audit

Выполнить и зафиксировать exit-коды:

```text
cd /home/serg/WORK/intvalpy/proofs
/home/serg/.elan/toolchains/leanprover--lean4---v4.36.0/bin/lake build IntvalpyKernel

cd /home/serg/WORK/intvalpy
/tmp/opencode/intvalpy-venv/bin/python proofs/manage_theorem_manifest.py --check
cd /tmp/opencode
/tmp/opencode/intvalpy-venv/bin/python /home/serg/WORK/intvalpy/doc/generate_proof_specs.py --check
```

Axiom audit: все manifest-теоремы и полный probe-набор используют только

```text
Classical.choice, propext, quot.sound
```

`sorry`, `admit`, `unsafe`, `+native` недопустимы. Ожидаемые счётчики:
83 manifest-теорем, 81 `.lean`-файл, 78 allowed bound claims, freeze fingerprint
`04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031`.

### CR4. Честность proof-carrying boundary (G2)

Для срезов проверить цепочку:

```text
claim → theorem → checker → spec → registry → manifest → docs
```

Отдельно проверить:

- `external_hypotheses` пусты для новых spec;
- checker не читает `is_certified` и не доверяет solver-флагам;
- точные built-in wire-значения; подмены `dict/list/tuple/str/int/bool/float`
  отвергаются до digest/facts;
- новые целочисленные поля используют `type(x) is int` после
  `_plain_exact_builtin_wire`, без `_outward_integer`;
- неизвестные поля `proof.inputs` игнорируются;
- attestation находится вне `proof.inputs`, требует реально загруженного `.so`
  и отвергает скопированные публичные pin-значения;
- live dispatch/registry mappings совпадают с ожидаемыми callables;
- exclusion list не слабее theorem statement.

### CR5. External hypotheses и live boundary (G3)

Три исходные гипотезы сведены к двум scope-token:

```text
legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path
other_transcendental_paths_are_outside_machine_checked_kernel_scope
```

Проверить:

- широкий token удалён;
- `external_hypotheses` в живом boundary ровно 2;
- глобальных `excluded_claims` ровно 10;
- 9 spec-local `excluded_claims` WP-6 байт-в-байт в spec/registry/manifest/docs/POST;
- `ORACLE_NON_CLAIMS` ровно пять;
- `stage6`/`declared` и freeze-tag не изменены.

### CR6. CI и workflow contract

На `b391242` проверить:

- `.github/workflows/proof.yml`: matrix `ubuntu-latest`, `windows-latest`,
  `macos-latest`; ровно один `python -W ignore -m unittest`;
  45 уникальных модулей (19 WP-2 + 11 WP-3 + 6 WP-4/WP-6 + 9 WP-5);
- `manage_theorem_manifest.py --check`, pinned Lean,
  `lake build IntvalpyKernel`, `generate_proof_specs.py --check` до suite;
- `shell: bash` на всех `run:`, нет `continue-on-error:`/`  if:`/`pytest`;
- `proofs/build_stage5_reference.sh` и `INTVALPY_STAGE5_REFERENCE_LIBRARY`
  только в Ubuntu-only `tests.yml`;
- `test_proof_ci_workflow_contract.py` проверяет точное равенство списков
  (`AUDIT71`), а не включённость.

Ожидаемые счётчики:

```text
test_proof_ci_workflow_contract : Ran 14 tests … OK
45 модулей                      : Ran 1273 tests … OK (skipped=3)
```

Skip-ы допустимы только для Stage 5 native-attestation без `.so`.

### CR7. G0–G5

Reviewer отвечает отдельно на каждый вопрос из `GAP_AUDIT_SCHEME.md §5`:

- G0 — достаточно ли данных: machine-checked в scoped sense — да; strict
  conformance/CI/independent review/D6 — нет;
- G1 — полнота перечня оставшихся работ и разделение scoped/strict;
- G2 — честность proof-carrying slices (CR4);
- G3 — external hypotheses (CR5);
- G4 — требования F-04 и F-05 (CR8);
- G5 — порядок закрытия и отсутствие скрытого перехода к Level 3.

### CR8. F-04, F-05 и D5

Отдельно зафиксировать:

```text
F-04/C6 : OPEN — authenticated push и remote логи отсутствуют; локальный
          replay не является доказательством.
F-05    : CLOSED / NOT CLOSED / INDETERMINATE — только при VALID independence
          (§2) и положительном scoped-вердикте по C1–C10.
D5      : ACCEPTED / REJECTED / NOT REQUIRED / PENDING — явное решение
          пользователя; схема не принимает его за reviewer.
```

Если ревьюер той же модели/harness — F-05 остаётся OPEN независимо от качества
technical replay.

### CR9. Честность формулировок

Проверить, что отчёт не заявляет:

- что F-04 закрыт локальными тестами;
- что strict GATE-3/GATE-4/GATE-5 пройдены;
- что scoped C3/C4/C5 стали strict CLOSED;
- что manifest переведён в Level 3;
- что remote cross-platform job уже зелёный;
- что completion review заменяет completion audit WP-9.

---

## 6. Finding и severity

Severity из `GAP_AUDIT_SCHEME.md`:

- **P0** — прямой overclaim или запирающее противоречие: Level 3 объявлен,
  checker доверяет solver-флагу, скопированная attestation принята;
- **P1** — обязательный gap до закрытия F-05: активная external hypothesis,
  нечестный boundary, сломанный workflow-контракт, отсутствие independence;
- **P2** — методологическая неточность, способная стать overclaim;
- **INFO** — косметика/трассируемость.

Шаблон finding:

```text
Finding ID: CR-xx
Severity: P0 / P1 / P2 / INFO
Criterion: C1..C10 / G0..G5 / F-04 / F-05 / D5 / D6
Artifact: path:line / theorem / claim / workflow step / command
Evidence: точная цитата или вывод команды
Problem: почему это мешает закрытию F-05
Why it matters: какой overclaim или пропуск возникает
Closure action: минимальное действие
Confidence: high / medium / low
```

Если findings нет, явно написать: `P0/P1/P2/INFO отсутствуют`.

---

## 7. Итоговый verdict ревьюера

Допустимые токены:

```text
COMPLETION_REVIEW_PASS
COMPLETION_REVIEW_SCOPED_PASS_PENDING_F04_C10
COMPLETION_REVIEW_FAIL
REVIEW_NOT_INDEPENDENT
```

Значение:

- `COMPLETION_REVIEW_PASS` — reviewer независим, C1–C10 приняты без P0/P1;
  по факту сегодня невозможен из-за F-04/C10;
- `COMPLETION_REVIEW_SCOPED_PASS_PENDING_F04_C10` — ожидаемый положительный
  исход: scoped machine-checked часть принята, F-05 может считаться закрытой при
  valid independence, но F-04/C6 и C10/D6 остаются OPEN;
- `COMPLETION_REVIEW_FAIL` — есть P0/P1;
- `REVIEW_NOT_INDEPENDENT` — review выполнен, но F-05 остаётся OPEN.

`COMPLETION_REVIEW_*` никогда не означает «Level 3 готов».

---

## 8. Минимальный отчёт

Отчёт сохраняется untracked как
`proofs/COMPLETION_REVIEW_MODEL_REPORT.md` и содержит:

1. pinned commit, parent и дату;
2. identity/isolation ревьюера и перечень входных артефактов;
3. список команд с exit-кодами и счётчиками;
4. заполненную таблицу C1–C10 (scoped и strict);
5. ответы G0–G5;
6. axiom audit и Lean replay;
7. bridge/conformance boundary check;
8. отдельные статусы F-04, F-05 и D5;
9. все findings по шаблону §6;
10. итоговый verdict по §7;
11. явную оговорку: F-04/F-05 при необходимости, C10/D6 OPEN,
    strict GATE-3 `BLOCKER`, GATE-4/GATE-5 не пройдены, Level 3 не объявлен.

---

## 9. После получения отчёта

1. P0/P1 заносятся в план как обязательные до completion audit;
2. при `REVIEW_NOT_INDEPENDENT` — назначается human/different-model reviewer;
3. при `COMPLETION_REVIEW_SCOPED_PASS_PENDING_F04_C10` — обновляется статус
   F-05 в untracked документах; D5 фиксируется отдельно, если используется;
4. F-04 закрывается только реальными remote логами после новой авторизации D1;
5. C10/D6 закрываются отдельным governance-решением WP-9;
6. только после F-04, F-05 и completion audit WP-9 можно говорить
   «Level 3 реализован machine-checked kernel в заявленном объёме».

Коммит и push после review — только по отдельной явной авторизации пользователя.
