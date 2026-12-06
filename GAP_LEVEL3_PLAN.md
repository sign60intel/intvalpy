# GAP_LEVEL3_PLAN — подробный план закрытия gap Level 3

Дата: 2026-11-28

База планирования:

- коммит `2f208360cf9766728b4fd787907a961e1d7b0af3`
  (`2f20836 — Add negative-base negative-power core`);
- схема `GAP_AUDIT_SCHEME.md`;
- отчёты `proofs/GAP_AUDIT01_REPORT.md`, `proofs/GAP_AUDIT02_REPORT.md`,
  `proofs/GAP_AUDIT03_REPORT.md`;
- сводка `GAP_AUDIT_FINAL01_REPORT.md` (корень репозитория);
- план уровня `LEVEL3_PLAN.md §§6–9` и ADR `LEVEL3_FORMAL_KERNEL_ADR.md`.

Цель плана: перевести проект из состояния

> Level 2 достигнут; Level 3 частично закрыт в рациональном слое

в состояние, в котором возможен **completion audit**, а после него — явным
решением — объявление Level 3. План не объявляет Level 3 и не меняет формальный
статус.

---

## 0. Статус и граница

Единый вывод трёх отчётов:

```text
CONSOLIDATED_GAP_AUDIT_RESULT: NOT_READY_FOR_LEVEL3
unanimous P1 themes: 3 (F-04/C6, F-05, C10/D6); reported P1 instances: 9
P0: 0, P1: 3 unique / 9 reported, P2: 1 unique, INFO: 1 / 2 / 2
F-04: OPEN
F-05: OPEN (по тексту отчётов)
```

Две closed-строки (`C7`, `C8`) уже зелёные и поддерживают текущий статус; остальные восемь
требуют работы. Manifest остаётся `"stage": "stage6"`, `"status": "declared"`.
`stage6` здесь — замороженная package-level рациональная граница, а не ADR
Stage 6 и не Level 4.

План не снимает и не переопределяет: freeze-tag, toolchain pin,
`ORACLE_NON_CLAIMS` (ровно пять), список `excluded_claims`, non-claims и rule
запрета `verified` в новых claim/theorem ID. Все эти изменения — отдельное
решение на последнем этапе (WP-9).

---

## 1. Принципы работы

1. **Один узкий core на коммит** для всех алгебраических срезов: реализация →
   коммит → один свежий узкий аудит → untracked отчёт → отдельный fix-коммит
   только при действительно найденных дефектах.
2. **Manifest не трогается до WP-9.** Новые claimы добавляются в registry,
   toolchain, generated docs и manifest только в рамках каждого узкого среза,
   но статус и freeze-tag остаются прежними.
3. **Тесты только через installed wheel**: `unittest discover` из `/tmp/opencode`,
   не `pytest`. После каждого `pip install` удалять `build/` и
   `intvalpy/kernel/interval_arithmetics.cpp` до коммита.
4. **Audit-артефакты остаются untracked** в `proofs/`; `CURRENT_DESC.md` ведётся
   без коммита.
5. **Bridge читает только envelope и proof inputs/facts**; `is_certified`,
   solver-флаги и declared conformance не являются решением checker’а.
6. **Binary64 и `.mid` остаются вне рациональных core’ов** до Stage 3.
7. **Никаких `verified` в новых ID**; machine-checking описывается в manifest,
   а не в названии claim.
8. **Локальные коммиты на `master`, без push** до явного решения пользователя
   (D1 в §6); именно поэтому F-04 не может быть закрыт автоматически.

---

## 2. Карта работ

| WP | Блокер (сводка) | Критерий | Трек | Зависимости | Результат |
|---|---|---|---|---|---|
| WP-0 | P2 | — | governance | нет | обновлены планирующие документы |
| WP-1 | GS-01, GS-02 | C1, C2 | model-design | нет | ADR по `empty`/`NaI`/decorations и полному делению |
| WP-2 | GS-02 | C2 | narrow-slice | WP-1 | machine-checked деление и zero-divisor/powers slices |
| WP-3 | GS-03, GS-04 | C3, C4 | stage3 | WP-1 | IEEE-754 модель + outward rounding |
| WP-4 | GS-05 | C3 | stage4 | WP-3 | machine-checked элементарные функции |
| WP-5 | GS-06 | C5 | stage5 | WP-3 | proved/extracted conformance compiled ядра |
| WP-6 | GS-07 | C9 | depends | WP-3, WP-4, WP-5 | external hypotheses сняты или сужены |
| WP-7 | GS-08 | C6, F-04 | ci | D1 | реальный remote cross-platform proof job |
| WP-8 | GS-09 | F-05 | review | WP-2, WP-6 | независимый completion review |
| WP-9 | GS-10 | C10 | governance | WP-2…WP-8 | новая граница, status, docs, completion audit |

WP-7 может начаться раньше по решению D1, но финальный proof-run выполняется
на коммите, зафиксированном после WP-8. WP-8 не должен начинаться до стабилизации
формальных пакетов, иначе review придётся повторять.

---

## 3. Детальные пакеты работ

### WP-0 — обновление планирующих документов (P2)

**Цель.** Устранить governance-дрейф, отмеченный всеми тремя отчётами.

**Шаги.**

1. В `NARROWED_LIST.md` заменить `Status: planning only` на фактический статус,
   обновить HEAD (`2f20836`), отметить кандидатов 1–6 как реализованных,
   кандидат 6 — `AUDIT42 CLEAN`.
2. Зафиксировать, что `Deliberately excluded from the narrowed list` остаётся
   в силе до WP-1/WP-2.
3. Добавить в документацию spelling запуска `generate_proof_specs.py --check`
   вне checkout (INFO всех трёх отчётов).

**Exit.** `NARROWED_LIST.md` не противоречит `CURRENT_DESC.md`; статус Level 2 /
частичный Level 3 сформулирован одинаково во всех планах.

**Проверка.** `git diff --check`; чтение трёх последних записей
`CURRENT_DESC.md`. Отдельный узкий аудит не требуется — это документальная
правка без envelope/claim-изменений.

---

### WP-1 — модель `empty`/`NaI`/decorations и полное деление (GS-01, GS-02)

**Цель.** Снять C1: построить формальную модель `IR`/`KR`, в которой граничные
состояния представимы и machine-checkable.

**Входы.** `proofs/kernel/Basic.lean`, `LEVEL3_FORMAL_KERNEL_ADR.md §§1–5`,
`LEVEL3_PLAN.md §6.1`, `AUDIT_SCHEME.md`, `PACKAGE_BASIS.md` (IEEE 1788/1788.1).

**Шаги.**

1. Отдельным ADR-документом зафиксировать представление:
   - `empty` как отдельный конструктор/predicate, а не как improper pair;
   - `NaI` как непустое не-interval состояние;
   - decoration как явное поле с прогрессной политикой;
   - различие `IR` и `KR` для `inv`, `0/0` и zero divisors.
2. Определить правила перехода `proper → improper → empty/NaI` и propagation
   decoration для `+ - × /`.
3. Сформулировать, какие случаи остаются `excluded_claims` до WP-2.
4. Провести ревью ADR до написанияproof-кода: модель должна быть достаточно
   сильной для полного деления, но не расширяться до binary64.

**Артефакты.** новый ADR (tracked, отдельный коммит без изменения manifest),
updated Lean definitions в `proofs/kernel/`, новые theoremы в `lakefile.toml`.

**Exit (C1).** В Lean есть `empty`, `NaI`, decorations и политика граничных
случаев; каждый kernel theorem явно указывает, какие состояния он покрывает.

**Проверка.** `lake build IntvalpyKernel`; `manage_theorem_manifest.py --check`;
audit: проверить, что `empty` не смешивается с `NaI`, что `0/0` не получает
произвольный результат и что модель не заявляет IEEE-754.

**Коммит.** ADR — отдельный коммит; каждое изменение Lean модели — отдельный
коммит со своим узким аудитом.

---

### WP-2 — завершение Stage 2 рациональных срезов (GS-02)

**Цель.** Снять C2: machine-checked деление, полная классификация zero divisors
и снятие ограничений на powers внутри рациональной модели WP-1.

**Шаги (каждый — отдельный узкий slice).**

1. `/` и `inv` для zero-containing знаменателей с корректным результатом
   `empty`/`NaI` по WP-1.
2. True division by `[0,0]` и полная iff-классификация Kaucher zero divisors.
3. Natural/integer powers без текущих ограничений на base и exponent; отдельно
   improper и zero-crossing bases.
4. Проверка связи каждого kernel claim ↔ Lean theorem ↔ Python checker —
   список из `LEVEL3_PLAN.md §6.1`.

**Ограничение.** Один committer slice = одна theorem + один claim + один
checker + POST-документ + focused tests + `<audit>`. Нельзя за один коммит
закрыть сразу деление и powers.

**Exit (C2).** Все арифметические операции и inclusion laws machine-checked
в рамках `IR`/`KR`; ни один rational core не использует binary64 или `.mid`.

**Проверка.** `--check` manifest/docs; focused tests; полный suite
(2605 → новое число) из `/tmp/opencode`; negative tests на подмену
inputs/hash/claim/flags.

---

### WP-3 — Stage 3: executable IEEE-754 модель и outward rounding (GS-03, GS-04)

**Цель.** Снять C3 (часть) и C4.

**Входы.** `kernel/RoundingFormat`, `kernel/OutwardRounding.lean`,
`kernel/OutwardArithmetic.lean`, `kernel/RoundingContext.lean`, IEEE 1788
требования из `PACKAGE_BASIS.md`.

**Шаги.**

1. **Решение D2:** выбрать представление binary64 в Lean — побитовая модель
   (sign/exponent/mantissa) или рациональная модель с фиксированным step.
   Модель должна быть executable и связуемой с реальным double.
2. Доказать `round_down`/`round_up` как outward для `+ - × /` на выбранной
   модели.
3. Формально описать overflow, underflow, subnormal и политику для выхода из
   диапазона; `NaN`/`Infinity` либо моделируются, либо остаются явным
   `excluded_claim`.
4. Formal treatment глобального `fenv` и доказать, что checker не зависит от
   процессного rounding state.
5. Связать модель с LLVM/Cython odpowiednikom через контракт, который будет
   усилен в WP-5.

**Артефакты.** новая ADR/модель, Lean theoremы, claimы в registry/toolchain/
manifest, POST-документы, negative tests на edge cases.

**Exit (C3/C4).** Есть executable IEEE-754 модель и machine-checked outward
`+ - × /`; `IEEE_754_rounding` удалён из `excluded_claims` только там, где он
действительно доказан.

**Риск.** `Float` в Lean может оказаться неподходящим как объект доказательства;
тогда нужна собственная битовая модель — это дорого, но necessity для C4.

---

### WP-4 — Stage 4: элементарные outward-функции (GS-05)

**Цель.** Снять C3 полностью и гипотезу
`rational_enclosures_for_sqrt_exp_log_sin_and_cos_are_sound`.

**Шаги.**

1. `sqrt`: перейти от текущего слабого `0 ≤ sqrt x ≤ max 1 x` к
   machine-checked outward enclosure с остатком.
2. `exp`, `log`: machine-checked ряд с явным remainder bound; выбрать область
   и argument reduction.
3. `sin`, `cos`: argument reduction и remainder bounds с machine-checked
   оценкой.
4. Каждая функция — отдельный slice со своим аудитом; результат связывается
   с outward-моделью WP-3.

**Exit.** `machine_checked_transcendental_theorems` и
`machine_checked_series_remainders` перестают быть excluded там, где есть proof;
external hypothesis удалена или явно сужена с фиксацией оставшейся границы.

**Риск.** Mathlib может не покрывать нужные аналитические оценки; тогда
требуется research spike до первого proof slice. Решение D3.

---

### WP-5 — Stage 5: conformance compiled ядра (GS-06)

**Статус: DONE (scoped)** — completion review `proofs/WP-5_COMPLETION_REVIEW.md`
(2026-12-06). C5 → SCOPED_SATISFIED; strict C5 остаётся OPEN;
`verified_compiled_kernel` остаётся excluded до WP-9.

**Цель.** Снять C5.

**Шаги.**

1. **Решение D4:** выбрать один из трёх путей ADR §6.4:
   - formal spec → generated kernel code;
   - proved C/Cython conformance;
   - extracted kernel с Python binding.
2. Зафиксировать compiler version и флаги, запрещающие reassociation, и
   доказать, что floating-point путь не меняет proof-relevant поведение.
3. Снять hypothesis `cython_conformance_is_a_regression_bridge_not_a_kernel_proof`.
4. Доказать или явно сузить
   `proof_inputs_faithfully_serialize_the_mathematical_objects`.

**Exit (C5).** Есть machine-checked связь между формальной спецификацией и
реально исполняемым compiled ядром; `verified_compiled_kernel` остаётся в
`excluded_claims` до WP-9, а 이후 снимается только явным решением.

**Запрет.** Не выдавать regression-зеркало `stage5_reference` за proof conformance.

---

### WP-6 — снятие external hypotheses (GS-07)

**Статус: DONE (scoped)** — completion review `proofs/WP-6_COMPLETION_REVIEW.md`
(2026-12-06). C9 → SCOPED_SATISFIED как WP-6 exit record; strict C9 остаётся
OPEN при strict GATE-3 `BLOCKER`.

**Цель.** Снять C9 после WP-3/4/5.

**Шаги.**

1. Проверить все три гипотезы из `_TRUSTED_BASE_BOUNDARY` на актуальность.
2. Для каждой: удалить, сузить или заменить proof-backed условием; зафиксировать
   причину в ADR и manifest.
3. Добавить negative test: kernel theorem с непустыми `external_hypotheses`
   должен отклоняться, если для него заявлен machine-checked статус.

**Exit (C9).** Гипотезы сняты или явно сужены, и новая граница описана в ADR
и `CURRENT_DESC.md` без расширения non-claims.

---

### WP-7 — реальный remote CI proof job (GS-08, F-04)

**Цель.** Снять C6 и F-04.

**Шаги.**

1. **Решение D1** на push: без него F-04 принципиально не закрывается.
2. Подтвердить, что `proof.yml` (matrix `ubuntu-latest`, `windows-latest`,
   `macos-latest`) запускается на зафиксированном коммите; приложить логи.
3. Проверить, что workflow содержит: `manage_theorem_manifest.py --check`,
   pinned Lean toolchain, `lake build IntvalpyKernel`,
   `generate_proof_specs.py --check`, 65 proof test-модулей
   (единственный источник перечня — `PROOF_MODULES` в
   `test/test_proof_ci_workflow_contract.py`; точное равенство с workflow
   проверяет `test_proof_modules_are_explicit`). Нативная Stage 5 library
   остаётся в Ubuntu-only `tests.yml`: её сборка привязана к Ubuntu clang
   и Linux `.so`, поэтому кросс-платформенный proof job проверяет только
   role/order/wire-контракты и пропускает native-attestation ветки.
4. Добавить/проверить negative tests на подмену proof, statement, hash,
   toolchain и на падение job при несовпадении.
5. Привязать audit trail к commit hash.

**Exit (C6/F-04).** Есть remote логи успешного cross-platform proof job для
конкретного pinned commit; локальный replay не считается.

**Статус: DONE (strict)** — решение `D8` (2026-12-06,
`proofs/D8_F04_C6_STRICT_CLOSURE_RECORD.md`): F-04 `CLOSED_BY_D8`, C6 strict
`CLOSED_BY_D8` (3-ОС evidence на pinned HEAD). GATE-5 strict остаётся
`NOT PASSED` (критерий требует также strict C5 и C9 — они OPEN по дизайну).

---

### WP-8 — независимый completion review (GS-09, F-05)

**Цель.** Снять F-05.

**Шаги.**

1. Зафиксировать пакет inputs: pinned commit, `GAP_AUDIT_SCHEME.md`, три
   GAP-отчёта, `GAP_AUDIT_FINAL01_REPORT.md`, `proofs/WP8_INPUT_PACKAGE.md`,
   новый completion-audit checklist по C1–C10, все Lean/checker/CI артефакты.
2. Назначить human-ревьюера или модель с **отсутствием общего контекста** с
   implementer; зафиксировать модель/дату/изоляцию.
3. Получить отчёт с verdict по каждому C1–C10, axiom audit, replay Lean,
   проверкой bridge/conformance и явным статусом F-04/F-05.
4. Если три GAP-отчёта действительно сделаны независимыми моделями — отдельным
   решением D5 определить, можно ли считать F-05 частично снятым; автоматически
   этого не делать.

**Exit (F-05).** Есть задокументированный независимый review с подтверждением
всех десяти exit criteria.

---

### WP-9 — фиксация новой границы и completion audit (GS-10)

**Статус: DONE (на границе D9)** — freeze `3df9087` (D9),
delta-аудит `proofs/COMPLETION_AUDIT_C1_C10_DELTA_D9.md`
(`COMPLETION_AUDIT_DELTA_PASS`): C10 scoped `CLOSED_BY_D9`, strict `CLOSED`
на новой границе. Scoped Level 3 wording на новой границе — отдельным решением.

**Цель.** Снять C10 и получить право на объявление Level 3.

**Шаги.**

1. **Решение D6:** явный переход manifest из `declared`, новый freeze-tag,
   обновление `excluded_claims` и non-claims; `ORACLE_NON_CLAIMS` остаётся ровно
   из пяти элементов.
2. Проверить согласованность Python spec ↔ registry ↔ manifest ↔ generated docs.
3. Обновить `CURRENT_DESC.md` без коммита; docs/commit changelog — отдельно.
4. Провести completion audit по C1–C10; только после положительного verdict
   формулировка меняется на «Level 3 реализован machine-checked kernel в
   заявленном объёме».

**Exit (C10).** Новая граница зафиксирована в manifest, docs и журнале; none of
старых non-claims не расширено скрытым образом.

---

## 4. Последовательность и гейты

```text
WP-0 ──┐
WP-1 ──┼──> GATE-1 ──> WP-2 ──> GATE-2 ──> WP-3 ──> GATE-3 ──> WP-4 ──> GATE-4
                │                                                        │
                └──────────── WP-7 (после D1, повтор на каждом гейте) ────┤
                                                                          v
WP-5 (после WP-3) ──> WP-6 ──> GATE-5 ──> WP-8 ──> WP-9 ──> COMPLETION AUDIT
```

| Гейт | Вход | Критерий прохода |
|---|---|---|
| GATE-1 | WP-1 ADR и Lean модель | C1 закрыт; ADR принят; модель не расширяет границу |
| GATE-2 | WP-2 slice’ы | C2 закрыт; полная rational арифметика machine-checked |
| GATE-3 | WP-3 | C3 (rounding) и C4 закрыты; IEEE-754 модель executable |
| GATE-4 | WP-4 | C3 полностью закрыт; гипотеза transcendental снята/сужена |
| GATE-5 | WP-5 + WP-6 + WP-7 | C5, C9, C6, F-04 закрыты; remote логи есть |

Прохождение гейта фиксируется отдельной записью в `CURRENT_DESC.md` и кратким
audit-отчётом в `proofs/`. Возврат на предыдущий гейт означает повтор узких
audits затронутых slice’ов.

---

## 5. Матрица проверок

```text
# Lean, pinned toolchain
cd /home/serg/WORK/intvalpy/proofs
/home/serg/.elan/toolchains/leanprover--lean4---v4.36.0/bin/lake build IntvalpyKernel

# Manifest
cd /home/serg/WORK/intvalpy
/tmp/opencode/intvalpy-venv/bin/python proofs/manage_theorem_manifest.py --generate
/tmp/opencode/intvalpy-venv/bin/python proofs/manage_theorem_manifest.py --check

# Generated docs — только из каталога с установленным пакетом
cd /tmp/opencode
/tmp/opencode/intvalpy-venv/bin/python /home/serg/WORK/intvalpy/doc/generate_proof_specs.py --check

# Полный suite через installed wheel
cd /tmp/opencode
INTVALPY_STAGE5_REFERENCE_LIBRARY=/tmp/opencode/stage5a_extract/libstage5_reference.so \
/tmp/opencode/intvalpy-venv/bin/python -m unittest discover \
  -s /home/serg/WORK/intvalpy/test -t /home/serg/WORK/intvalpy/test -p '*.py'

# Гигиена коммита
git diff --check
rm -rf build intvalpy/kernel/interval_arithmetics.cpp
git status --short --untracked-files=no
```

Зелёный `--check` и 2605+ тестов — необходимые, но недостаточные условия;
Level 3 подтверждается только C1–C10 + completion audit.

---

## 6. Решения, требующие явного выбора пользователя

| ID | Решение | Почему нельзя решить автоматически |
|---|---|---|
| D1 | разрешить push для F-04 | текущая политика — локальные коммиты без push |
| D2 | модель binary64 в Lean | влияет на весь Stage 3 и стоимость доказательств |
| D3 | подход к transcendental | Mathlib-теоремы vs собственные remainder bounds |
| D4 | путь Stage 5 conformance | три взаимно исключающие стратегии ADR §6.4 |
| D5 | статус F-05 после трёх независимых аудитов | требует доказательства изоляции моделей и отдельного решения |
| D6 | переход manifest из `declared` и новый freeze-tag | меняет формальную границу и non-claims |

Все решения фиксируются в `CURRENT_DESC.md` до начала соответствующего WP.

---

## 7. Риски и меры

| Риск | Влияние | Мера |
|---|---|---|
| Модель `empty`/`NaI` окажется несовместимой с текущими improper-срезами | переделка части Stage 2 | WP-1 ADR ревьюится до proof-кода |
|Lean `Float` не пригоден для доказательств | C4 блокируется | заложить собственную битовую модель (D2) |
| Отсутствуют Mathlib-оценки для `exp/log/sin/cos` | C3 не закрывается | research spike перед WP-4 (D3) |
| Compiled conformance не доказуема без изменения кода | C5 блокируется | выбрать extraction path (D4) |
| Нет push / нет независимого ревьюера | F-04/F-05 остаются открытыми | D1 и D5 до WP-7/WP-8 |
| РасширениеScope до solver/end-to-end | смешение Level 3 и Level 4 | держать Phase 3/4 отдельным треком (§9) |
| Случайное добавление `verified` в ID | скрытый overclaim | проверка ID в каждом узком аудите и manifest `--check` |
| Утечка binary64/.mid в rational core | нарушение границы | negative tests и проверка bridge в каждом slice |

---

## 8. Definition of done для Level 3

Level 3 объявляется выполненным только при одновременном выполнении:

1. полная формальная модель `IR`/`KR` с `empty`/`NaI`/decorations;
2. machine-checked все арифметические операции и inclusion laws;
3. machine-checked outward rounding и элементарные функции;
4. executable/связанная IEEE-754 модель;
5. proof conformance реального Cython/compiled ядра;
6. реальный cross-platform CI proof job;
7. manifest и generated docs `--check` зелёные;
8. project-specific axioms отсутствуют;
9. external hypotheses сняты или явно сужены;
10. новая граница зафиксирована в manifest, `CURRENT_DESC.md` и документах.

До положительного completion audit остаются в силе все non-claims из
`LEVEL3_PLAN.md §8`: нельзя говорить `verified kernel`, machine-checked Cython,
formally verified elementary functions, отсутствие external hypotheses,
machine-checked end-to-end solver acceptance, реальный remote proof job или
завершённый внешний review.

---

## 9. Явно вне scope плана

- **Level 4 / Phase 3–4** (`PACKAGE_PLANS.md`): machine-checked solver theoremов
  глав 5–12 и end-to-end proof pipeline — отдельный трек, не блокер Level 3;
- полная decorations/exception-flags политика сверх модели WP-1;
-wrapper-совместимость с произвольными внешними floating-point библиотеками;
- любые изменения freeze-tag/toolchain/`ORACLE_NON_CLAIMS` до WP-9;
- push и внешняя публикация отчётов без решений D1/D5.

---

## 10. Ведение журнала

После каждого WP в `CURRENT_DESC.md` без коммита записываются: commit hash,
выполненные команды, результат аудита, статус гейта и оставшиеся blocker’ы.
Audit-отчёты и этот план остаются untracked до отдельного решения об их
фиксации; рабочее дерево формально остаётся в пределах замороженного
`stage6`/`declared` вплоть до WP-9.
