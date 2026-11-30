# WP-8 INPUT PACKAGE — подготовка независимого completion review

Дата: 2026-11-30.
Pinned commit: `b3912425299fe6c25deffaec19e913fd54c364b7` (`Enforce exact proof workflow module list`), поверх `501f040` (`Expand proof job coverage to all kernel slice checkers`) и `0400cc6`.

Это **пакет входных материалов для WP-8**, не сам completion review. Первоначально
он не закрывал F-05; 2026-11-30 пользователь принял D5 и закрыл F-05 волевым
решением — см. `proofs/D5_F05_CLOSURE_RECORD.md`. Пакет по-прежнему не меняет
manifest и не объявляет Level 3.

---

## 1. Состояние снимка

- Tracked-дерево на `b391242` чистое.
- Коммит `b391242` (NA-01) содержит один отслеживаемый файл:
  - `test/test_proof_ci_workflow_contract.py` — точное `assertEqual` между
    упорядоченными списками модулей workflow и `PROOF_MODULES`.
- Fix-коммит `501f040` содержит четыре отслеживаемых файла:
  - `.github/workflows/proof.yml` — proof-suite расширен с 19 до 45 модулей;
  - `test/test_proof_ci_workflow_contract.py` — контракт расширен и обновлён;
  - `LEVEL3_SCOPED_COMPLETION_ADR.md` — два ID помечены как `theorem_id`;
  - `proofs/README.md` — уточнён статус `Stage1Scope.lean`.
- `GAP_LEVEL3_PLAN.md`, `NARROW_AUDIT_SCHEME.md`, `GAP_AUDIT_FINAL01_REPORT.md`
  и этот package остаются untracked; в коммит не включены.
- Audit-артефакты (`GAP_AUDIT_*`, `CURRENT_DESC.md`, этот файл) остаются
  untracked / ignorable. Fix-коммит создан отдельно; push не выполнялся.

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
proofs/WP7_PENDING_REMOTE_RUN.md             (post-WP-8 package; push не выполнен)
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

## 3. Что уже проверено при подготовке

| Проверка | Результат |
|---|---|
| `test_proof_ci_workflow_contract` (installed wheel, `/tmp/opencode`) | `Ran 14 tests … OK` |
| 45 модулей из `proof.yml` без Stage 5 native library | `Ran 1273 tests … OK (skipped=3)` |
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

## 4. Статусы по WP-8

| Элемент | Статус |
|---|---|
| WP-0…WP-6 | выполнены в scoped sense; ADR `0400cc6` принят |
| GATE-3 strict | `BLOCKER` (scoped-прочтение принято, strict не закрыт) |
| GATE-4/GATE-5 strict | не пройдены |
| C1/C2/C7/C8 | CLOSED |
| C3/C4/C5 | SCOPED_SATISFIED, не strict CLOSED |
| C9 | CLOSED as scoped WP-6 exit record |
| GAP-04/P2 | FIX ACCEPTED в узком смысле: коммит `501f040`, аудит `AUDIT70` = `AUDIT_CLEAN_WITH_INFO` (NA-01 INFO) |
| NA-01 INFO | FIX ACCEPTED: коммит `b391242`, аудит `AUDIT71` = `AUDIT_CLEAN` |
| F-04/C6 | OPEN — push отменён, remote логов нет |
| F-05 | **CLOSED_BY_D5** — явное пользовательское решение 2026-11-30 (`proofs/D5_F05_CLOSURE_RECORD.md`); не independent review, старые отчёты не переклассифицированы |
| D5 | `ACCEPTED (EXPLICIT_USER_DECISION)` — закрывает только F-05/WP-8 |
| D1 | `DEFERRED_NO_OWNER_AUTH` — push недоступен; см. `proofs/WP7_PENDING_REMOTE_RUN.md` |
| Completion audit dry-run | `DRYRUN_SCOPED_WITH_F04_OPEN` (`opencode-go/deepseek-v4-pro`, fresh-context; не финальный audit) |
| Scoped completion record | `proofs/SCOPED_COMPLETION_RECORD.md` — единая сводка границы; F-04/C6 OPEN, Level 3 НЕ объявлен |
| D6 target status memo | `proofs/D6_TARGET_STATUS_MEMO.md` — D6 PENDING; рекомендация `DEFERRED` до F-04 |
| C10/D6 | OPEN — manifest `stage6`/`declared`; см. `proofs/WP9_D6_DRAFT.md` |
| Level 3 | НЕ объявлен |

---

## 5. Требование к ревьюеру

1. Human-ревьюер или модель с точным ID/version, датой, способом изоляции и
   списком выданных входных материалов.
2. Verdict по каждому C1–C10 отдельно в scoped и strict прочтении.
3. Axiom audit, replay Lean, bridge/conformance boundary check.
4. Явный статус F-04 и F-05; автоматический partial credit трём GAP-отчётам
   не даётся.
5. В отчёте прямо указать, что он не меняет manifest и не объявляет Level 3.

Текущая сессия обладает общим контекстом с implementer, поэтому **не может**
сама засчитаться как независимый ревьюер. `AUDIT03` (GLM-5.3, fresh session,
другая модель) является лучшим кандидатом.

Пользователь принял D5 как явное волевое решение, поэтому F-05 закрыта без
переклассификации этих отчётов в независимые. См. `proofs/D5_F05_CLOSURE_RECORD.md`.

---

## 6. Оговорка

Пакет подготовлен по запросу пользователя с вариантом «Prepare inputs,
keep OPEN». Он не является completion review, не закрывает F-04/F-05/C10/D6,
не меняет freeze-tag, toolchain pin, `ORACLE_NON_CLAIMS` и не даёт права на
формулировку «Level 3 реализован». Manifest остаётся
`"stage": "stage6"`, `"status": "declared"`.
