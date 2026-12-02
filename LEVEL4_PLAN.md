# LEVEL4_PLAN — план уровня 4, активен с 2026-12-01

Дата: 2026-11-30, активирован 2026-12-01, синхронизирован с фактом 2026-12-01
(HEAD: WP-L4-2 completion review; WP-L4-1 закрыт completion review, WP-L4-2 закрыт).

Статус документа: **активный план**. Он не меняет manifest, freeze-tag,
registry, toolchain pin, CI и tracked-файлы; не объявляет Level 4; не даёт
права расширять `ORACLE_NON_CLAIMS`, scope, excluded claims. Level 3 scoped
объявлен отдельным решением (`proofs/LEVEL3_SCOPED_WORDING_DECISION.md`).

## 1. Точка отсчёта и граница

База: локальный/personal `master` на момент синхронизации —
`caebfb0` («WP-L4-1 slice 23»);
`origin/master = cb1f73fc7b3a5b46f19edd489afad4e3ea8f2151` не тронут.
Тег `stage6-scoped-only-freeze → 1171aa5` запушен в personal.

Текущее формальное состояние (2026-12-01, проверено локально):

```text
manifest stage   : stage6
manifest status  : scoped_only
theorems         : 89 (83 Level-3 + 6 новых ядер WP-L4-1)
proof files      : 81 (новые леммы — в существующих файлах)
allowed claims   : 84 (78 + 6)
toolchain pins   : lean-toolchain / lakefile / lake-manifest БЕЗ ИЗМЕНЕНИЙ
                   (fingerprint сменился только из-за +6 allowed_claims)
live checkers    : 107 (101 + 6 новых core-checker'ов)
solver cores     : 12 (было 7; +iterate, krawczyk-nstep, affine,
                   oettli-batch, fm-step; refinement — kernel, отдельно)
solver theorems  : 8 (без изменений: контракты перепривязаны, не размножены)
proof modules    : 54 (было 45; +9 тест-модулей слайсов)
full suite       : Ran 3369 tests — OK (skipped=4)
lake build       : IntvalpyKernel success (18442 jobs)
manifest/docs    : --check current
Level 3 wording  : DECLARED_SCOPED (strict NOT CLAIMED)
F-04 / C6        : CLOSED_BY_D7 scoped (Ubuntu+macOS);
                   strict OPEN (Windows deferred — см. §3)
GATE-5 scoped    : PASSED; GATE-5 strict : NOT PASSED
WP-9 / D6        : применён как stage6 / scoped_only
Completion audit : SCOPED_PASS (proofs/COMPLETION_AUDIT_C1_C10_FINAL.md)
WP-L4-0          : DONE (boundary inventory committed)
WP-L4-1          : DONE в scoped sense (completion review
                   proofs/WP_L4_1_COMPLETION_REVIEW.md)
WP-L4-2          : DONE (completion review proofs/WP_L4_2_COMPLETION_REVIEW.md:
                   hardening + inventory/tripwire + dispatcher +
                   единая точка входа + живое доказательство всех 8 семейств;
                   API-решение: единая точка достаточна, новых wrapper'ов нет)
WP-L4-3          : DONE (completion review proofs/WP_L4_3_COMPLETION_REVIEW.md:
                   fail-closed whitelist + inclusion→core мост +
                   живое доказательство всех 4 конфигураций форм + негативы;
                   Lean-фрагмент связан, division/power честно per-instance)
WP-L4-4          : DONE (completion review proofs/WP_L4_4_COMPLETION_REVIEW.md:
                   цепочка связана, DAG/box/center/Jacobian согласованы,
                   foreign-звенья запрещены, legacy-семейства в excluded,
                   docs из живых спек; композиция — checker-enforced, не Lean)
WP-L4-5          : DONE (evidence run 2: 3-ОС GREEN на 322fc48;
                   сужение импортов обошло кеш-gap, ElementaryTransfer —
                   подтверждённый каскад; Windows проверен наравне;
                   DoD 3-ОС ВЫПОЛНЕН)
WP-L4-6          : DONE (completion audit `WP_L4_6_COMPLETION_AUDIT.md`,
                   verdict COMPLETION_AUDIT_SCOPED_PASS; Level 4 отдельным
                   решением — НЕ объявлен здесь)
Windows proof    : RETURNED TO MATRIX 2026-12-01 (триггер: exit WP-L4-4 +
                   явное разрешение владельца; SUPERSEDED deferral;
                   проверенным считается только по зелёным логам)
```

История: первоначальный черновик от 2026-11-30 писался на базе `6053fcf`.
С тех пор: authenticated логи на `2db62bd`, D7/GATE-5/D6, completion audit,
scoped Level 3, полный цикл WP-L4-1 (slices 0–23) и начало WP-L4-2.

Разделение osей:

| Ось | Что означает | Как не смешивать |
|---|---|---|
| Уровень 3 целевой модели | machine-checked kernel | это текущий незакрытый рубеж |
| Уровень 4 целевой модели | machine-checked solver library + pipeline | тема этого файла |
| ADR `Stage 6` | Solver library + pipeline; Exit = уровень 4 | граница ADR, а не манифестное `stage6` |
| manifest `stage6` | замороженная рациональная граница Kernel Level 3 | **не** Level 4 и не ADR Stage 6 |

## 2. Цель Level 4

Целевое состояние по `PACKAGE_PLANS.md §2` и
`LEVEL3_FORMAL_KERNEL_ADR.md §3`:

> machine-checked solver library + pipeline.

Практический смысл: каждая solver theorem из глав 5–12 должна быть machine-checked,
инстанцируется на конкретный вызов, связан с реальной реализацией и проходит
через один и тот же минимальный trusted base. Булевы `is_certified` /
`is_valid` / sequential-final флаги не вычисляются solver-ом внутри собственного
принятия решения; они выводятся из проверенного proof term'а.

Level 4 **не** означает:

- что все внешние аналитические гипотезы исчезли автоматически;
- что LP/FE решатели или floating-point hull'ы стали верифицированы;
- что legacy witness-only сертификаты вне trusted base стали proofs;
- что текущие theorem contracts уже являются полными machine-checked theorem'ами;
- что Cython/compiled kernel или end-to-end solver acceptance верифицированы
  без отдельной связи proof ↔ implementation.

## 3. Входные материалы Level 3 и старт Level 4

WP-L4-0 завершён (boundary inventory committed, `4c09dbd`). Старые строгие
условия черновика переквалифицируются:

```text
1. Proof-логи трёх ОС ............ НЕ ТРЕБУЕТСЯ для работ; Ubuntu+macOS есть (D7).
                                   Windows возвращается ТОЛЬКО на финализации
                                   Level 4 отдельным решением владельца
                                   (WP-L4-5, фаза finalization); до этого
                                   windows-latest НЕ открывать (§5, §6).
2. Зелёный Ubuntu Tests ........... ЕСТЬ (46552380834, 3176 OK, library c4b4a2dd...)
3. F-04/C6 ........................ ЗАКРЫТ scoped (D7); strict OPEN — exit-критерий Level 4
4. GATE-5 strict .................. NOT PASSED — exit-критерий Level 4, не блокер работ
5. D6/WP-9 ........................ ПРИМЕНЁН (stage6/scoped_only, tag запушен)
6. Completion audit + Level 3 ..... SCOPED_PASS + DECLARED_SCOPED — выполнено
```

Иными словами: ничто из scoped-наследия Level 3 не блокирует работы Level 4.
Блокерами объявления Level 4 остаются: strict Windows proof, strict
GATE-5/GATE-3, forms/pipeline (WP-L4-3/4), cross-platform evidence финализации
(WP-L4-5) и финальный Level 4 audit (WP-L4-6).

Пока эти пункты открыты, Level 4 остаётся работой и не влияет на
объявленный scoped Level 3.

## 4. Архитектура Level 4

Сохраняем слои, уже существующие в коде и proof-инфраструктуре:

```text
rational/kernel theorems (Level 3)
        ↓
proof-carrying base certificates + trusted base checker
        ↓
solver theorem contracts
        ↓
expression DAG / centered / slope / bicentric forms
        ↓
end-to-end pipeline certificate
        ↓
публичный API: proof object вместо голого is_certified: bool
```

Обязательные инварианты:

- trusted base — единственная точка принятия сертификата;
- неизвестный claim, подменённый proof, старый `checker_version`,
  несовпадающий `inputs_hash` и несовпадающий toolchain отвергаются;
- каждая external hypothesis перечисляется явно;
- каждый excluded claim остаётся exclusion до machine-checked доказательства;
- новые theorem ID не содержат слова `verified`;
- в Lean-слое не добавляются project-specific axioms; допустимы только
  стандартные axioms из manifest;
- binary64/floating-point категории не проникают в rational core без отдельного
  machine-checked bridge.

## 5. Рабочие пакеты

### WP-L4-0 — entry gate и фиксация границы

**Статус: DONE.** Boundary inventory committed (`4c09dbd`):
`proofs/WP_L4_0_BOUNDARY_INVENTORY.md` — снимок manifest/registry/toolchain,
классификация 8 `solver.theorem.*` контрактов, legacy witness-only список,
CI-матрица. Отдельный Level 4 freeze-tag НЕ создавался (по плану — позже,
отдельным решением).

Первый исполняемый шаг (настоящая сессия): **WP-L4-0 inventory** —
`solver.theorem.*` контракты, их `checked_facts`/`external_hypotheses`,
legacy witness-only классы и текущая матрица CI. Результат —
`proofs/WP_L4_0_BOUNDARY_INVENTORY.md`. Manifest, Lean, toolchain и CI
на этом шаге не меняются.

### WP-L4-1 — machine-checked solver theorem corpus

**Статус: DONE в scoped sense** (completion review
`proofs/WP_L4_1_COMPLETION_REVIEW.md`, verdict
`WP_L4_1_SCOPED_CORPUS_READY`). Выполнены slices 0–23:

| Семейство | Slice'ы | Новое ядро (manifest) | Привязка контракта |
|---|---|---|---|
| Preconditioning | 1–3 | `solver.core.preconditioning_weighted_iterate.v1` | канонический instance (x=v, k=1) |
| Krawczyk | 4–8 (+аффинная линейка) | `krawczyk_iteration_nsteps`, `affine_iteration_nsteps` | канонический instance, gating по holds |
| Oettli | 9–11 | `oettli_united_residual_batch` | синглтон-batch, kind-независимость доказана |
| Rohn | 12–13 | `fourier_motzkin_step_sound` | первая combined step, gating по holds+trace |
| Subdivision | 14–16 | `family_hull_refinement_monotonicity` (kernel-неймспейс) | history chain, slack-gating измерен |
| Jansson | 17 | (без нового ядра: переиспользован Oettli batch) | feasible batch, gating по holds |
| Formal AE | 18 | (без нового ядра: переиспользовано residual core) | in-memory core-сертификат, gating + tol==0 |
| WP-L4-2 начало | 19–23 | — (без новых теорем) | hardening, inventory+tripwire, dispatcher, единая точка входа + живое доказательство всех 8 семейств |

Все 8 контрактов перепривязаны к machine-checked ядрам; external hypotheses
остались external (зафиксировано послайсно). Каждый slice: отдельный spec +
narrow audit с verdict `AUDIT_CLEAN` (P0/P1/P2 отсутствуют).

Остаток по корпусу: только то, что явно отложено в slice-аудитах
(глубокие instance k>1/x≠v; multi-step FM soundness как отдельная claim;
полнота перечисления; отнесение instantiation к живым API — это WP-L4-2).

Приоритетные семейства из `PACKAGE_PLAN.md §§3, 5` и
`GAP_LEVEL3_PLAN.md §9` (покрыты выше):

1. preconditioning + `spectral_radius_upper_bound` — slices 1–3;
2. Krawczyk existence/uniqueness — slices 4–8;
3. Oettli membership — slices 9–11;
4. Rohn orthant cells и Jansson stop guarantee — slices 12–13, 17;
5. subdivision PSS/PPS sequential/final guarantee — slices 14–16;
6. formal AE inner estimate и maximality — slice 18.

Зарегистрированные Lean-срезы в registry (старый список ниже — исторический
снимок на начало работ; актуальный состав — `theorem_manifest.json`):

```text
solver.core.preconditioning_weighted.v1
solver.core.krawczyk_iteration.v1
solver.core.oettli_united_residual.v1
solver.core.orthant_elimination_contradiction.v1
solver.core.elimination_trace_contradiction.v1
solver.core.subdivision_hull_inclusion.v1
solver.core.formal_ae_residual_columns.v1
solver.core.split_hull_equality.v1
solver.core.split_width_additivity.v1
solver.core.split_tree_hull_equality.v1
```

Плюс 6 новых (см. таблицу выше).

**Работы (исходный план — выполнено; сохранён как исторический ориентир):

- сформулировать полные precondition/postcondition для каждого семейства;
- доказать аналитическую теорему на абстрактной machine-checked spec;
- доказать, что runtime contract инстанцирует spec;
- связать theorem ID с claim ID, checker version и serialized inputs;
- разделить `checked_facts` и `external_hypotheses` в generated docs;
- сохранить различие `∅`, `NaI`, improper intervals и solution-set kinds.

**Exit:** для каждого приоритетного семейства есть theorem + proof + checker
связь, а claims о полноте LP/FE, глобальности и maximality не выходят за
доказанные условия.

### WP-L4-2 — theorem-to-implementation instantiation

**Статус: DONE** (completion review `proofs/WP_L4_2_COMPLETION_REVIEW.md`,
verdict `WP_L4_2_SCOPED_DONE`). Выполнены slices 19–24:

- hardening: missing-base тесты 8/8, linkage-data tamper-тесты, r==0 gate
  (найден измерением, не умозрительно), toolchain-tamper тест;
- legacy inventory (`proofs/WP_L4_2_LEGACY_INVENTORY.md`) + tripwire-тест:
  P1 = 20 checker-backed, P2 = 15 предикатных, H = 79 plain-флагов;
  новых скрытых `is_certified` без явного решения быть не может;
- `build_theorem_contract` (диспетчер 1:1) + `theorem_contract_for`
  (единая точка входа: base напрямую / `.certificate` / `.guarantee);
- живое доказательство: все 8 семейств инстанцируют контракт из живых
  solver-результатов (`test_theorem_contract_instantiation`, 9 тестов);
- `proof_pipeline.py` переведён на диспетчер (поведение идентично).

**API-решение (принято здесь — закрывает открытый пункт slice 22–23):**
единой точки входа достаточно; новых result-полей, опциональных флагов и
wrapper-функций НЕ вводится. Основания: (а) все 8 семейств покрыты без смены
сигнатур; (б) recompute-on-access в property был бы misleading и расточителен
(frozen dataclasses, без кэширования); (в) 7 новых wrapper-функций — шум без
новой семантики. Пересмотр — только при реальной потребности, отдельным
решением (не молча, не в рамках текущих WP).

**Исходные работы (выполнены в указанном выше объёме):**

- factories в `intvalpy/kernel/solver_theorem_certificates.py` строят theorem
  contract из base proof и наблюдаемых runtime результатов;
- `check_solver_theorem_contract_proof` остаётся единственным Accept point;
- solver не может выставить final flag без proof object;
- добавить negative tests: подмена theorem claim, подмена base proof,
  изменение входных данных, несовместимая версия checker/toolchain,
  попытка выдать external hypothesis за machine-checked theorem;
- вопросы совместимости с Legacy API: доказательные методы получают новый
  proof-carrying путь, а старые witness-only methods остаются честно
  промаркированными.

**Exit:** современный тип сертификата — proof object; solver знает только
facts, а решение о принятии принимает checker.

### WP-L4-3 — expressions and forms

**Статус: DONE** (completion review `proofs/WP_L4_3_COMPLETION_REVIEW.md`,
verdict `WP_L4_3_SCOPED_DONE`). Выполнены slices 25–28:

- fail-closed whitelist builder-side DAG evaluation (slice 25);
- isotonicity-мост inclusion → polynomial core (slice 26);
- живое доказательство всех 4 конфигураций форм через единый мост (slice 27);
- негативные gap-fillers: second_center/use_slopes, bridge-follow пины (slice 28).

**Вход (выполнен):** WP-L4-1 theorem ID зафиксированы
(`solver.core.*`, `kernel.*`, `expression.*` — см. manifest).

**Работы:**

- расширить rational DAG inclusion до machine-checkable theorem inclusion isotony;
- связать centered/slope/bicentric формы с theorem ID из WP-L4-1;
- доказать или явно вынести external hypotheses mean-value identity и
  Baumann center optimality;
- явно отвергать transcendental operations и variable exponents, пока нет
  machine-checked enclosure theorem;
- сохранить negative tests на подмену DAG, центра и box-ов.

**Exit:** каждый form witness имеет machine-checked inclusion linkage; floating
result принимается только если содержит проверенную rational boundary.

### WP-L4-4 — end-to-end pipeline

**Статус: DONE** (completion review `proofs/WP_L4_4_COMPLETION_REVIEW.md`,
verdict `WP_L4_4_SCOPED_DONE`). Выполнены slices 29–30:

- center linkage form↔solver + stale-стадии (slice 29);
- excluded-маркировка legacy-семейств + fail-closed доступ к полям стадий (slice 30).

**Вход (открыт):** WP-L4-1 theorem ID (зафиксированы) + WP-L4-3 form ID
(зафиксированы completion review `proofs/WP_L4_3_COMPLETION_REVIEW.md`).
Порядок строгий: WP-L4-4 начинается только когда оба
набора ID зафиксированы (решение владельца: последовательный порядок,
§6) — условие выполнено.

**Работы:**

- соединить цепочку expression inclusion → DAG form → Krawczyk/solver theorem
  → theorem contract → final certificate;
- перепроверять согласованность DAG/box/centers/Jacobian между звеньями;
- запретить устаревшее или foreign звено, даже если его локальный checker
  проходит;
- явно разметить LP/FE hull, floating-point LP, legacy PSS/PPS и heuristic
  enumeration как excluded до отдельного proof;
- сгенерировать `proof_specs.rst` из живых spec-фактов и добавить `--check`.

**Exit:** полный путь от expression tree до финального сертификата
проверяется без доверия solver'у и без скрытых внешних допущений.

### WP-L4-5 — CI и remote evidence

Работает в двух фазах (решение владельца: Windows — только на финализации).

**Фаза continuous (завершена 2026-12-01):** proof job на `ubuntu-latest` +
`macos-latest` (60 тест-модулей, ровно один `unittest`-вызов); требования
`theorem manifest --check`, generated docs `--check`, negative proof tests,
toolchain pin checks на каждом прогоне; без `continue-on-error` для
proof-шагов. Windows-колёса продолжают собираться в `build_wheels.yml`.

**Фаза finalization (завершена 2026-12-02, evidence run 2):** Windows-джоба
зелёная наравне с остальными (сборка прошла на суженных импортах);
deferral закрыт фактом. DoD-пункт «3-ОС CI зелёный» — ВЫПОЛНЕН
(run https://github.com/sign60intel/intvalpy/actions/runs/46776259919,
SHA `322fc48`).
- кэш `.lake` вводить только после завершения strict clean-run epoch
  и отдельно зафиксировать, что логи уже не означают полностью свежую
  компиляцию.

**Исходные требования (действуют для обеих фаз):**

- запускать proof job из `$RUNNER_TEMP` против установленного wheel;
- требовать `theorem manifest --check`, generated docs `--check`,
  negative proof tests и toolchain pin checks на каждом прогоне;
- архивировать authenticated run/job/step URLs и exit codes;
- не использовать `continue-on-error` для proof-шагов;
- кэш `.lake` вводить только после завершения strict clean-run epoch и отдельно
  фиксировать, что логи уже не означают полностью свежую компиляцию.

**Exit:** для каждого финального SHA есть воспроизводимые зелёные логи на трёх ОС
и отдельный Ubuntu native-attestation log.

### WP-L4-6 — docs, non-claims, completion audit

**Статус: DONE** (completion audit `proofs/WP_L4_6_COMPLETION_AUDIT.md`,
verdict `COMPLETION_AUDIT_SCOPED_PASS`). Ledger external/excluded —
`doc/src/proof_specs.rst` (генерируется из живых спек, `--check` зелёный)
+ doctest-документация `doc/src/general.rst` (Tests workflow зелёный).

**Работы (выполнены):**

- обновить публичные контракты `doc/src/general.rst` и generated specs;
- вести `external_hypotheses` / `excluded_claims` ledger в docs;
- перечислить non-claims Level 4:
  - нет machine-checked solver library без WP-L4-1;
  - нет machine-checked end-to-end acceptance без WP-L4-4;
  - нет verified compiled kernel без отдельного proof conformance;
  - нет maximality/глобальности вне проверенных условий;
  - нет замены proof assistant со стороны SMT;
  - нет объявления Level 4 без completion audit и явного решения.
- провести completion audit и отдельным решением зафиксировать Level 4.

**Критерии Level 4 completion audit** (фиксируются сейчас, применяются позже):

```text
A1. Manifest/docs --check зелёные на финальном SHA; состав соответствует
    WP-L4-1 + WP-L4-3/4 расширениям; нет ID с "verified" сверх плана.
A2. Полный unittest зелёный на трёх ОС (финальные authenticated логи) +
    Ubuntu native-attestation log; library_sha256 — без изменений
    без отдельного attested решения.
A3. Таблица C1–C10-аналогов Level 4 (scoped/strict раздельно):
    corpus (WP-L4-1), instantiation (WP-L4-2), forms (WP-L4-3),
    pipeline (WP-L4-4), evidence (WP-L4-5) — каждый с явным verdict.
A4. Axiom audit: только allowed standard axioms; новых project-specific нет.
A5. Bridge/conformance boundary check: checker — единственная точка приёма;
    tamper-тесты зелёные (claim/inputs/hash/version/toolchain).
A6. Windows возвращён и зелёный (финализация) либо явно отложен новым
    решением с причинами — молчание недопустимо.
A7. Итоговый verdict: COMPLETION_AUDIT_PASS / SCOPED_PASS / FAIL.
    Только после PASS — формулировка Level 4 отдельным решением.
```

## 6. Порядок и зависимости

```text
Level 3 gate (scoped, DONE)
  → WP-L4-0 boundary (DONE)
  → WP-L4-1 solver theorem corpus (DONE, scoped)
  → WP-L4-2 theorem ↔ implementation (DONE: hardening/inventory/
      dispatcher/единая точка/живое доказательство; API-решение принято:
      единая точка достаточна)
  → WP-L4-3 expressions/forms (DONE: whitelist/мост/все формы/негативы)
  → WP-L4-4 end-to-end pipeline (DONE: цепочка/связки/foreign-запрет/excluded/docs)
  → WP-L4-5 finalization: DONE (3-ОС GREEN, evidence run 2)
  → WP-L4-6 completion audit (DONE: SCOPED_PASS)
  → Level 4 DECLARED scoped sense 2026-12-02 (явное решение владельца;
     `proofs/LEVEL4_SCOPED_DECLARATION.md`; DoD закрыт полностью)
  → явное решение об объявлении Level 4
```

WP-L4-1 завершён, поэтому WP-L4-3 начинается без ожидания. WP-L4-4
начинается только после фиксации theorem ID и external hypotheses
обоих предшественников (WP-L4-1 — зафиксировано; WP-L4-3 — по завершении).
WP-L4-5 работает непрерывно уже сейчас (2-ОС proof job на каждый push);
финальная evidence archive — только на финальном SHA после WP-L4-4.

## 7. Definition of Done Level 4

Level 4 считается готовым к объявлению только при одновременном выполнении:

- [x] Level 3 scoped объявлен отдельным решением (не strict Level 3);
- [x] приоритетные solver семейства имеют machine-checked theorem proof
      (6 новых ядер + перепривязанные контракты, WP-L4-1 completion review);
- [x] каждый proof инстанцируется для вызова и проверяется trusted base
      (единая точка входа + живое доказательство всех 8 семейств;
      API-решение принято: единой точки достаточно, встраивание в вызовы
      НЕ требуется);
- [x] expression/forms/pipeline связаны с теми же theorem ID
      (WP-L4-3 completion review: whitelist + inclusion→core мост +
      все 4 конфигурации форм + негативы; WP-L4-4 completion review:
      цепочка, 4 связки, foreign-запрет, legacy-excluded, docs из спек);
- [x] external hypotheses и excluded claims явно перечислены и не выданы за proofs
      (form specs + побайтовые tamper-пины; mean-value/Baumann — external,
      machine-checked-аналоги — в excluded);
- [ ] legacy witness-only API не выдают себя за machine-checked (инвентарь +
      tripwire, slice 20; точечные маркировки — по необходимости);
- [ ] negative tests отвергают подмену proof/claim/inputs/hash/toolchain;
- [ ] generated docs совпадают со specs по `--check`;
- [x] authenticated cross-platform CI зелёный на финальном SHA
      (evidence run 2: Proof job GREEN на ubuntu/macos/windows, SHA 322fc48;
      3 ОС — только после финализационного Windows-возврата — выполнено);
- [x] completion audit положительный (по критериям WP-L4-6 A1–A7:
      `WP_L4_6_COMPLETION_AUDIT.md`, verdict COMPLETION_AUDIT_SCOPED_PASS);
- [x] Level 4 объявлен явным решением, а не как побочный эффект CI.
      ^^^ ЗАКРЫТ 2026-12-02: `proofs/LEVEL4_SCOPED_DECLARATION.md`
      (scoped sense; manifest/код не тронуты).

## 8. Риски и меры

| Риск | Влияние | Мера |
|---|---|---|
| Level 3 не закрыт, а Level 4 начат | formal out-of-order | WP-L4-0 entry gate |
| Аналитические theorem'ы остаются внешними гипотезами | overclaim | разделить `checked_facts` / `external_hypotheses` |
| LP/FE hull или floating-point результат попадет в proof | незвуковой trusted base | явно excluded + negative tests |
| Solver сам решает `is_certified` | trusted base обходится | proof object + единственный Accept point |
| Legacy witness API сломан или выдан за proof | регрессия/overclaim | обратная совместимость + явная маркировка |
| Длинная сборка Lean на CI | задержка evidence | сначала strict clean-run, потом отдельный cache decision |
| Windows возвращён раньше финализации | срыв решения владельца, риск 6h-лимита | возврат ТОЛЬКО по триггеру §6 (exit WP-L4-4 + явное разрешение) |
| Случайное `verified` в ID или расширение non-claims | скрытый overclaim | audit ID/claim в каждом WP |
| Изменение pin ради зелёного CI | потеря привязки артефакта | pin сохраняется; чинится окружение/build |

## 9. Ведение журнала

Фактические шаги Level 4 записываются в boundary-документы `proofs/` (коммит —
только по явному разрешению владельца) и кратко дублируются в локальном
`CURRENT_DESC.md` (gitignored, без коммита). Audit-отчёты фиксируются
отдельными коммитами после явного разрешения. Корректная формулировка после
настоящего решения:

> Level 3 объявлен в scoped sense (machine-checked kernel в заявленном
> объёме); strict conformance остаётся вне заявления; Windows проверен
> наравне (3-ОС GREEN, evidence run 2); WP-L4-0–WP-L4-6 закрыты
> (completion reviews + evidence runs + audit SCOPED_PASS); Level 4
> ОБЪЯВЛЕН в scoped sense 2026-12-02 явным решением владельца
> (`proofs/LEVEL4_SCOPED_DECLARATION.md`; DoD закрыт; manifest/код
> не тронуты).
