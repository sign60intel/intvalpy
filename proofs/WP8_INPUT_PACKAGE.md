# WP-8 INPUT PACKAGE — подготовка независимого completion review

Дата: 2026-11-30, перепривязан к HEAD 2026-12-06.
Pinned commit: `5696add` (D8: strict closure of F-04/C6 on three-OS evidence).

История: пакет изначально pinned к `b391242` (2026-11-30); 2026-11-30
пользователь принял D5 и закрыл F-05 волевым решением — см.
`proofs/D5_F05_CLOSURE_RECORD.md`. Настоящее обновление перепривязывает пакет
к текущему HEAD и НЕ является review, НЕ меняет manifest и НЕ объявляет Level 3.

ВАЖНО ДЛЯ РЕВЬЮЕРА: текущий harness (эта сессия) имеет общий контекст с
implementer и по `COMPLETION_REVIEW_SCHEME.md` дисквалифицирован как
независимый ревьюер (`REVIEW_NOT_INDEPENDENT`). Настоящий WP-8 review должен
выполнить human или модель без общего контекста с документированной изоляцией.

---

## 1. Состояние снимка (HEAD 5696add)

- Tracked-дерево на `5696add` чистое.
- Что вошло после `b391242` (релевантно ревьюеру):
  - WP-4 slices 35–40: 12 directed/outward-rounding теорем
    (exp/log/cos/sin/sqrt × rational-witness + outward-rounding) +
    снятие `machine_checked_series_remainders` там, где есть proof;
  - WP-5 completion review (`9f9daa0`, C5 scoped);
  - WP-6 completion review (`5993b46`, C9 scoped);
  - WP-7 evidence + doc-sync (`0dfe4c7`, 65 модулей вместо 45);
  - D8 strict closure F-04/C6 (`5696add`).
- Счётчики на pinned HEAD: 94 теоремы / 87 proof-файлов / 89 allowed claims /
  112 live checkers-claims / 65 proof-модулей.
- Manifest: `stage6` / `scoped_only` (без изменений с D6).

---

### Историческая запись 2026-11-30 (для трассируемости, не снимок)

- Tracked-дерево на `b391242` было чистым.
- Коммит `b391242` (NA-01) содержал один отслеживаемый файл:
  - `test/test_proof_ci_workflow_contract.py` — точное `assertEqual` между
    упорядоченными списками модулей workflow и `PROOF_MODULES`.
- Fix-коммит `501f040` содержал четыре отслеживаемых файла (proof-suite
  расширен с 19 до 45 модулей и др.).
- Актуальный снимок — преамбула выше (HEAD `5696add`).

---

## 2. Входные материалы для ревьюера

```text
GAP_AUDIT_SCHEME.md                          (441 строка, 2026-11-30)
GAP_LEVEL3_PLAN.md                           (WP-0…WP-9, D1–D6, GATE-1…5)
GAP_AUDIT_FINAL01_REPORT.md                  (сводный анализ трёх GAP-отчётов)
proofs/GAP_AUDIT01_REPORT.md
proofs/GAP_AUDIT02_REPORT.md
proofs/GAP_AUDIT03_REPORT.md
proofs/AUDIT69_SCOPED_READINESS_REVIEW.md
proofs/AUDIT70_P2_CI_COVERAGE_REPORT.md       (узкий аудит 501f040)
proofs/AUDIT71_NA01_CONTRACT_REPORT.md        (узкий аудит b391242)
proofs/NARROW_AUDIT01_REPORT.md               (Muse Spark 1.3 Contributor)
proofs/NARROW_AUDIT02_REPORT.md               (DeepSeek V4 Pro)
proofs/NARROW_AUDIT_FINAL01.md                (сводка двух аудитов)
NARROW_AUDIT_SCHEME.md
COMPLETION_REVIEW_SCHEME.md                  (схема WP-8 model completion review)
proofs/COMPLETION_REVIEW_MODEL_REPORT.md     (same-model technical replay)
proofs/D5_F05_CLOSURE_RECORD.md              (D5 override; F-05 закрыта)
proofs/WP-4 slices 35–40 specs/audits        (WP_L4_1_SLICE35–40_SPEC/AUDIT.md;
                                              12 outward-rounding теорем)
proofs/WP-5_COMPLETION_REVIEW.md             (C5 scoped)
proofs/WP-6_COMPLETION_REVIEW.md             (C9 scoped)
proofs/WP-7_F04_C6_EVIDENCE_5993B46.md       (3-ОС evidence на pinned HEAD)
proofs/D8_F04_C6_STRICT_CLOSURE_RECORD.md    (D8; F-04/C6 strict закрыты)
proofs/WP7_PENDING_REMOTE_RUN.md             (со status addendum 2026-12-06)
proofs/WP9_D6_DRAFT.md                       (черновик D6; не применён)
proofs/COMPLETION_AUDIT_DRYRUN_F04_OPEN.md   (dry-run DeepSeek V4 Pro / OpenCode Go)
proofs/SCOPED_COMPLETION_RECORD.md           (сводка текущей границы)
proofs/D6_TARGET_STATUS_MEMO.md              (D6 PENDING; рекомендация DEFERRED)
proofs/WP8_INPUT_PACKAGE.md                  (этот файл)
LEVEL3_PLAN.md
LEVEL3_FORMAL_KERNEL_ADR.md
LEVEL3_SCOPED_COMPLETION_ADR.md              (0400cc6; пометка theorem_id в 501f040)
LEVEL3_WP6_EXTERNAL_HYPOTHESES_ADR.md        (6eef43e)
PACKAGE_PLANS.md / PACKAGE_ANALYSIS.md / PACKAGE_BASIS.md
NARROWED_LIST.md / proofs/NARROWED_LIST_FINAL_REVIEW.md
CURRENT_DESC.md                              (журнал, не доказательство)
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

Ревьюер обязан получить **зафиксированный commit** и этот package, а не
«текущее состояние вообще». Любое утверждение привязывается к артефакту или
команде, а не к `CURRENT_DESC.md`.

---

## 3. Что уже проверено при подготовке (HEAD 5696add, 2026-12-06)

| Проверка | Результат |
|---|---|
| `test_proof_ci_workflow_contract` (installed wheel, `/tmp/opencode-clean`) | `Ran 16 tests … OK` |
| 65 модулей из `proof.yml` без Stage 5 native library | `Ran 1632 tests … OK (skipped=4)` |
| полный `unittest discover` | `Ran 3517 tests … OK (skipped=4)` |
| `manage_theorem_manifest.py --check` | `theorem manifest is current`, exit 0 |
| `generate_proof_specs.py --check` | `generated document is current`, exit 0 |
| `git diff --check` | чисто |
| Список модулей в `proof.yml` | 65 уникальных (`PROOF_MODULES` — единственный источник) |
| Remote evidence (authenticated, привязано к SHA) | Tests `47610087400` success; Proof `47610087399` success (ubuntu+windows+macos) на `0dfe4c7` (родитель pinned HEAD) |

Историческая сверка на `b391242` (2026-11-30, для трассируемости, не evidence):

| Проверка | Результат |
|---|---|
| `test_proof_ci_workflow_contract` | `Ran 14 tests … OK` |
| 45 модулей из `proof.yml` | `Ran 1273 tests … OK (skipped=3)` |
| `manage_theorem_manifest.py --check` | `theorem manifest is current`, exit 0 |
| `generate_proof_specs.py --check` | `generated document is current`, exit 0 |
| `git diff --check` | чисто |
| Список модулей в `proof.yml` | 45 уникальных; 19 WP-2 + 11 WP-3 + 6 WP-4/WP-6 + 9 WP-5 |
| Stage 5 native library | остаётся в Ubuntu-only `tests.yml`; cross-platform job пропускает три native-ветки |
| Узкий аудит `proofs/AUDIT70_P2_CI_COVERAGE_REPORT.md` | `AUDIT_CLEAN_WITH_INFO`; P0/P1/P2=0, INFO=1 (NA-01); GAP-04 принят в узком смысле |
| INFO-fix NA-01 (коммит `b391242`) | `AUDIT71` = `AUDIT_CLEAN`; P0/P1/P2/INFO=0; 14 OK; 1273 OK; все мутации контракта ловятся |
| Model completion replay `proofs/COMPLETION_REVIEW_MODEL_REPORT.md` | `REVIEW_NOT_INDEPENDENT` (тот же harness/model `big-pickle`); F-05 OPEN; технических P0/P2/INFO нет, P1 — ожидаемые открытые вопросы F-04/F-05/C10; Lean build exit 0 (18442 jobs) |

Три skip-теста — ожидаемые ветки `Stage 5 native attestation`, которые требуют
`.so`, собранной по Ubuntu-clang pin. Кросс-платформенный proof job намеренно
не собирает эту библиотеку.

---

## 4. Статусы по WP-8 (на pinned HEAD 5696add)

| Элемент | Статус |
|---|---|
| WP-0…WP-7 | выполнены (WP-4–WP-7 — после `b391242`; см. §1) |
| GATE-3 strict | `BLOCKER` (scoped-прочтение принято, strict не закрыт) |
| GATE-4 strict | не пройден |
| GATE-5 scoped | `PASSED`; GATE-5 strict `NOT PASSED` (нужны strict C5/C9) |
| C1/C2/C7/C8 | CLOSED |
| C3/C4/C5 | SCOPED_SATISFIED, не strict CLOSED |
| C9 | CLOSED как scoped WP-6 exit record |
| C10 | `CLOSED_BY_D6` scoped; strict `OPEN` (audit pending) |
| F-04/C6 | `CLOSED_BY_D8` strict (3-ОС evidence; scoped history `CLOSED_BY_D7`) |
| F-05 | **CLOSED_BY_D5** + независимый scoped review 2026-12-06 (см. ниже) |
| D5 | `ACCEPTED (EXPLICIT_USER_DECISION)` — закрывает только F-05/WP-8 |
| D1 | push выполняется владельцем в personal remote; `origin/master` не тронут |
| D8 | `ACCEPTED (EXPLICIT_USER_DECISION)` — закрывает F-04/C6 strict |
| Level 3 | scoped wording `DECLARED_SCOPED` (strict NOT CLAIMED) |
| Level 4 | `DECLARED` scoped sense 2026-12-02 (strict не заявлен) |

---

## 5. Требование к ревьюеру

1. Human-ревьюер или модель с точным ID/version, датой, способом изоляции и
   списком выданных входных материалов.
2. Verdict по каждому C1–C10 отдельно в scoped и strict прочтении.
3. Axiom audit, replay Lean, bridge/conformance boundary check.
4. Явный статус F-04 и F-05; автоматический partial credit трём GAP-отчётам
   не даётся.
5. В отчёте прямо указать, что он не меняет manifest и не объявляет Level 3.
6. Текущая сессия/харнес (общий контекст с implementer) дисквалифицирована:
   её отчёт может быть только `REVIEW_NOT_INDEPENDENT` (технический replay).
   Ревьюер обязан подтвердить отсутствие общего контекста до начала.
7. Ревьюер работает строго на pinned commit `5696add`; любые новые коммиты
   после пина — вне объёма review (требуется re-pin и повтор).

Текущая сессия обладает общим контекстом с implementer, поэтому **не может**
сама засчитаться как независимый ревьюер. `AUDIT03` (GLM-5.3, fresh session,
другая модель) является лучшим кандидатом.

Пользователь принял D5 как явное волевое решение, поэтому F-05 закрыта без
переклассификации этих отчётов в независимые. См. `proofs/D5_F05_CLOSURE_RECORD.md`.

---

## 6. Оговорка

Независимый WP-8 review выполнен 2026-12-06:
`proofs/COMPLETION_REVIEW_DEEPSEEK_V41_FLASH_WP8.md`
(`deepseek-v4.1-flash` via `opencode-go`, fresh session, pin `5696add`).
Verdict: `COMPLETION_REVIEW_SCOPED_PASS_PENDING_F04_C10`,
independence `INDEPENDENT_REVIEW_VALID`, P0/P1 нет, 3×P2 + 1×INFO
(CR-01/CR-02 закрыты re-pin `ac8baf5` и sync `3e4af2d` уже на HEAD;
CR-03 частично: evidence D8 на родителе пина, дельта — только
governance-docs; CR-04 — оговорка брифа, без влияния).
F-05: `CLOSED_BY_D5`, поддержан независимым scoped review, GAP-отчёты
не переклассифицированы. Lean replay локально недоступен ревьюеру
(нет сети/кэша); покрыт Proof CI на 3 ОС.

Пакет подготовлен по запросу пользователя. Он не является completion review,
не закрывает F-05/C10/D6 сам по себе (F-05 закрыта D5, F-04/C6 — D8,
отдельными решениями), не меняет freeze-tag, toolchain pin,
`ORACLE_NON_CLAIMS` и не даёт права на формулировку «Level 3 реализован».
Manifest остаётся `"stage": "stage6"`, `"status": "scoped_only"`.
