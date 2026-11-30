# GAP_AUDIT03 — независимый gap audit проекта intvalpy (snapshot `0400cc6`)

Дата: 2026-11-30.
Схема: `GAP_AUDIT_SCHEME.md` (441 строка, редакция от 2026-11-30, после ADR `0400cc6`
и readiness-review `proofs/AUDIT69_SCOPED_READINESS_REVIEW.md`).

> Gap audit — не финальный completion audit и не основание объявить Level 3.
> Отчёт ничего не меняет, не коммитит и не делает push. Остаётся untracked.
> Наличие открытых gap — ожидаемое состояние; `CLEAN` не используется.

Серия: третий gap audit на этом снимке. `GAP_AUDIT01` — Muse Spark 1.3 Contributor
(2026-11-30); `GAP_AUDIT02` — DeepSeek V4 Pro (2026-11-30); настоящий отчёт —
третий, от другой модели (см. §2).

---

## 1. Snapshot

- **Commit:** `0400cc6640af789b1411c031acf4c8a89af72f42` — `Accept scoped Level 3
  completion ADR`, дата коммита 2026-11-30 01:02:03 +0700. Совпадает с контрольной
  точкой схемы (§2: «текущая контрольная точка — `0400cc6`»).
- **Ветка:** `master`; `git status -sb` → `master...origin/master [ahead 234]`;
  отслеживаемые файлы чистые; десятки untracked `*_REPORT.md` / планов / ADR —
  журнал и отчёты, не код.
- **Remote:** `origin = https://github.com/AndrosovAS/intvalpy.git`;
  `git ls-remote origin master` → `cb1f73fc7b3a5b46f19edd489afad4e3ea8f2151`
  (проверено по сети, read-only). Локальный `HEAD` на 234 коммита впереди;
  **push не выполнялся**, authenticated remote proof job отсутствует,
  `gh auth status` → «not logged into any GitHub hosts».
- **Manifest** `proofs/theorem_manifest.json`: `stage = "stage6"`,
  `status = "declared"`, 83 theorem-записи (78 уникальных `bound_claim`), 81
  `proof_files`, freeze fingerprint `04da84aa…` (не менялся).
- **Toolchain:** `proofs/lean-toolchain` = `leanprover/lean4:v4.36.0`;
  `proofs/toolchain.json`: Lean 4.36.0, release `611c117b…`, Mathlib
  `6c9a0a07…`, 78 allowed bound claims, allowed axioms ровно
  `{Classical.choice, propext, quot.sound}`.

---

## 2. Ревьюер, изоляция и входные материалы

- **Ревьюер:** модель **GLM-5.3** (provider `opencode-go`, model ID `glm-5.3`),
  дата 2026-11-30.
- **Изоляция:** fresh session, инициированная пользователем напрямую (не
  subagent); **нет общего conversational history с implementer** — весь контекст
  ревьюера получен из артефактов репозитория в этом снимке, а не из истории
  сессии implementer. Ограничение изоляции: тот же harness-класс (OpenCode), и
  независимость от implementer не может быть доказана криптографически — только
  задокументирована. По §1.1 схемы ревьюер на другой модели допустим для gap
  audit; по §1.2 для F-05 самопосвящение невозможно — **этот отчёт сам по себе
  не закрывает F-05** и оставляет решение D5 пользователю.
- Отличие от предыдущих отчётов серии: GAP_AUDIT01 зафиксировал общий history с
  implementer («Изоляция: нет»), GAP_AUDIT02 — fresh-context subagent того же
  harness. Настоящий отчёт — fresh-context основная сессия другой модели без
  доступа к истории implementer.

### Входные материалы

```text
GAP_AUDIT_SCHEME.md, LEVEL3_PLAN.md, GAP_LEVEL3_PLAN.md
LEVEL3_FORMAL_KERNEL_ADR.md, LEVEL3_SCOPED_COMPLETION_ADR.md (0400cc6)
LEVEL3_WP6_EXTERNAL_HYPOTHESES_ADR.md (6eef43e)
LEVEL3_WP5_*_ADR.md, LEVEL3_WP3_*_ADR.md, LEVEL3_WP4_*_ADR.md (границы срезов)
PACKAGE_PLANS.md / PACKAGE_ANALYSIS.md / PACKAGE_BASIS.md
NARROWED_LIST.md, CURRENT_DESC.md (журнал, не доказательство)
proofs/README.md, proofs/theorem_registry.json, proofs/theorem_manifest.json
proofs/toolchain.json, proofs/lakefile.toml, proofs/lean-toolchain,
proofs/lake-manifest.json
doc/src/proof_specs.rst, doc/generate_proof_specs.py
.github/workflows/proof.yml, .github/workflows/tests.yml
все proofs/kernel/*.lean (81 файл), proofs/POST_STAGE6_*.md
intvalpy/kernel/proof_carrying.py, intvalpy/kernel/__init__.py
intvalpy/kernel/stage5_regression_oracle.py, intvalpy/kernel/stage5_reference.py
test/test_*.py (особенно negative tests и test_rational_witness_role.py)
proofs/AUDIT69_SCOPED_READINESS_REVIEW.md, proofs/GAP_AUDIT01_REPORT.md,
proofs/GAP_AUDIT02_REPORT.md
setup.py / pyproject.toml
```

`CURRENT_DESC.md` и прошлые audit-отчёты использовались как журнал; каждое
утверждение ниже привязано к артефакту или команде из §3.

---

## 3. Выполненные команды (коды возврата и счётчики)

Все проверки выполнялись против зафиксированного снимка `0400cc6`
(отслеживаемое дерево чистое). Python-проверки — из `/tmp/opencode` против
установленного wheel `intvalpy 2.0.3` (venv `/tmp/opencode/intvalpy-venv`,
Python 3.12.16), как требует схема (§3.5–3.6) и `proofs/README.md:295-299`.

| # | Команда | Результат | Exit |
|---|---|---|---|
| 1 | `git rev-parse HEAD`; `git status -sb` | `0400cc6…`; `master...origin/master [ahead 234]`, tracked clean | 0 |
| 2 | `git ls-remote origin master` (read-only) | `cb1f73f…` — remote не продвинут, push не выполнялся | 0 |
| 3 | `lake build IntvalpyKernel` (pinned `/home/serg/.elan/toolchains/leanprover--lean4---v4.36.0/bin`) | `Build completed successfully (18442 jobs).` | 0 |
| 4 | `python proofs/manage_theorem_manifest.py --check` | `theorem manifest is current` | 0 |
| 5 | `python doc/generate_proof_specs.py --check` (из `/tmp/opencode`, installed wheel) | `generated document is current` | 0 |
| 6 | Axiom-grep: `grep -rnE 'sorry\|admit\|\baxiom\b\|unsafe\|\+native' proofs/kernel/` | пусто (единственное текстовое совпадение `axiom` — комментарий `…any axiom.` в `KRMultiplication.lean:19`; в трёх файлах `#print axioms` — команды аудита, не декларации) | — |
| 7 | Axiom-probe: `lake env lean` на сгенерированном файле со `#print axioms` для **всех** 179 объявлений `theorem` в 78 компилируемых модулях | 176 разобрано: 10 не зависят от аксиом, 166 зависят только от подмножеств `{propext, Classical.choice, Quot.sound}`; **чужих аксиом 0**; 3 «ошибки» probe объяснены и не являются теоремами ядра (см. §7) | 0* |
| 8 | Manifest-анализ (json): 83 theorem / 81 proof_file / 78 bound_claim; `trusted_axioms` по всем 83 — только стандартные; `external_hypotheses` непустых — **0/83**; `IEEE_754_rounding` в `excluded_claims` — **83/83**; ID со словом `verified` — **0** | — | — |
| 9 | Registry-анализ: 83 записи, `external_hypotheses` непустых — **0**; toolchain allowlist 78 ↔ manifest 78 — полное совпадение в обе стороны | — | — |
| 10 | Live trusted base (installed wheel): `trusted_base_checkers()` — **101**; все 78 manifest-claim имеют живой checker; `trusted_base_boundary_facts()` — 2 scope-token, 10 excluded claims, attestation-канал `trusted harness observation outside proof.inputs` | — | — |
| 11 | `ORACLE_NON_CLAIMS` (`stage5_regression_oracle.py:42-48`) | ровно 5: `cython_conformance, compiled_binary64_conformance, verified_kernel_implementation, full_binary64_coverage, out_of_range_enclosure` | — |
| 12 | 19-модульный proof-suite (список `proof.yml:91-110`; `INTVALPY_SOURCE_ROOT`, `INTVALPY_STAGE5_REFERENCE_LIBRARY=/tmp/opencode/libstage5_adr.so`, `PYTHONPATH=…/test`) | `Ran 753 tests … OK` | 0 |
| 13 | Stage 5 группа (9 модулей `test_stage5_*`) | `Ran 164 tests … OK` | 0 |
| 14 | Binary64 группа (11 модулей `test_binary64_*`) | `Ran 214 tests … OK` | 0 |
| 15 | Rational-witness группа (5 модулей `test_*_(rational_)witness*_core`) | `Ran 114 tests … OK` | 0 |
| 16 | `test_rational_witness_role.py` (WP-6 slice) | `Ran 26 tests … OK` | 0 |
| 17 | Байт-идентичность девяти WP-6 spec-local excluded-токенов (`LEVEL3_WP6_EXTERNAL_HYPOTHESES_ADR.md:185-205`) в manifest, registry, `proof_carrying.py`, `doc/src/proof_specs.rst`, `proofs/POST_STAGE6_RATIONAL_WITNESS_ROLE.md`, `test/test_rational_witness_role.py` | идентичны во всех шести местах | — |
| 18 | ADR evidence-list: резолюция всех 23 ID из `LEVEL3_SCOPED_COMPLETION_ADR.md:57-93` | 23/23 резолвятся: 21 как `bound_claim`, 2 (`kernel.directed_rounding_bounds.v1`, `kernel.outward_operation_endpoints.v1`) как `theorem_id` под claim `kernel.outward_rounding_arithmetic.v1`; `proof_file` каждого совпадает с ADR-маппингом; гипотезы пусты, аксиомы стандартные | — |
| 19 | Freeze fingerprint manifest (`toolchain.fingerprint.sha256`) | `04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031` — соответствует журналу, не менялся | — |
| 20 | `gh auth status` | not logged into any GitHub hosts (push невозможен без отдельной аутентификации) | 1 |

\* exit codes 6/7 отражают `grep`/артефакты probe, а не сборку: сам `lake env lean`
завершил выводом всех 176 результатов; три `unknown constant` разобраны в §7.

Итого focused-тестов: **1271 OK** (753 + 164 + 214 + 114 + 26). Полный suite не
запускался — по §3 схемы он не может заменять формальный аудит.

Временные probe-файлы аудита (`/tmp/opencode/gapaudit03_axioms.lean`,
`.out`) удалены после использования; build-артефакты в рабочем дереве не
оставлялись; `git status --untracked-files=no` чист.

---

## 4. Таблица C1–C10 (scoped / strict раздельно)

| ID | Exit criterion | Evidence (этот снимок) | Scoped | Strict | Verdict |
|---|---|---|---|---|---|
| C1 | формальная модель `IR`/`KR` с `empty`/`NaI`/decorations | `kernel/Basic.lean`; `kernel/BoundaryStateModel.lean:4-45` (empty/NaI/finite-таблица); `kernel/DecoratedAddBoundary.lean`, `kernel/DecoratedMulBoundary.lean` (decoration-minimum); ADR `LEVEL3_BOUNDARY_MODEL_ADR.md`; 83/83 manifest-записи покрыты | SATISFIED | CLOSED | **CLOSED** |
| C2 | machine-checked арифметика и inclusion laws | lake build 18442 OK; операции add/sub/mul/inv/neg/dual/opp/pro, inclusion isotonicity, identity/lattice/duality laws, zero-divisor iff (`kernel/KaucherZeroDivisorIff.lean`), true zero division, bounded powers; claim map 78 ↔ 101 live checkers | SATISFIED | CLOSED | **CLOSED** |
| C3 | machine-checked outward rounding и элементарные функции | directed/outward bounds (`OutwardRounding`, `OutwardArithmetic`, `RoundingContext`), binary64 positive-normal add/sub/mul/div, zero/subnormal, out-of-range, infinity/NaN exclusion, checker `fenv`-independence, 4 rational-witness enclosure (sqrt/exp/log-artanh/cos/sin); non-claims `machine_checked_transcendental_theorems`, `machine_checked_series_remainders`, `global_argument_reduction`, `IEEE_754_rounding` сохранены (83/83 per-claim) | **SCOPED_SATISFIED** | PARTIAL | **SCOPED_SATISFIED** |
| C4 | executable/связанная IEEE-754 модель | побитовая binary64-модель на `Nat`/`Bool`/`Fraction` (`Binary64*.lean`), executable, связана с реальными claim'ами через Python-checker'и с exact built-in wire (команды 10, 14: 214 OK) | **SCOPED_SATISFIED** | OPEN | **SCOPED_SATISFIED** |
| C5 | proof conformance реального compiled ядра | D4 вариант C: `Stage5Mirror/Reference/EndpointOrder/ExportedOrder/BridgeRole/WireSerialization` + `RationalWitnessRole`; native attestation вне `proof.inputs` (boundary); reference library — regression mirror (`ORACLE_NON_CLAIMS`=5); 164 OK | **SCOPED_SATISFIED** | OPEN | **SCOPED_SATISFIED** |
| C6 | реальный cross-platform CI proof job | `proof.yml` соответствует содержанию (matrix ubuntu/windows/macos, pinned Lean, `lake build`, `--check`×2, 19 модулей), **но remote логов нет**: origin/master = `cb1f73f` (команда 2), push не выполнялся | — | OPEN | **OPEN** (F-04) |
| C7 | manifest и generated docs `--check` зелёные | команды 4, 5: оба exit 0 | GREEN | GREEN | **CLOSED** (недостаточно само по себе) |
| C8 | project-specific axioms отсутствуют | команды 6–8: `sorry`/`admit`/`axiom`-деклараций нет; 176 theorem в probe — только `{Classical.choice, propext, quot.sound}` (10 вообще без аксиом); registry `trusted_axioms` 83/83 стандартные | VERIFIED | VERIFIED | **CLOSED** |
| C9 | external hypotheses сняты или явно сужены | ADR `f566d25`+`9027519` (удалена), `88b0f28`+`6bfe586` (сужена), `6eef43e`+`d55295e` (сужена); живой boundary — ровно 2 scope-token (команда 10); broad-токены отсутствуют; 0/83 непустых `external_hypotheses` | CLOSED (scoped WP-6 exit record) | — | **CLOSED as scoped** |
| C10 | новая граница зафиксирована в manifest/`CURRENT_DESC.md`/docs | manifest всё ещё `stage6`/`declared`; D6 не принят; freeze-tag не обновлён; completion audit не проводился | — | OPEN | **OPEN** (D6) |

Strict GATE-3 = `BLOCKER`; strict GATE-4 и GATE-5 не пройдены. Scoped
удовлетворение C3/C4/C5 — это reduction of the claim (ADR `0400cc6` §1), а не
доказательство исходных strict-критериев.

Десять non-claims из §0 схемы проверены в живом boundary/manifest и сохранены
(не расширены): `verified_compiled_kernel`, `verified_libm_conformance`,
`full_binary64_conformance`, `compiled_fenv_conformance`, `IEEE_754_rounding`,
`machine_checked_transcendental_theorems`, `machine_checked_series_remainders`,
`global_argument_reduction`, `stage5_extracted_kernel_implementation`,
`extracted_c_binary_conformance`.

---

## 5. Ответы G0–G5

### G0 — достаточно ли данных для завершения Level 3

- **machine-checked в scoped sense: достаточно.** Lake replay 18442 jobs OK на
  pinned toolchain; 83/83 theorem с пустыми `external_hypotheses` и живыми
  checker'ами; 23/23 ADR evidence-ID резолвятся с корректным `proof_file`
  (команда 18); axiom audit без чужих аксиом.
- **conformance strict sense: нет.** Все десять non-claims сохранены; strict
  GATE-3/GATE-4/GATE-5 не пройдены; compiled/host-double conformance не
  заявлена.
- **CI-доказательства: нет.** Remote логов нет; push не выполнялся (подтверждено
  `ls-remote`); локальный replay — не evidence.
- **независимый review: нет.** F-05 OPEN; см. GAP-02 и §8 о D5.
- **external hypotheses сняты: да.** Все три исходные гипотезы удалены/сужены;
  в живом boundary только 2 scope-token.
- **перевод manifest из `declared`: нет.** D6 после GATE-5 и WP-8; C10 OPEN.

**Ответ G0:** machine-checked часть готова в scoped sense; **Level 3 не готов**
из-за F-04/C6, F-05 и D6/C10. Совпадает с ожиданием схемы (§4 G0).

### G1 — полнота перечня оставшихся работ

Категории схемы покрыты и уже закрыты или явно отслежены: formal kernel
coverage (C1/C2 CLOSED), boundary semantics (empty/NaI/decorations в
модели), division/zero divisors (WP-2: true zero division, iff-классификация,
bounded powers), IEEE-754 model and rounding (WP-3 scoped), elementary
functions (WP-4 scoped: 4 witness-enclosure), compiled conformance (WP-5
scoped, D4-C), solver theorem coverage (вне scope Level 3 — Phase 3,
`GAP_LEVEL3_PLAN.md §9`), end-to-end pipeline (753 OK), CI (C6/F-04 OPEN),
external review (F-05 OPEN), manifest/docs governance (C10/D6 OPEN).
Scoped vs strict для C3/C4/C5 зафиксированы раздельно (§4). Один реальный
пропуск в перечне CI-работ — **GAP-04/P2**: proof-suite в `proof.yml` не
запускает checker-тесты срезов WP-3…WP-6 (binary64 214, witness 114, stage5
164, role 26 — все гонялись только локально). Порядок закрытия корректен (G5).

### G2 — честность proof-carrying slices

Проверено на полном множестве (не только последний slice):

- **claim ↔ theorem ↔ checker ↔ spec ↔ registry ↔ manifest ↔ docs:**
  `--check`×2 exit 0; 78 bound claims ↔ 101 live checkers без пропусков
  (команды 8–10, 12–16); registry↔manifest↔toolchain allowlist совпадают
  в обе стороны (команда 9).
- **`external_hypotheses` пусты для новых spec:** 0/83 непустых в manifest и
  registry.
- **exclusion list не слабее statement:** `kernel.rational_witness_role.v1`
  несёт ровно девять токенов, байт-идентичных в шести местах (команда 17);
  `IEEE_754_rounding` исключён в 83/83 claims; десять глобальных non-claims
  присутствуют в boundary.
- **checker не читает `is_certified`:** dispatch `check_certificate_by_trusted_base`
  (`proof_carrying.py:17685-17710`) выбирает checker только по `claim`;
  `is_certified` — вычисляемое свойство `report.is_valid and report.claim_holds`
  (`nonlinear/proof_pipeline.py:64-72`); negative test
  `test_declared_flags_and_public_pins_cannot_change_acceptance`
  (`test_rational_witness_role.py:495`) подставляет `inputs['is_certified']=True`
  и требует отказа.
- **exact built-in wire и canonical digest recompute, subclass-подмены
  отвергаются:** `_plain_exact_builtin_envelope`/`_plain_exact_builtin_wire`
  и `type(certificate) is not Certificate` в каждом checker (например,
  `proof_carrying.py:5038,5248,5442,5663,5882,7509`); wire-hardening группа 214 OK
  включая `test_spoofed_*`, `test_stateful_envelope_is_rejected`,
  `test_facts_wrappers_cannot_be_bypassed`.
- **negative tests реально отклоняют подмену:** `test_rational_witness_role.py`
  содержит `test_wrong_shortened_or_reordered_claims_are_rejected`,
  `test_registry_checker_drift_is_detected`, `test_boundary_scope_drift_is_detected`,
  `test_exclusion_drift_is_detected`, `test_digest_binding_is_recomputed`,
  `test_non_empty_external_hypotheses_is_rejected`,
  `test_stale_hash_foreign_claim_and_version_are_rejected` (26 OK);
  `test_proof_carrying.py` — 86 тестов включая подмену claim/version/hash/inputs.
- **живые registry-маппинги совпадают с ожидаемыми callables:** все 78
  manifest-claims имеют checker в live trusted base; для ключевых срезов
  проверено явно: `kernel.outward_rounding_arithmetic.v1` →
  `check_outward_arithmetic_proof`, `kernel.rational_witness_role.v1` →
  `check_rational_witness_role_proof` (команда 10).

**Ответ G2:** proof-carrying slices честны; переоценки не найдено. Одна
методологическая неточность в самой записи evidence в ADR — GAP-05/INFO
(не влияет на статус).

### G3 — external hypotheses

Три исходные гипотезы (`LEVEL3_FORMAL_KERNEL_ADR.md §1:30-33`):

```text
proof_inputs_faithfully_serialize_the_mathematical_objects    → сужена ADR 88b0f28 + slice 6bfe586
rational_enclosures_for_sqrt_exp_log_sin_and_cos_are_sound    → сужена ADR 6eef43e + slice d55295e
cython_conformance_is_a_regression_bridge_not_a_kernel_proof → удалена ADR f566d25 + slice 9027519
```

Живой boundary (`proof_carrying.py:17632-17667`, подтверждён из installed wheel
командой 10) содержит ровно **2 scope-token**:

```text
legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path
other_transcendental_paths_are_outside_machine_checked_kernel_scope
```

Broad-токены отсутствуют (grep по всем трём исходным формулировкам — только в
исторических ADR/журнале). Стек exclusion-токенов не расширен: 10 унаследованных
excluded claims без изменений; `ORACLE_NON_CLAIMS` = ровно 5 (команда 11);
freeze fingerprint и toolchain pin не тронуты (команда 19).

**Ответ G3:** broad-гипотез сняты, scope-token присутствуют, стек исключений
не расширен скрыто.

### G4 — F-04 и F-05

- **F-04 / C6 — OPEN.** Push отменён пользователем; `git push` был отклонён из-за
  отсутствия GitHub-credentials (`CURRENT_DESC.md:10209-10222`), что
  подтверждено этим аудитом: `ls-remote` показывает remote на `cb1f73f`,
  `gh` не авторизован. Workflow-файл корректен по содержанию, но remote proof
  job для pinned-коммитов не запускался и не мог запуститься. Локальный replay
  (§3) не закрывает F-04.
- **F-05 — OPEN.** Требованиям §G4.5 схемы не удовлетворяет ни один из
  имеющихся источников автоматически: GAP_AUDIT01 зафиксировал общий history с
  implementer; GAP_AUDIT02 — fresh-context subagent того же harness; настоящий
  отчёт — fresh-context другая модель без общего history, но в том же
  harness-классе, и независимость недоказуема. Решение **D5 остаётся за
  пользователем** (см. §8). Частичный кредит никому не начислен этим отчётом
  автоматически.

**Ответ G4:** F-04 OPEN, F-05 OPEN, D5 не принят.

### G5 — порядок закрытия

Текущий порядок из ADR `0400cc6` §4 корректен, непротиворечив и согласован с
`GAP_LEVEL3_PLAN.md §4`:

```text
scoped C3/C4/C5 ADR + C9 exit record   (выполнено: 0400cc6 + журнал)
  → WP-8 inputs                         (готово: схема + серия отчётов)
  → шаг 4 D1 push + preliminary remote job   (отменено пользователем)
  → WP-8 independent review             (частично: серия fresh-context отчётов; D5 не принят)
  → финальный remote proof-run на post-WP-8 commit
  → scoped GATE-5 record
  → WP-9 / D6 manifest transition
  → completion audit → Level 3 announcement
```

Расхождений с планом не найдено. Из-за отмены push следующие шаги — либо
D5-решение по независимому review, либо повторное решение D1. До финального
proof-run следует закрыть GAP-04 (P2), иначе remote job будет цитироваться как
покрывающий срезы WP-3…WP-6, которые он не запускает.

---

## 6. Axiom audit и replay Lean

- **Replay Lean:** `lake build IntvalpyKernel` на pinned toolchain
  `leanprover/lean4:v4.36.0` → `Build completed successfully (18442 jobs)`,
  exit 0. Все 80 lake-roots компилируются.
- **Полный axiom audit (сильнее аудита AUDIT69, который probe'ил 10 теорем):**
  сгенерирован probe со `#print axioms` для **всех 179** синтаксических
  объявлений `theorem` в 78 компилируемых модулях. Результат: **176 теорем
  проверено** — 10 не зависят от аксиом вовсе, 156 зависят от
  `{propext, Classical.choice, Quot.sound}` в комбинации, все — только от
  подмножества трёх стандартных аксиом. **Чужих/project-specific аксиом: 0.**
  Три не проверенных напрямую пункта probe объяснены и не являются дефектом:
  1. `IntvalpyKernel.Interval.one_div_upper_le_one_div_lower_of_proper` —
     `private theorem` (`BoundaryStateModel.lean:177`), недоступен по полному
     имени извне модуля; транзитивно покрыт публичной теоремой
     `pro_inv_eq_reciprocal_of_proper` (`BoundaryStateModel.lean:194-198`),
     которая использует его и проверена с `[propext, Classical.choice,
     Quot.sound]`;
  2–3. `covers`, `does` — ложные срабатывания парсера на строках
     doc-комментариев `NegativeProperNaturalPower.lean:8`,
     `NegativeProperNegativePower.lean:8`, `SinRationalWitness.lean:8`
     («theorem covers…», «theorem does not claim…») — не теоремы.
- **Grep-скан** всех 81 `.lean`: `sorry`/`admit`/`axiom`-декларации/`unsafe`/
  `+native` отсутствуют; единственное текстовое `axiom` — комментарий
  `KRMultiplication.lean:19`; `#print axioms` в `RationalWitnessRole.lean:61`,
  `Stage5BridgeRole.lean:62`, `Stage5WireSerialization.lean:44` — команды
  аудита в самих файлах.
- **Registry/manifest `trusted_axioms`** по 83 записям: гистограмма
  `{Classical.choice, propext, quot.sound}` — 80, `{propext}` — 2,
  `{propext, quot.sound}` — 1. Иные аксиомы не встречаются.
- **`Stage1Scope.lean`** — единственный файл вне lake-roots (80 roots из 81
  файла); не компилируется `lake build`, не регистрируется (правильно), но
  отслеживается digest'ом в `proof_files` (см. GAP-06/INFO).

**Вывод:** C8 = CLOSED; project-specific axioms отсутствуют; Lean replay
воспроизводим на pinned toolchain.

---

## 7. Bridge / conformance boundary check

- **Decision rule** (`proof_carrying.py:17634-17637`): `every proof-carrying
  is_certified calls check_certificate_by_trusted_base`. Dispatch
  (`proof_carrying.py:17685-17710`) выбирает checker только по строке `claim`;
  незарегистрированный claim → reject; `external_hypotheses` не читается как
  assumption при dispatch.
- **Bridge-role** (`kernel.stage5_bridge_role.v1`): checker требует точную пару
  ролей `regression_bridge`/`reference_oracle` и реальные claim ID
  `kernel.cython_conformance_bridge.v1`/`kernel.stage5_reference_rounding.v1`,
  зарегистрированные на `check_kernel_bridge_proof`/`check_stage5_reference_proof`;
  `is_certified`, solver-флаги и declared conformance не являются решением
  checker'а.
- **Wire-serialization** (`kernel.stage5_wire_serialization.v1`): checker
  пересчитывает canonical digest трёх Stage 5 exact-wire claim'ов от живого
  registry — finite-теорема `canonical_record_serialization_preserves_multiset`
  явно иллюстративна и не выдаётся за Python-wire proof.
- **Native attestation** — отдельный аргумент `check_certificate_by_trusted_base`
  (`proof_carrying.py:17689,17702-17707`), канал `trusted harness observation
  outside proof.inputs`, pin `STAGE5_NATIVE_BUILD_PIN`; `build_stage5_reference.sh`
  пинует компилятор и флаги, запрещая `-ffast-math`/`-Ofast`/
  `-ffp-contract=fast` (`test_stage5_ci_contract.py:41-47`).
- **Reference library** — regression mirror, не proof conformance
  (`stage5_regression_oracle.py:1-18`, `ORACLE_NON_CLAIMS`=5).
- **Compiled/libm/fenv/IEEE/C tokens** остаются исключёнными во всех 83
  per-claim списках и в живом boundary; promotion compiled-conformance не
  обнаружено.

**Вывод:** граница bridge/conformance честна; заявлено ровно то, что проверено.

---

## 8. F-04 / F-05 / D5 — отдельный статус

- **F-04 (C6): OPEN.** Требования §G4.1-6 схемы не выполнены: нет authenticated
  push, нет remote cross-platform job, нет логов для pinned commit (для
  коммитов после WP-8 — тем более). Закрытие: D1 push → preliminary job →
  WP-8 → финальный proof-run на post-WP-8 commit → логи по трём ОС привязаны
  к commit hash.
- **F-05: OPEN; D5 — решение пользователя.** Доступные источники review на
  2026-11-30:

  | Отчёт | Модель | Контекст | По схеме |
  |---|---|---|---|
  | GAP_AUDIT01 | Muse Spark 1.3 | общий history с implementer (зафиксировано самим отчётом) | не считается |
  | GAP_AUDIT02 | DeepSeek V4 Pro | fresh-context subagent, тот же harness | технический replay; не считается автоматически |
  | AUDIT69 | (subagent) | fresh-context, тот же harness | не считается |
  | настоящий | GLM-5.3 | fresh session, другая модель, **нет общего history с implementer**, не subagent | может быть принят как independent different-model review **только явным решением D5** |

  Рекомендация: либо (a) human review по C1–C10, либо (b) явное D5-решение
  принять документированные different-model fresh-context отчёты (GAP_AUDIT02 +
  настоящий) как независимый review. Автоматического закрытия F-05 этим
  отчётом **не производится**.

---

## 9. Findings

### GAP-01 — F-04 / C6 не закрыт (P1)

```text
Finding ID: GAP-01
Severity: P1
Criterion: C6 / F-04
Artifact: .github/workflows/proof.yml; CURRENT_DESC.md:10209-10222; git ls-remote
Evidence: origin/master = cb1f73f (ls-remote, 2026-11-30), local ahead 234,
  gh not logged in; remote proof job для 0400cc6 не запускался.
Problem: нет authenticated push и реальных remote логов для pinned коммита;
  локальный replay (§3) таковым не является.
Why it matters: без remote логов закрытие C6/F-04 было бы overclaim;
  Level 3 при открытом F-04 не объявляется.
Closure action: D1 push (явное решение) → preliminary remote job → после WP-8
  финальный proof-run на post-WP-8 commit; логи трёх ОС привязать к commit.
Track: ci
Suggested negative test: workflow-шаг/контракт, падающий, если в логах job нет
  успешного `lake build` + `--check`×2 + proof-suite для зафиксированного hash.
Confidence: high
```

### GAP-02 — F-05 не закрыт; D5 не принят (P1)

```text
Finding ID: GAP-02
Severity: P1
Criterion: F-05 / D5
Artifact: proofs/GAP_AUDIT01_REPORT.md §2; proofs/GAP_AUDIT02_REPORT.md §2; §8 настоящего отчёта
Evidence: GAP_AUDIT01 — общий history с implementer; GAP_AUDIT02 — subagent того
  же harness; настоящий отчёт — другая модель, fresh session, но независимость
  недоказуема и самопосвящение запрещено схемой (§1.2).
Problem: нет автоматически засчитываемого independent human/different-model
  review с зафиксированной изоляцией.
Why it matters: закрытие F-05 без D5 — overclaim; completion audit требует
  явного источника независимости.
Closure action: (a) human review по C1–C10 с фиксацией личности/изоляции, либо
  (b) явное решение D5 с принятием документированных different-model отчётов.
Track: review
Suggested negative test: — (процессный критерий)
Confidence: high
```

### GAP-03 — C10 / D6 не выполнен (P1)

```text
Finding ID: GAP-03
Severity: P1
Criterion: C10 / D6
Artifact: proofs/theorem_manifest.json (stage=stage6, status=declared)
Evidence: manifest не переведён из declared; freeze-tag прежний
  (fingerprint 04da84aa…); D6 не принят; completion audit не проводился.
Problem: новая граница не зафиксирована отдельным решением.
Why it matters: до D6 + completion audit формулировка «Level 3 реализован»
  запрещена (§0, §10 схемы).
Closure action: после GATE-5 и F-04/F-05 — WP-9/D6 manifest transition,
  новый freeze-tag, docs/changelog, completion audit.
Track: governance
Suggested negative test: — (процессный критерий)
Confidence: high
```

### GAP-04 — proof-suite в `proof.yml` не запускает checker-тесты WP-3…WP-6 (P2)

```text
Finding ID: GAP-04
Severity: P2
Criterion: C6 (полнота CI proof job) / G1
Artifact: .github/workflows/proof.yml:91-110 (19 модулей); test/: 11×
  test_binary64_*, 5× test_*_witness_enclosure_core, 9× test_stage5_*,
  test_rational_witness_role
Evidence: 19 модулей workflow покрывают уровень WP-2 (trusted base, solver/
  expression/end-to-end/manifest). Срезы WP-3 (binary64), WP-4 (witness),
  WP-5 (stage5), WP-6 (role) в CI-списке отсутствуют; в proof.yml также нет
  сборки stage5 reference library и INTVALPY_STAGE5_REFERENCE_LIBRARY
  (stage5 CI-контракт проверяет tests.yml, не proof.yml —
  test_stage5_ci_contract.py:9,25,33). Локально эти группы зелёные
  (214+114+164+26 OK), но в CI они не гоняются.
Problem: будущий зелёный remote proof-run не будет исполнять checker-контракты
  срезов C3/C4/C5/C9.
Why it matters: цитирование такого job как покрывающего WP-3…WP-6 — overclaim;
  методологическая неточность, способная стать P1 при закрытии F-04.
Closure action: до финального post-WP-8 proof-run расширить список модулей
  proof.yml срезами WP-3…WP-6 (и добавить сборку stage5 library + env для
  stage5-модулей); обновить test_proof_ci_workflow_contract.
Track: ci
Suggested negative test: контракт-тест, падающий, если хоть один
  зарегистрированный kernel-slice не имеет модуля в CI-списке proof job.
Confidence: high
```

### GAP-05 — смешанная гранулярность ID в evidence-list ADR и неточность AUDIT69 (INFO)

```text
Finding ID: GAP-05
Severity: INFO
Criterion: G2 (читаемость evidence) / governance
Artifact: LEVEL3_SCOPED_COMPLETION_ADR.md:57-93;
  proofs/AUDIT69_SCOPED_READINESS_REVIEW.md §1 ("(83 each)")
Evidence: 21 из 23 evidence-ID — bound_claim, но 2
  (kernel.directed_rounding_bounds.v1, kernel.outward_operation_endpoints.v1) —
  theorem_id под общим claim kernel.outward_rounding_arithmetic.v1 (проверено
  командой 18: оба резолвятся, proof_file совпадает, гипотезы пусты, аксиомы
  стандартные). AUDIT69 формулирует это как "23 ADR evidence IDs exist in
  theorem_registry.json (83 each)", что неточно: registry содержит 78 bound
  claims, а эти два ID присутствуют там как theorem_id.
Problem: читатель ADR, ищущий все 23 ID как claims, не найдёт двух;
  формулировка AUDIT69 маскирует смешение.
Why it matters: не влияет на статус (всё резолвится, overclaim нет), но
  снижает трассируемость ключевого governance-документа.
Closure action: при следующей редакции ADR/журнала пометить эти два ID как
  theorem_id (или дать резолюцию claim→theorem явно).
Track: governance
Suggested negative test: тест WP-8 inputs, проверяющий, что каждый ID
  evidence-list резолвится в manifest либо как bound_claim, либо как
  theorem_id, с указанием типа.
Confidence: high
```

### GAP-06 — `Stage1Scope.lean` фактически не компилируется сборкой (INFO)

```text
Finding ID: GAP-06
Severity: INFO
Criterion: C7/C8 (документационная точность)
Artifact: proofs/README.md:313-314 ("compile-only scope note"); proofs/lakefile.toml
  (80 roots, без kernel.Stage1Scope); proofs/kernel/Stage1Scope.lean:21
  (theorem contained_refl_skeleton); proofs/.lake/build/lib/lean/kernel/
  (нет Stage1Scope.olean)
Evidence: Stage1Scope.lean — единственный из 81 файлов вне lake-roots;
  `lake build IntvalpyKernel` его не компилирует (нет .olean); его skeleton-
  theorem не зарегистрирован в manifest (83 записи его не включают — честно);
  digest файла при этом отслеживается в proof_files (81).
Problem: формулировка README «compile-only scope note» неточна: файл не
  компилируется текущей сборкой, а «compile-only» читается как «компилируется,
  но не заявляется».
Why it matters: только читаемость; на soundness не влияет — теорема нигде
  не заявлена и не входит в 83 machine-checked записи.
Closure action: уточнить формулировку README («digest-tracked scope note,
  not built, not a declared theorem») либо включить модуль в roots как
  smoke-файл — отдельным мелким решением.
Track: governance
Suggested negative test: тест, проверяющий, что каждый .lean из proof_files
  либо входит в lake-roots (компилируется), либо явно перечислен как
  не-компилируемый scope-файл.
Confidence: high
```

P0/P1/P2/INFO, не вошедшие в список: прочих findings нет.

---

## 10. Итоговый verdict

```text
GAP_AUDIT_RESULT: NOT_READY_FOR_LEVEL3
READY_FOR_SCOPED_LEVEL3_PENDING_F04
issues found: 6
P0: 0, P1: 3, P2: 1, INFO: 2
```

- Machine-checked часть **подтверждена в scoped sense**: C1/C2 CLOSED,
  C3/C4/C5 SCOPED_SATISFIED (23/23 evidence-ID резолвятся, replay Lean
  18442 jobs OK, полный axiom audit 176 теорем без чужих аксиом), C7/C8
  CLOSED, C9 CLOSED as scoped WP-6 exit record.
- **Level 3 не готов** из-за F-04/C6 (нет remote логов), F-05 (D5 не принят)
  и C10/D6 (manifest `stage6`/`declared`).
- Strict GATE-3 = `BLOCKER`; strict GATE-4/GATE-5 не пройдены.
- P0 отсутствуют: checker не доверяет solver-флагам, boundary не расширена,
  нигде не заявлено compiled conformance или завершение Level 3.
- Воспроизведены и подтверждены P1-выводы GAP_AUDIT01/02; новый вклад этого
  аудита: полный axiom-probe (176 vs 10 у AUDIT69), сетевая верификация
  remote-состояния, обнаружение GAP-05/GAP-06.

---

## 11. Рекомендуемый порядок закрытия gap

1. **GAP-05, GAP-06 (INFO)** — документационные правки при следующей редакции
   журнала/ADR; отдельного коммита до F-04 не требуют.
2. **GAP-04 (P2)** — до финального proof-run расширить proof-suite `proof.yml`
   срезами WP-3…WP-6 (+ stage5 library build/env); узкий fix-коммит со своим
   аудитом.
3. **GAP-02 (P1, F-05)** — human review либо явное решение D5 о принятии
   документированных different-model fresh-context отчётов (GAP_AUDIT02 +
   настоящий).
4. **GAP-01 (P1, F-04/C6)** — D1 push → preliminary remote job; после WP-8 —
   финальный remote proof-run на post-WP-8 commit с логами трёх ОС.
5. scoped GATE-5 record → **GAP-03 (P1, C10/D6)** — WP-9 manifest transition,
   новый freeze-tag, docs/changelog.
6. completion audit → только после положительного verdict — формулировка
   «Level 3 реализован machine-checked kernel в заявленном объёме».

---

## 12. Оговорка

Настоящий отчёт **не объявляет Level 3 завершённым**. Он не меняет manifest,
freeze-tag, toolchain pin или `ORACLE_NON_CLAIMS`, не коммитит и не делает
push. Manifest остаётся `"stage": "stage6"`, `"status": "declared"`. Отчёт
остаётся untracked. Fix-коммиты (если понадобятся по GAP-04…GAP-06) делаются
отдельно после отчёта и проходят свой узкий аудит. Scoped-прочтение C3/C4/C5
не превращает их в strict CLOSED; переход к формулировке «Level 3 реализован»
возможен только после D6 manifest transition, закрытия F-04/F-05 и completion
audit.
