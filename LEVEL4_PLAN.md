# LEVEL4_PLAN — план уровня 4, активен с 2026-12-01

Дата: 2026-11-30, активирован 2026-12-01 после scoped Level 3.

Статус документа: **активный план**. Он не меняет manifest, freeze-tag,
registry, toolchain pin, CI и tracked-файлы; не объявляет Level 4; не даёт
права расширять `ORACLE_NON_CLAIMS`, scope, excluded claims. Level 3 scoped
объявлен отдельным решением (`proofs/LEVEL3_SCOPED_WORDING_DECISION.md`).

## 1. Точка отсчёта и граница

База: локальный/personal `master` `f803dca7a7a950a837b1fa10f11952fde707653d`
(`Allow scoped Level 3 wording after completion audit pass`);
`origin/master = cb1f73fc7b3a5b46f19edd489afad4e3ea8f2151` не тронут.
Тег `stage6-scoped-only-freeze → 1171aa5` запушен в personal.

Текущее формальное состояние (2026-12-01):

```text
manifest stage   : stage6
manifest status  : scoped_only
Level 3 wording  : DECLARED_SCOPED (strict NOT CLAIMED)
F-04 / C6        : CLOSED_BY_D7 scoped (Ubuntu+macOS); strict OPEN (Windows deferred)
GATE-5 scoped    : PASSED; GATE-5 strict : NOT PASSED
WP-9 / D6        : применён как stage6 / scoped_only
Completion audit : SCOPED_PASS (proofs/COMPLETION_AUDIT_C1_C10_FINAL.md)
Windows proof    : DEFERRED UNTIL LEVEL 4 (возврат — первая задача Level 4)
```

История: первоначальный черновик от 2026-11-30 писался на базе `6053fcf`
(Proof `46415614608` in_progress, Tests `46415614580` failure). С тех пор
получены authenticated логи на `2db62bd` (Proof `46552385437` Ubuntu+macOS
success, Tests `46552380834` 3176 OK), приняты D7/GATE-5/D6, проведён
completion audit и разрешена scoped-формулировка Level 3. Ниже §3 уточняет,
какие старые entry-условия переходят в exit-условия Level 4.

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
- что текущие theorem contracts уже являются полнымиmachine-checked theorem'ами;
- что Cython/compiled kernel или end-to-end solver acceptance верифицированы
  без отдельной связи proof ↔ implementation.

## 3. Входные материалы Level 3 и старт Level 4

WP-L4-0 стартует сейчас, поскольку Level 3 scoped объявлен
(`LEVEL3_SCOPED_WORDING_DECISION.md`, audit `SCOPED_PASS`). Старые строгие
условия черновика переквалифицируются:

```text
1. Proof-логи трёх ОС ............ НЕ ТРЕБУЕТСЯ для старта; Ubuntu+macOS есть (D7),
                                   Windows-возврат — первая задача Level 4 (WP-L4-5-prep)
2. Зелёный Ubuntu Tests ........... ЕСТЬ (46552380834, 3176 OK, library c4b4a2dd...)
3. F-04/C6 ........................ ЗАКРЫТ scoped (D7); strict OPEN — в scope Level 4
4. GATE-5 strict .................. NOT PASSED — в scope Level 4, не блокер старта
5. D6/WP-9 ........................ ПРИМЕНЁН (stage6/scoped_only, tag запушен)
6. Completion audit + Level 3 ..... SCOPED_PASS + DECLARED_SCOPED — выполнено
```

Иными словами: ничто из scoped-наследия Level 3 не блокирует инвентаризацию
WP-L4-0. Блокерами объявления Level 4 остаются: Windows proof, strict
GATE-5/GATE-3, machine-checked solver corpus (WP-L4-1), instantiation
(WP-L4-2), forms/pipeline (WP-L4-3/4), cross-platform evidence (WP-L4-5) и
финальный Level 4 audit (WP-L4-6).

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

**Вход:** scoped Level 3 объявлен, зелёные remote логи Ubuntu+macOS (D7),
решение D6/WP-9, audit SCOPED_PASS. Windows и strict-гейты — работа Level 4,
а не входной блокер.

**Работы:**

- зафиксировать новый baseline `f803dca` (настоящий план); отдельный Level 4
  freeze-tag создаётся позже, отдельным решением, а не настоящим планом;
- сделать снимок `theorem_manifest.json`, `theorem_registry.json`,
  `toolchain.json`, `ORACLE_NON_CLAIMS`, scope tokens, excluded claims;
- разделить текущие solver theorem contracts на:
  machine-checked fact / recomputed checker fact / external hypothesis /
  excluded claim;
- явно перечислить, какие Legacy witness-only классы остаются вне trusted base.

**Exit:** есть подписанный status boundary; надёжно видно, что Level 4 стартует
после Level 3, а не вместо него.

Первый исполняемый шаг (настоящая сессия): **WP-L4-0 inventory** —
`solver.theorem.*` контракты, их `checked_facts`/`external_hypotheses`,
legacy witness-only классы и текущая матрица CI. Результат —
`proofs/WP_L4_0_BOUNDARY_INVENTORY.md`. Manifest, Lean, toolchain и CI
на этом шаге не меняются.

### WP-L4-1 — machine-checked solver theorem corpus

Приоритетные семейства из `PACKAGE_PLANS.md §§3, 5` и
`GAP_LEVEL3_PLAN.md §9`:

1. preconditioning + `spectral_radius_upper_bound`;
2. Krawczyk existence/uniqueness;
3. Oettli membership;
4. Rohn orthant cells и Jansson stop guarantee;
5. subdivision PSS/PPS sequential/final guarantee;
6. formal AE inner estimate и maximality.

Уже существующие тонкие Lean-срезы в registry:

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

**Работы:**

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

**Работы:**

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

**Работы:**

- расширить rational DAG inclusion до machine-checkable theorem inclusion isotony;
- связать centered/slope/bicentric формы с theorem ID из WP-L4-1;
- доказатьまたは явно вынести external hypotheses mean-value identity и
  Baumann center optimality;
- явно отвергать transcendental operations и variable exponents, пока нет
  machine-checked enclosure theorem;
- сохранить negative tests на подмену DAG, центра и box-ов.

**Exit:** каждый form witness имеет machine-checked inclusion linkage; floating
result принимается только если содержит проверенную rational boundary.

### WP-L4-4 — end-to-end pipeline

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

**Работы:**

- расширить proof job, сохранив матрицу `ubuntu-latest`,
  `windows-latest`, `macos-latest`;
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

**Работы:**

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

## 6. Порядок и зависимости

```text
Level 3 gate
  → WP-L4-0 boundary
  → WP-L4-1 solver theorem corpus
  → WP-L4-2 theorem ↔ implementation
  → WP-L4-3 expressions/forms
  → WP-L4-4 end-to-end pipeline
  → WP-L4-5 cross-platform evidence
  → WP-L4-6 docs + completion audit
  → явное решение об объявлении Level 4
```

WP-L4-1 и WP-L4-3 частично параллельны, но WP-L4-4 не начинается, пока оба
не зафиксировали theorem ID и external hypotheses. WP-L4-5 работает
инкрементально после каждого WP, но финальная evidence archive создаётся
только на финальном SHA.

## 7. Definition of Done Level 4

Level 4 считается готовым к объявлению только при одновременном выполнении:

- [ ] Level 3 полностью закрыт и явно объявлен отдельным решением;
- [ ] все приоритетные solver семейства имеют machine-checked theorem proof;
- [ ] каждый proof инстанцируется для вызова и проверяется trusted base;
- [ ] expression/forms/pipeline связаны с теми же theorem ID;
- [ ] external hypotheses и excluded claims явно перечислены и не выданы за proofs;
- [ ] legacy witness-only API не выдают себя за machine-checked;
- [ ] negative tests отвергают подмену proof/claim/inputs/hash/toolchain;
- [ ] generated docs совпадают со specs по `--check`;
- [ ] authenticated cross-platform CI зелёный на финальном SHA;
- [ ] completion audit положительный;
- [ ] Level 4 объявлен явным решением, а не как побочный эффект CI.

## 8. Риски и меры

| Риск | Влияние | Мера |
|---|---|---|
| Level 3 не закрыт, а Level 4 начат | formal out-of-order | WP-L4-0 entry gate |
| Аналитические theorem'ы остаются внешними гипотезами | overclaim | разделить `checked_facts` / `external_hypotheses` |
| LP/FE hull или floating-point результат попадет в proof | незвуковой trusted base | явно excluded + negative tests |
| Solver сам решает `is_certified` | trusted base обходится | proof object + единственный Accept point |
| Legacy witness API сломан или выдан за proof | регрессия/overclaim | обратная совместимость + явная маркировка |
| Длинная сборка Lean на CI | задержка evidence | сначала strict clean-run, потом отдельный cache decision |
| Случайное `verified` в ID или расширение non-claims | скрытый overclaim | audit ID/claim в каждом WP |
| Изменение pin ради зелёного CI | потеря привязки артефакта | pin сохраняется; чинится окружение/build |

## 9. Ведение журнала

Фактические шаги Level 4 записываются в boundary-документы `proofs/` (коммит —
только по явному разрешению владельца) и кратко дублируются в локальном
`CURRENT_DESC.md` (gitignored, без коммита). Audit-отчёты фиксируются
отдельными коммитами после явного разрешения. Корректная формулировка после
настоящего решения:

> Level 3 объявлен в scoped sense (machine-checked kernel в заявленном
> объёме); strict conformance и Windows остаются вне заявления; Level 4 —
> активная работа, начиная с WP-L4-0 inventory.
