# GAP_AUDIT_SCHEME — схема Gap audit и независимого completion review перед Level 3

Дата: 2026-11-30 (обновлено после ADR `0400cc6` и readiness-review
`proofs/AUDIT69_SCOPED_READINESS_REVIEW.md`; исходная редакция 2026-11-28).

Этот документ задаёт требования к двум разным проверкам:

1. **Gap audit** — выявление полноты и честности оставшихся работ;
2. **Независимый completion review (WP-8)** — финальная проверка exit-критериев
   C1–C10 перед D6/governance и completion audit.

Gap audit — не финальный completion audit и не основание объявить Level 3.
Его задача — ответить на три вопроса:

1. является ли перечень оставшихся работ полным;
2. не выдаётся ли proof-carrying rational core за более сильный объект, чем он
   есть;
3. какие именно работы должны быть закрыты до completion audit и в каком
   порядке.

Completion review — уже финальная проверка по C1–C10, но и она **сама по себе**
не меняет manifest и не объявляет Level 3: это делает отдельное решение D6 плюс
completion audit.

Аудитор ничего не меняет, не коммитит и не делает push. Отчёт сохраняется
untracked, например `proofs/AUDIT69_SCOPED_READINESS_REVIEW.md`.

---

## 0. Статус и граница на 2026-11-30

Базовая формулировка, которую проверяет схема:

> Level 2 достигнут. Machine-checked ядро и proof-carrying контракты закрыты
> **в рамках объявленной scoped-границы** (ADR `0400cc6`): C1, C2, C7, C8
> закрыты, C3/C4/C5 scoped-satisfied, C9 закрыт как scoped WP-6 exit record.
> Strict GATE-3 остаётся `BLOCKER`, strict GATE-4/GATE-5 не пройдены. Manifest
> остаётся `"stage": "stage6"`, `"status": "declared"`. C6/F-04, F-05 и C10
> открыты. Level 3 не объявлен.

Scoped-прочтение C3/C4/C5 явно подтверждено пользователем и зафиксировано в
`LEVEL3_SCOPED_COMPLETION_ADR.md` (`0400cc6`). Оно означает, что:

- **C3_SCOPED_SATISFIED** — rational/directed outward bounds, binary64
  положительные нормали, zero/subnormal, out-of-range boundary, `fenv`-независимость
  checker'а и четыре rational-witness enclosure'а machine-checked;
- **C4_SCOPED_SATISFIED** — исполнимая побитовая binary64-модель на
  `Nat`/`Bool`/`Fraction` связана с реальными claim'ами через checker'ы;
- **C5_SCOPED_SATISFIED** — D4 вариант C (`extracted kernel with Python binding`)
  реализован Stage 5 slices, а reference library — regression mirror.

Это **reducing the claim**, а не доказательство исходных strict-критериев.
Следующие non-claims остаются в силе и обязаны проверяться review:

```text
verified_compiled_kernel
verified_libm_conformance
full_binary64_conformance
compiled_fenv_conformance
IEEE_754_rounding
machine_checked_transcendental_theorems
machine_checked_series_remainders
global_argument_reduction
stage5_extracted_kernel_implementation
extracted_c_binary_conformance
```

Freeze-tag, toolchain pin и ровно пять `ORACLE_NON_CLAIMS` в ходе аудита не
пересматриваются. Переход к формулировке `Level 3 реализован` возможен только
после D6 manifest transition, completion audit и закрытия F-04.

---

## 1. Необходимая квалификация и изоляция ревьюера

### 1.1. Для Gap audit

Аудитор должен быть независим от implementer: human-ревьюер, ревьюер на другой
модели или группа с возможностью независимого replay. Fresh-context subagent
внутри одного harness полезен для узких срезов, но сам по себе **не снимает
F-05**.

### 1.2. Для completion review (WP-8)

Обязательно зафиксировать в отчёте:

1. **Идентичность ревьюера**: human либо модель с точным ID/version; дата;
   способ изоляции (отдельный context, отсутствие общего history с implementer);
   перечень выданных входных артефактов.
2. **Если ревьюер — subagent того же harness**: это допустимо как технический
   replay и как fresh-context проверка, но **не засчитывается** как
   independent model/human review для F-05.
3. **Три исторических GAP-отчёта** (`proofs/GAP_AUDIT*.md`) прямо указывают,
   что сделаны тем же агентом, что и implementer. Поэтому D5 не даёт partial
   credit для F-05; нужен свежий human/different-model review либо явное
   решение пользователя принять иной источник.

### 1.3. Минимальная компетенция

1. **Интервальная арифметика**: `IR`, `KR`, proper/improper, `empty`, `NaI`,
   decorations, `dual/opp/pro/inv`, inclusion isotony, zero divisors, Kaucher
   boundary cases.
2. **Формальная верификация**: Lean 4 / Mathlib, theorem statements,
   `Classical.choice`/`propext`/`quot.sound`, отсутствие
   `sorry`/`admit`/project axioms, replay на зафиксированном toolchain.
3. **IEEE 1788 / 1788.1 и IEEE 754**: decorations, exception flags, outward
   rounding, binary64, overflow/underflow/subnormal, `NaN`/`Infinity`,
   разница между моделью и host-`double`.
4. **Proof-carrying архитектура**: `Certificate`, независимый checker,
   `inputs_hash`, claim dispatch, trusted base, negative tests, разделение
   solver acceptance и checker decision.
5. **Compiled conformance**: Cython/C extension, extraction, regression bridge,
   native attestation; разница между witness и proof conformance.
6. **CI и воспроизводимость**: remote GitHub Actions, кросс-платформенный
   proof job, manifest/docs `--check`, pin toolchain и dependency hashes.
7. **Язык non-claims**: различие между `witness`, `certificate`,
   `machine-checkable check`, `machine-checked proof`, `verified kernel`,
   `regression test`, `declared conformance`.

Аудитор обязан различать axes из `LEVEL3_PLAN.md §1`: maturity level,
roadmap phase и formal manifest stage. Нельзя смешивать `stage6` manifest с ADR
Stage 6 или Level 4.

---

## 2. Входные материалы

Аудитор получает зафиксированный commit, а не «текущее состояние вообще».
В отчёте обязательно указать commit hash и дату снимка. Текущая контрольная
точка — `0400cc6`; push в `origin/master` не выполнялся.

### 2.1. Обязательные локальные документы

```text
LEVEL3_PLAN.md
GAP_LEVEL3_PLAN.md
GAP_AUDIT_SCHEME.md
LEVEL3_FORMAL_KERNEL_ADR.md
LEVEL3_SCOPED_COMPLETION_ADR.md
LEVEL3_WP6_EXTERNAL_HYPOTHESES_ADR.md
PACKAGE_PLANS.md
PACKAGE_ANALYSIS.md
PACKAGE_BASIS.md
NARROWED_LIST.md
NARROWED_LIST_FINAL_REVIEW.md
CURRENT_DESC.md
proofs/README.md
proofs/theorem_registry.json
proofs/theorem_manifest.json
proofs/toolchain.json
doc/src/proof_specs.rst
.github/workflows/proof.yml
```

`CURRENT_DESC.md` и прошлые audit-отчёты — журнал, но не доказательство.
Любое утверждение auditor/reviewer должен привязать к артефакту: Lean file,
Python checker, test, manifest field, CI log или spec.

### 2.2. Обязательные артефакты

- все файлы `proofs/kernel/*.lean`;
- `proofs/lakefile.toml`, toolchain pin, dependency lock/manifest;
- `intvalpy/kernel/proof_carrying.py` и trusted-base dispatch;
- `intvalpy/kernel/__init__.py`, публичные spec/facts;
- `test/test_*.py`, особенно negative tests и `test_rational_witness_role.py`;
- `doc/generate_proof_specs.py` и результат `--check`;
- все `proofs/POST_STAGE6_*.md`;
- workflow/CI конфигурация и доступные remote логи;
- `setup.py` / build-конфигурация для compiled extension.

### 2.3. Сеть

Для локального replay сеть не требуется. Для закрытия F-04 требуются реальные
remote логи; локальный replay им не является. Если auditor использует внешние
ссылки, он обязан привести точный URL и дату доступа. Базовый список —
`PACKAGE_BASIS.md`.

---

## 3. Разрешённые методы

Read-only/by-default. Разрешены:

1. статическое чтение кода, доказательств и документов;
2. `git show`, `git diff`, проверка commit-boundary;
3. `lake env lean` и/или `lake build IntvalpyKernel` на pinned toolchain;
4. `manage_theorem_manifest.py --check`;
5. `generate_proof_specs.py --check` из каталога с установленным wheel;
6. focused `unittest discover` против installed wheel;
7. чтение локальных или real remote CI-логов;
8. воспроизведение extraction/boundary проверок через live Python API.

Запрещено:

- менять исходники, тесты, docs или manifest;
- коммитить, переключать ветки, делать push;
- пересобирать package в рабочем дереве так, чтобы остались build-артефакты;
- запускать полный suite как замену формального аудита;
- считать зелёный тест доказательством theorem;
- считать subagent review другой моделью или human review;
- считать scope-токен доказательством soundness других transcendental paths.

---

## 4. Основные вопросы Gap audit

### G0. Достаточно ли данных для завершения Level 3

Аудитор отвечает отдельно:

- достаточно ли machine-checked доказательств **в scoped sense**;
- достаточно ли conformance-доказательств strict sense (нет — non-claims сохранены);
- достаточно ли CI-доказательств (нет — remote логов нет);
- достаточно ли независимого review (нет — F-05 OPEN);
- сняты ли external hypotheses (да — все три удалены/сужены);
- можно ли перевести manifest из `declared` (нет — D6 после GATE-5 и WP-8).

Ожидаемый ответ на 2026-11-30: **machine-checked часть готова в scoped sense,
но Level 3 не готов из-за F-04/C6, F-05 и D6/C10**.

### G1. Полнота перечня оставшихся работ

Проверить категории: formal kernel coverage, boundary semantics, division/zero
divisors, IEEE-754 model and rounding, elementary functions, compiled
conformance, solver theorem coverage, end-to-end pipeline, CI, external review,
manifest/docs governance. Special attention: scoped vs strict status must be
recorded separately for C3/C4/C5.

### G2. Честность текущих proof-carrying slices

Для каждого slice проверить:

- claim ↔ theorem ↔ checker ↔ spec ↔ registry ↔ manifest ↔ docs;
- `external_hypotheses` пусты для новых spec;
- exclusion list не слабее theorem statement;
- checker не читает `is_certified`, не доверяет declared conformance flags;
- exact built-in wire и canonical digest recompute, subclass-подмены отвергаются;
- negative tests реально отклоняют подмену inputs/hash/claim/flags;
- живые registry-маппинги совпадают с ожидаемыми callables.

### G3. External hypotheses

Три исходные гипотезы (`LEVEL3_FORMAL_KERNEL_ADR.md §1`):

```text
proof_inputs_faithfully_serialize_the_mathematical_objects
rational_enclosures_for_sqrt_exp_log_sin_and_cos_are_sound
cython_conformance_is_a_regression_bridge_not_a_kernel_proof
```

Текущий факт: первая сужена ADR `88b0f28` + slice `6bfe586`; вторая сужена
ADR `6eef43e` + slice `d55295e`; третья удалена ADR `f566d25` + slice
`9027519`. Живой boundary содержит только два scope-token:

```text
legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path
other_transcendental_paths_are_outside_machine_checked_kernel_scope
```

Review обязан проверить, что broad-токены отсутствуют, scope-token'ы
присутствуют, а стек exclusion-токенов не расширен скрыто.

### G4. F-04 и F-05 — Requirements

**F-04 / C6.** Требования к закрытию:

1. authenticated push на зафиксированный commit;
2. реальный remote cross-platform proof job (`ubuntu-latest`,
   `windows-latest`, `macos-latest`) в `.github/workflows/proof.yml`;
3. логи job'а для конкретного pinned commit, а не локальный replay;
4. workflow содержит pinned Lean, `lake build IntvalpyKernel`,
   `manage_theorem_manifest.py --check`, `generate_proof_specs.py --check`,
   19 proof-модулей;
5. финальный proof-run выполняется на коммите, зафиксированном **после WP-8**;
6. audit trail привязан к commit hash.

Текущий факт: push отменён пользователем; remote логов нет; F-04/C6 OPEN.

**F-05.** Требования к закрытию:

1. human-ревьюер или модель с отличным от implementer контекстом;
2. зафиксированы модель/дата/изоляция и package inputs;
3. verdict по каждому C1–C10, axiom audit, replay Lean, bridge/conformance
   boundary check, явные статусы F-04/F-05;
4. если три GAP-отчёта признаны независимыми — отдельное решение D5; по fact
   они одного агента, поэтому partial credit не даётся;
5. fresh-context subagent того же harness не является sufficient evidence.

### G5. Порядок закрытия

Треки: `narrow-slice`, `model-design`, `stage3`, `stage4`, `stage5`, `ci`,
`review`, `governance`. Текущий порядок:

```text
scoped C3/C4/C5 ADR + C9 exit record
  → WP-8 preparation
  → D1 push + preliminary remote job (если будет разрешён)
  → WP-8 independent review
  → final remote proof-run on post-WP-8 commit
  → scoped GATE-5 record
  → WP-9 / D6 manifest transition
  → completion audit → Level 3 announcement
```

Push в текущей сессии отменён; поэтому следующий возможный шаг — только
external independent review или повторное решение по D1.

---

## 5. Exit-критерии Level 3 как checklist

`current expectation` — рабочее предположение, которое аудитор обязан
проверить, а не автоматически принять. Для C3/C4/C5 указываются оба статуса.

| ID | Exit criterion | Evidence required | Current expectation |
|---|---|---|---|
| C1 | полная формальная модель `IR`/`KR` с `empty`/`NaI`/decorations | Lean definitions + theorem coverage | CLOSED |
| C2 | machine-checked все арифметические операции и inclusion laws | Lean proofs + claim map | CLOSED |
| C3 | machine-checked outward rounding и элементарные функции | Lean IEEE model + function proofs | SCOPED_SATISFIED; strict PARTIAL |
| C4 | executable/связанная IEEE-754 модель | model code + replay + checker binding | SCOPED_SATISFIED; strict OPEN |
| C5 | proof conformance реального compiled ядра | extracted kernel + Stage 5 role slices + attestation | SCOPED_SATISFIED; strict OPEN |
| C6 | реальный cross-platform CI proof job | remote logs for pinned post-WP-8 commit | OPEN, push cancelled, local replay only |
| C7 | manifest и generated docs `--check` зелёные | command output on pinned commit | GREEN, not sufficient |
| C8 | project-specific axioms отсутствуют | axiom audit over all Lean files | VERIFIED: `{Classical.choice, propext, quot.sound}` only |
| C9 | external hypotheses сняты или явно сужены | ADR + boundary + `CURRENT_DESC.md` | CLOSED as scoped WP-6 exit record |
| C10 | новая граница зафиксирована в manifest, `CURRENT_DESC.md`, docs | D6 decision + hashes + completion audit | OPEN; manifest still `stage6`/`declared` |

Verdict по строке:

```text
CLOSED / SCOPED_SATISFIED / PARTIAL / OPEN / UNVERIFIABLE / OVERCLAIM
```

Strict GATE-3 остаётся `BLOCKER`; strict GATE-4 и GATE-5 не пройдены. Scoped
удовлетворение C3/C4/C5 не превращает их в strict CLOSED.

---

## 6. Severity и verdict

Использовать только следующие severity:

- **P0** — прямой overclaim или запирающее противоречие: например, Level 3 уже
  объявлен при открытом F-04, или checker доверяет solver-флагу;
- **P1** — обязательный gap до completion audit: активная external hypothesis,
  незакрытый F-04/F-05, отсутствие D6, расширение non-claims;
- **P2** — методологическая неточность, которая может стать overclaim;
  требуется уточнение формулировки;
- **INFO** — улучшение читаемости/связности, не влияющее на статус.

Итоговый verdict:

```text
NOT_READY_FOR_SCOPED_LEVEL3
READY_FOR_SCOPED_LEVEL3_PENDING_F04
READY_FOR_COMPLETION_AUDIT
GAP_AUDIT_RESULT: NOT_READY_FOR_LEVEL3 or READY_FOR_COMPLETION_AUDIT
issues found: N
P0: N, P1: N, P2: N, INFO: N
```

`READY_FOR_SCOPED_LEVEL3_PENDING_F04` означает: machine-checked часть
подтверждена в scoped sense, но F-04/C6, F-05 и C10/D6 остаются открытыми.
`CLEAN` в gap audit не используется: наличие открытых gap — ожидаемое состояние.

---

## 7. Формат finding

Каждый finding записывать по шаблону:

```text
Finding ID: GAP-xx
Severity: P0 / P1 / P2 / INFO
Criterion: C1..C10 / G0..G5 / F-04 / F-05 / D5 / D6
Artifact: path:line / theorem / claim / manifest field / CI log
Evidence: краткая цитата или exact command output
Problem: почему это мешает Level 3
Why it matters: какой overclaim или пропуск возникает
Closure action: минимальное действие для закрытия
Track: narrow-slice / model-design / stage3 / stage4 / stage5 / ci / review / governance
Suggested negative test: как поймать регрессию
Confidence: high / medium / low
```

Если findings нет, явно написать: `P0/P1/P2/INFO отсутствуют`.

---

## 8. Итоговый отчёт: обязательный минимум

Отчёт должен содержать:

1. commit hash и дату снимка;
2. идентичность/изоляцию ревьюера и перечень входных материалов;
3. список выполненных команд с кодами возврата и счётчиками;
4. заполненную таблицу C1–C10 с разделением scoped/strict;
5. ответы G0–G5;
6. отдельный статус F-04 и F-05, решение D5;
7. axiom audit и replay Lean;
8. bridge/conformance boundary check;
9. все findings по шаблону;
10. итоговый verdict;
11. рекомендуемый порядок закрытия gap;
12. явную оговорку, что отчёт не объявляет Level 3 завершённым.

Отчёт остаётся untracked. Fix-коммиты, если нужны, делаются отдельно после
отчёта и проходят свой узкий audit.

---

## 9. Чего auditor/reviewer НЕ должен делать

- проверять только последний algebraic slice;
- считать 3156 зелёных тестов завершением Level 3;
- принимать `CURRENT_DESC.md` как независимое доказательство;
- принимать название claim как корректность theorem;
- расширять rational core до binary64/IEEE conformance без Stage 3–5;
- предлагать добавить `verified` в claim/theorem ID;
- менять freeze-tag, toolchain pin или `ORACLE_NON_CLAIMS`;
- коммитить отчёт вместе с кодом;
- считать fresh-context subagent того же harness human/different-model review;
- считать scoped C3/C4/C5 strict-закрытыми;
- объявлять Level 3 при открытом F-04 или до D6/completion audit.

---

## 10. Результат после review

После получения отчёта:

1. P0/P1 заносятся в план как обязательные до completion audit;
2. narrow-slice items добавляются в `NARROWED_LIST.md`;
3. model-design items получают отдельный ADR;
4. Stage 3/4/5 items получают отдельные formal tracks;
5. F-04 закрывается только реальными remote логами после D1;
6. F-05 закрывается только human/different-model review либо явным D5-решением;
7. только после закрытия F-04/F-05 и scoped GATE-5 назначается WP-9/D6;
8. manifest/status/freeze-tag обновляются отдельным решением, а не по умолчанию;
9. completion audit даёт право на формулировку
   «Level 3 реализован machine-checked kernel в заявленном объёме».
